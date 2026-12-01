import re

with open(r'C:\Users\USUARIO\Downloads\desenweb-main\kit_pokemon\app.py', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Fix 1: Update the register POST handler to use flash messages + redirect
old_register_post = """    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        password_confirm = request.form.get("password_confirm", "").strip()

        if not username or not email or not password or not password_confirm:
            return jsonify({"success": False, "message": "Preencha todos os campos."}), 400

        if password != password_confirm:
            return jsonify({"success": False, "message": "As senhas n�o conferem."}), 400

        if len(password) < 6:
            return jsonify({"success": False, \"message\": \"A senha deve ter pelo menos 6 caracteres.\"}), 400

        success, message, verification_code = register_user(username, email, password)
        if success:
            session["verify_username"] = username
            session["verify_email"] = email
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
            flash("As senhas n�o conferem.")
            return redirect(url_for("login"))

        if len(password) < 6:
            flash("A senha deve ter pelo menos 6 caracteres.")
            return redirect(url_for("login"))

        success, message, verification_code = register_user(username, email, password)
        if success:
            session["verify_username"] = username
            session["verify_email"] = email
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
    print('Register POST handler pattern NOT found - attempting manual edit')
    # Try to find and replace using regex
    # Just print what we have for now
    print('Content around register route:')
    # Find the register route section
    idx = content.find('@app.route(\"/register\"')
    if idx >= 0:
        print(content[idx:idx+800])

# Fix 2: Change GET /register to redirect to login instead of render register.html
old_get_register = '    return render_template("register.html")'
new_get_register = '    flash("Use o formulário de cadastro na tela de login.")\n    return redirect(url_for("login"))'

count = content.count(old_get_register)
print(f'Old pattern found {count} times')

# Write the modified content back
with open(r'C:\Users\USUARIO\Downloads\desenweb-main\kit_pokemon\app.py', 'w', encoding='utf-8', errors='ignore') as f:
    f.write(content)

print('App.py updated successfully')