import re

with open(r'C:\Users\USUARIO\Downloads\desenweb-main\kit_pokemon\app.py', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Replace the login POST handling section
old_login_post = """    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            return jsonify({"success": False, "message": "Preencha todos os campos."}), 400

        success, message, user_data = authenticate_user(username, password)
        if success:
            session["username"] = username
            return jsonify({"success": True, "redirect": url_for("dashboard")})
        return jsonify({"success": False, "message": message}), 401"""

new_login_post = """    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            flash("Preencha todos os campos.")
            return redirect(url_for("login"))

        success, message, user_data = authenticate_user(username, password)
        if success:
            session["username"] = username
            flash("Login realizado com sucesso!")
            return redirect(url_for("dashboard"))
        flash(message)
        return redirect(url_for("login"))"""

if old_login_post in content:
    content = content.replace(old_login_post, new_login_post)
    print('Login POST handler updated')
else:
    print('Login POST handler pattern not found')

# Replace the register POST handling section
old_register_post = """    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        password_confirm = request.form.get("password_confirm", "").strip()

        if not username or not email or not password or not password_confirm:
            return jsonify({"success": False, "message": "Preencha todos os campos."}), 400

        if password != password_confirm:
            return jsonify({"success": False, "message": "As senhas não conferem."}), 400

        if len(password) < 6:
            return jsonify({"success": False, "message": "A senha deve ter pelo menos 6 caracteres."}), 400

        success, message, verification_code = register_user(username, email, password)
        if success:
            from core.email_service import send_verification_email as svc
            send_result = svc(email, username, verification_code)
            return jsonify({
                "success": True,
                "message": message,
                "email_sent": send_result["sent"] if isinstance(send_result, dict) else True,
            })
        return jsonify({"success": False, "message": message}), 400"""

new_register_post = """    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        password_confirm = request.form.get("password_confirm", "").strip()

        if not username or not email or not password or not password_confirm:
            flash("Preencha todos os campos.")
            return redirect(url_for("login"))

        if password != password_confirm:
            flash("As senhas não conferem.")
            return redirect(url_for("login"))

        if len(password) < 6:
            flash("A senha deve ter pelo menos 6 caracteres.")
            return redirect(url_for("login"))

        success, message, verification_code = register_user(username, email, password)
        if success:
            from core.email_service import send_verification_email as svc
            send_result = svc(email, username, verification_code)
            if send_result if isinstance(send_result, bool) else send_result.get("sent", False):
                flash("Cadastro realizado! Verifique seu e-mail para ativar a conta.")
            else:
                flash("Cadastro criado, mas falha ao enviar e-mail.")
            return redirect(url_for("login"))
        flash(message)
        return redirect(url_for("login"))"""

if old_register_post in content:
    content = content.replace(old_register_post, new_register_post)
    print('Register POST handler updated')
else:
    print('Register POST handler pattern not found')

# Write the modified content back
with open(r'C:\Users\USUARIO\Downloads\desenweb-main\kit_pokemon\app.py', 'w', encoding='utf-8', errors='ignore') as f:
    f.write(content)

print('App.py updated successfully')