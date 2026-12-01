from core.team_builder import build_team
import sys
import os
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash

sys.path.insert(0, os.path.dirname(__file__))

from core import (
    init_database,
    register_user,
    authenticate_user,
    verify_email_code,
    resend_verification_code,
    get_user_team,
    save_team_pokemon,
    remove_team_pokemon,
    clear_user_team,
    log_event,
    get_analytics_stats,
)
from core.database import get_connection
from core.email_service import send_verification_email, is_configured
from core.pokeapi_client import get_pokemon
from core.type_chart import ALL_TYPES, calculate_effectiveness
from core.evaluator import evaluate_team
from core.stat_style import get_stat_color, _mult_label
from core.move_service import (
    get_move_pool_for_team_pokemon,
    get_team_snapshot,
    get_pokemon_moves,
    save_team_moves,
)

# CORRIGIDO: _team_report nao estava definida. Tenta importar do core.evaluator;
# se nao existir la, usa o fallback abaixo (ajuste as chaves conforme o retorno
# real de evaluate_team).
try:
    from core.evaluator import _team_report
except ImportError:
    def _team_report(evaluation):
        details = (evaluation or {}).get("details", {}) if isinstance(evaluation, dict) else {}
        shared_weakness = details.get("shared_weakness_types", []) if isinstance(details, dict) else []
        common_resistance = details.get("common_resistance_types", []) if isinstance(details, dict) else []
        return shared_weakness, common_resistance

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_FRONT_END_DIR = os.path.join(os.path.dirname(_BASE_DIR), "front end")


def _load_env_file(path):
    """Carrega pares KEY=VALUE de um .env sem depender do python-dotenv."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as env_file:
            for line in env_file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                if key.startswith("export "):
                    key = key[len("export "):].strip()
                value = value.strip().strip('"').strip("'")
                os.environ.setdefault(key, value)
    except FileNotFoundError:
        pass


_load_env_file(os.path.join(_BASE_DIR, ".env"))

DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"

app = Flask(
    __name__,
    template_folder=os.path.join(_FRONT_END_DIR, "templates"),
    static_folder=os.path.join(_FRONT_END_DIR, "static"),
)
# CORRIGIDO: chave fixa (via variavel de ambiente) para nao invalidar sessoes a cada reinicio.
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

init_database()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_session_user():
    username = session.get("username")
    is_admin = bool(session.get("is_admin"))

    # Mantém o contexto sincronizado com o banco (ex.: admin promovido depois do login).
    if username:
        user = get_user_db(username)
        if user:
            is_admin = bool(user.get("is_admin"))
            session["is_admin"] = is_admin
        else:
            is_admin = False

    return {
        "is_authenticated": username is not None,
        "current_username": username,
        "is_admin": is_admin,
        "get_stat_color": get_stat_color,
    }


@app.after_request
def track_page_view(response):
    """Registra visualizações de páginas HTML (sem assets nem APIs)."""
    if request.method != "GET":
        return response

    if response.status_code != 200 or response.mimetype != "text/html":
        return response

    endpoint = request.endpoint or ""
    if not endpoint or endpoint == "static" or endpoint.startswith("api_"):
        return response

    log_event("page_view", page_url=request.path)
    return response


def get_user_db(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, email, is_verified, is_admin FROM users WHERE username = ?",
        (username,)
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        username = session.get("username")
        user = get_user_db(username) if username else None
        if not user or not user.get("is_admin"):
            flash("Acesso restrito a administradores.", "error")
            return redirect(url_for("dashboard"))
        session["is_admin"] = True
        return view(*args, **kwargs)
    return wrapped


def _debug_print(message):
    # CORRIGIDO: codigos de verificacao so aparecem no console em modo debug.
    if DEBUG:
        print(message, flush=True)


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return redirect(url_for("pokedex"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        # CORRIGIDO: sem strip() na senha.
        password = request.form.get("password", "")
        if not username or not password:
            flash("Preencha todos os campos.", "warning")
            return redirect(url_for("login"))

        success, message, user_data = authenticate_user(username, password)
        if success:
            session["username"] = username
            session["is_admin"] = bool(user_data.get("is_admin")) if user_data else False
            flash("Login realizado com sucesso!", "success")
            return redirect(url_for("dashboard"))
        flash(message, "error")
        return redirect(url_for("login"))

    return render_template("login.html", configured=is_configured())


@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        # CORRIGIDO: sem strip() nas senhas.
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")

        if not username or not email or not password or not password_confirm:
            flash("Preencha todos os campos (incluindo o e-mail).", "warning")
            return redirect(url_for("login"))

        if password != password_confirm:
            flash("As senhas não conferem.", "error")
            return redirect(url_for("login"))

        if len(password) < 6:
            flash("A senha deve ter pelo menos 6 caracteres.", "error")
            return redirect(url_for("login"))

        success, message, verification_code = register_user(username, email, password)
        if not success:
            flash(message, "error")
            return redirect(url_for("login"))

        session["verify_username"] = username
        session["verify_email"] = email
        _debug_print(f"[PC do Treinador] Codigo de verificacao de '{username}' ({email}): {verification_code}")

        sent, email_msg = send_verification_email(email, username, verification_code)
        if sent:
            flash("Cadastro realizado! Digite o codigo enviado para o seu e-mail.", "success")
        else:
            flash(f"Cadastro criado, mas o e-mail nao pode ser enviado: {email_msg}", "error")
        return redirect(url_for("verify_email"))

    flash("Preencha o formulario de cadastro na tela de login.", "info")
    return redirect(url_for("login"))


@app.route("/verify-email", methods=["GET", "POST"])
def verify_email():
    username = session.get("verify_username")
    email = session.get("verify_email")

    if not username:
        flash("Nenhum cadastro pendente de verificacao.", "warning")
        return redirect(url_for("login"))

    if request.method == "POST":
        code = request.form.get("code", "").strip()
        if not code or len(code) != 6:
            flash("Digite o codigo de 6 digitos.", "warning")
            return redirect(url_for("verify_email"))

        success, message = verify_email_code(username, code)
        if success:
            session.pop("verify_username", None)
            session.pop("verify_email", None)
            flash("E-mail verificado com sucesso! Agora faça login.", "success")
            return redirect(url_for("login"))
        flash(message, "error")
        return redirect(url_for("verify_email"))

    return render_template("verify.html", configured=is_configured(), email=email, username=username)


@app.route("/resend-verification", methods=["POST"])
def resend_verification():
    username = session.get("verify_username")
    email = session.get("verify_email")

    if not username:
        flash("Nenhum cadastro pendente de verificacao.", "warning")
        return redirect(url_for("login"))

    success, message, new_code = resend_verification_code(username)
    if success and new_code:
        _debug_print(f"[PC do Treinador] novo codigo de verificacao de '{username}' ({email}): {new_code}")
        sent, email_msg = send_verification_email(email, username, new_code)
        if sent:
            flash("Novo codigo enviado para o seu e-mail.", "success")
        else:
            flash(f"Falha ao enviar e-mail: {email_msg}", "error")
    else:
        flash(message, "error")
    return redirect(url_for("verify_email"))


@app.route("/pokedex")
@login_required
def pokedex():
    pokemon = None
    query = request.args.get("pokemon", "").strip()
    if query:
        log_event("search", search_term=query)
        pokemon = get_pokemon(query)
        if not pokemon:
            flash(f"Pokemon '{query}' nao encontrado na PokéAPI.", "error")

    return render_template("pokedex.html", logged_in=True, pokemon=pokemon, query=query)


@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    if request.method == "POST":
        atk_type = request.form.get("atk_type", "").strip()
        def_types = request.form.getlist("def_types")

        if not atk_type or not def_types:
            flash("Selecione os tipos.", "warning")
            return redirect(url_for("calculator"))

        mult = calculate_effectiveness(atk_type, def_types)
        ml = _mult_label(mult)

        flash(f"{atk_type.upper()} atacando {'/'.join(t.upper() for t in def_types)}: {mult}x — {ml}", "info")
        return redirect(url_for("calculator"))

    return render_template("calculator.html", logged_in="username" in session, all_types=ALL_TYPES)


@app.route("/my-team", methods=["GET", "POST"])
@login_required
def my_team():
    username = session.get("username")

    user_db = get_user_db(username)
    if not user_db:
        session.pop("username", None)
        flash("Usuário não encontrado. Faça login novamente.", "error")
        return redirect(url_for("login"))

    user_id = user_db["id"]

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            pokemon_input = request.form.get("pokemon_input", "").strip()
            if not pokemon_input:
                flash("Digite um nome ou ID do Pokemon.", "warning")
                return redirect(url_for("my_team"))

            if len(get_user_team(user_id)) >= 6:
                flash("Seu time ja tem 6 Pokemon.", "warning")
                return redirect(url_for("my_team"))

            pokemon = get_pokemon(pokemon_input)
            if not pokemon:
                flash(f"Pokemon '{pokemon_input}' nao encontrado.", "error")
                return redirect(url_for("my_team"))

            sprite = pokemon["sprite_default"] or pokemon["sprite_shiny"]
            if save_team_pokemon(user_id, pokemon["name"], sprite, pokemon["stats"],
                                 pokemon_id=pokemon["id"], types=pokemon["types"],
                                 moves=[], moves_version_group=None):
                log_event('team_add', page_url=f'/my-team/add/{pokemon["name"]}')
                flash(f"{pokemon['name'].capitalize()} adicionado ao time!", "success")
            else:
                flash("Nao foi possivel adicionar ao time.", "error")
            return redirect(url_for("my_team"))

        if action == "remove":
            pokemon_name = request.form.get("pokemon_name", "").strip()
            if pokemon_name:
                remove_team_pokemon(user_id, pokemon_name)
                log_event('team_remove', page_url=f'/my-team/remove/{pokemon_name}')
                flash(f"{pokemon_name.capitalize()} removido do time.", "success")
            return redirect(url_for("my_team"))

        if action == "clear":
            clear_user_team(user_id)
            flash("Time limpo!", "success")
            return redirect(url_for("my_team"))

        return redirect(url_for("my_team"))

    team = get_user_team(user_id)
    return render_template("my_team.html", logged_in=True, user=user_db, team=team)


@app.route("/evaluator", methods=["GET", "POST"])
def evaluator():
    team = None
    evaluation = None
    shared_weakness_types = []
    common_resistance_types = []
    names = []

    if request.method == "POST":
        names = [request.form.get(f"eval_{i}", "").strip() for i in range(6)]
        names_filtered = [n for n in names if n]

        if len(names_filtered) < 6:
            flash(f"Informe exatamente 6 Pokemon. Atualmente: {len(names_filtered)}.", "warning")
        else:
            collected = []
            seen_ids = set()
            error_flag = False

            for name in names_filtered:
                pokemon = get_pokemon(name)
                if not pokemon:
                    flash(f"Pokemon '{name}' nao encontrado na PokéAPI.", "error")
                    error_flag = True
                    break
                if pokemon["id"] in seen_ids:
                    flash(f"Pokemon '{name}' ja foi adicionado.", "warning")
                    error_flag = True
                    break
                seen_ids.add(pokemon["id"])
                collected.append(pokemon)

            if not error_flag:
                team = collected
                evaluation = evaluate_team(team)
                shared_weakness_types, common_resistance_types = _team_report(evaluation)

    return render_template(
        "evaluator.html",
        logged_in="username" in session,
        all_types=ALL_TYPES,
        team=team,
        evaluation=evaluation,
        shared_weakness_types=shared_weakness_types,
        common_resistance_types=common_resistance_types,
        names=names,
    )

@app.route("/builder", methods=["GET", "POST"])
def builder():
    built_team = None
    locked_slots = [""] * 6
    locked_names = []
    selected_types = []
    evaluation = None
    shared_weakness_types = []
    common_resistance_types = []

    if request.method == "POST":
        # 1. Coleta os Pokémon travados preservando a posição do slot
        locked_slots = [request.form.get(f"locked_{i}", "").strip() for i in range(6)]
        locked_names = [name for name in locked_slots if name]

        # 2. Coleta os filtros de tipo selecionados
        selected_types = request.form.getlist("type_filter")
        type_filter = [t for t in selected_types if t and t.lower() != "all"]

        # 3. Executa o algoritmo guloso e avalia o time gerado
        try:
            built_team = build_team(
                locked=locked_names,
                type_filter=type_filter if type_filter else None,
                max_members=6
            )
            if built_team:
                evaluation = evaluate_team(built_team)
                shared_weakness_types, common_resistance_types = _team_report(evaluation)
        except Exception as e:
            flash(f"Erro ao gerar time: {str(e)}", "error")

    return render_template(
        "builder.html",
        logged_in="username" in session,
        all_types=ALL_TYPES,
        built_team=built_team,
        locked_slots=locked_slots,
        locked_names=locked_names,
        selected_types=selected_types,
        evaluation=evaluation,
        shared_weakness_types=shared_weakness_types,
        common_resistance_types=common_resistance_types,
    )

@app.route("/api/my-team")
def api_my_team():
    username = session.get("username")
    if not username:
        return jsonify({"success": False, "message": "Faça login."}), 401

    user_db = get_user_db(username)
    if not user_db:
        return jsonify({"success": False, "message": "Usuario nao encontrado"}), 404

    snapshot = get_team_snapshot(user_db["id"])
    if "error" in snapshot:
        return jsonify({"success": False, "message": snapshot["error"]}), 503

    return jsonify({"success": True, "team": snapshot["team"]})


@app.route("/api/my-team/<int:team_id>/moves")
def api_my_team_moves(team_id):
    username = session.get("username")
    if not username:
        return jsonify({"success": False, "message": "Faça login."}), 401

    user_db = get_user_db(username)
    if not user_db:
        return jsonify({"success": False, "message": "Usuario nao encontrado"}), 404

    # CORRIGIDO: verifica se o team_id pertence ao usuario (antes comparava
    # o id do usuario com o team_id). Ajuste a chave "id" se o seu
    # get_user_team usar outro nome de campo.
    user_team = get_user_team(user_db["id"])
    if not any(p.get("team_id") == team_id for p in user_team):
        return jsonify({"success": False, "message": "Acesso nao autorizado"}), 403

    result = get_move_pool_for_team_pokemon(user_db["id"], team_id)
    if "error" in result:
        return jsonify({"success": False, "message": result["error"]}), 503

    pool = result["pool"]
    return jsonify({
        "success": True,
        "team_id": team_id,
        "pokemon": pool.get("pokemon"),
        "version_group": pool.get("version_group"),
        "generation": pool.get("generation"),
        "compatible_moves": pool["moves"],
        "saved_moves": result["saved_moves"],
        "removed_moves": result.get("removed_moves", []),
        "failed_moves": pool.get("failed_moves", []),
    })


@app.route("/api/my-team/<int:team_id>/moves", methods=["POST"])
def api_save_my_team_moves(team_id):
    username = session.get("username")
    if not username:
        return jsonify({"success": False, "message": "Faça login."}), 401

    user_db = get_user_db(username)
    if not user_db:
        return jsonify({"success": False, "message": "Usuario nao encontrado"}), 404

    user_team = get_user_team(user_db["id"])
    if not any(p.get("team_id") == team_id for p in user_team):
        return jsonify({"success": False, "message": "Acesso nao autorizado"}), 403

    data = request.get_json(silent=True) or {}
    move_refs = data.get("moves")
    if not isinstance(move_refs, list):
        return jsonify({"success": False, "message": "Campo 'moves' deve ser uma lista."}), 400

    ok, message, saved = save_team_moves(user_db["id"], team_id, move_refs)
    if not ok:
        return jsonify({"success": False, "message": message, "saved_moves": saved}), 400

    return jsonify({
        "success": True,
        "message": message,
        "team_id": team_id,
        "saved_moves": saved,
    })


@app.route("/api/pokemon/<name_or_id>/moves")
def api_pokemon_moves(name_or_id):
    pool = get_pokemon_moves(name_or_id)
    if pool is None:
        return jsonify({"success": False, "message": "Pokemon nao encontrado ou erro na API"}), 404
    return jsonify({
        "success": True,
        "pokemon": {"name": pool["pokemon"], "id": pool["pokemon_id"]},
        "version_group": pool["version_group"],
        "generation": pool.get("generation"),
        "moves": pool["moves"],
    })


@app.route("/api/types")
def api_types():
    return jsonify({"success": True, "types": ALL_TYPES})


@app.route("/api/calculate-effectiveness")
def api_calculate_effectiveness():
    atk_type = request.args.get("atk_type", "").strip()
    def_types = [t.strip() for t in request.args.get("def_types", "").split(",") if t.strip()]

    if not atk_type or not def_types:
        return jsonify({"success": False, "message": "Tipos necessarios."}), 400

    mult = calculate_effectiveness(atk_type, def_types)
    # CORRIGIDO: usa a funcao centralizada em vez de redefinir uma igual aqui.
    return jsonify({"success": True, "mult": mult, "mult_label": _mult_label(mult)})


@app.route("/api/evaluate-team", methods=["POST"])
def api_evaluate_team():
    data = request.get_json(silent=True) or {}
    names = data.get("names", [])

    if len(names) < 6:
        return jsonify({"success": False, "message": "Informe 6 Pokemon."}), 400

    team = []
    seen_ids = set()
    for name in names:
        pokemon = get_pokemon(name)
        if not pokemon:
            return jsonify({"success": False, "message": f"Pokemon '{name}' nao encontrado."}), 404
        if pokemon["id"] in seen_ids:
            return jsonify({"success": False, "message": f"Pokemon '{name}' ja foi adicionado."}), 400
        seen_ids.add(pokemon["id"])
        team.append(pokemon)

    eval_result = evaluate_team(team)
    return jsonify({"success": True, "score": eval_result["score"], "details": eval_result["details"]})


@app.route("/logout")
def logout():
    session.pop("username", None)
    session.pop("is_admin", None)
    flash("Logout realizado!", "success")
    return redirect(url_for("login"))


@app.route("/relatorios")
@login_required
@admin_required  # Restringe as estatísticas aos administradores.
def relatorios():
    stats = get_analytics_stats()
    return render_template(
        "relatorios.html",
        total_views=stats["total_views"],
        total_users=stats["total_users"],
        total_teams=stats["total_teams"],
        top_searches=stats["top_searches"],
        top_pokemon=stats["top_pokemon"],
        top_pages=stats["top_pages"],
    )


if __name__ == "__main__":
    # CORRIGIDO: debug controlado por variavel de ambiente (FLASK_DEBUG=1).
    app.run(debug=DEBUG)