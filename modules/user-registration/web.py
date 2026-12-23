import secrets
from flask import Flask, render_template, request, redirect, url_for, flash
from service import register_user

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)


@app.route("/", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        result = register_user(name, email, password)

        if result["ok"]:
            flash("Регистрация успешна! Подтверждение почты (демо) выполнено.", "success")
            return redirect(url_for("success"))
        else:
            flash(result["error"], "error")

    return render_template("register.html")


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
