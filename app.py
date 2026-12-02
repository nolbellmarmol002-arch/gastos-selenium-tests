from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "clave-secreta-gastos"

DB = "gastos.db"
USUARIO = "admin"
CLAVE = "1234"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS gastos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descripcion TEXT NOT NULL,
            monto REAL NOT NULL,
            categoria TEXT NOT NULL,
            fecha TEXT NOT NULL
        )"""
    )
    conn.commit()
    conn.close()


def validar(descripcion, monto, categoria, fecha):
    if not descripcion or not monto or not categoria or not fecha:
        return "Todos los campos son obligatorios"
    if len(descripcion) > 50:
        return "La descripción no puede pasar de 50 caracteres"
    try:
        valor = float(monto)
    except ValueError:
        return "El monto debe ser un número"
    if valor <= 0 or valor > 1000000:
        return "El monto debe estar entre 0.01 y 1,000,000"
    return None


@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form.get("usuario", "")
        clave = request.form.get("clave", "")
        if usuario == USUARIO and clave == CLAVE:
            session["logueado"] = True
            return redirect(url_for("gastos"))
        error = "Usuario o contraseña incorrectos"
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/gastos", methods=["GET", "POST"])
def gastos():
    if not session.get("logueado"):
        return redirect(url_for("login"))
    error = None
    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()
        monto = request.form.get("monto", "").strip()
        categoria = request.form.get("categoria", "").strip()
        fecha = request.form.get("fecha", "").strip()
        error = validar(descripcion, monto, categoria, fecha)
        if not error:
            conn = get_db()
            conn.execute(
                "INSERT INTO gastos (descripcion, monto, categoria, fecha) VALUES (?, ?, ?, ?)",
                (descripcion, float(monto), categoria, fecha),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("gastos"))
    conn = get_db()
    lista = conn.execute("SELECT * FROM gastos ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("gastos.html", gastos=lista, error=error)


@app.route("/gastos/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if not session.get("logueado"):
        return redirect(url_for("login"))
    conn = get_db()
    gasto = conn.execute("SELECT * FROM gastos WHERE id = ?", (id,)).fetchone()
    if gasto is None:
        conn.close()
        return redirect(url_for("gastos"))
    error = None
    if request.method == "POST":
        descripcion = request.form.get("descripcion", "").strip()
        monto = request.form.get("monto", "").strip()
        categoria = request.form.get("categoria", "").strip()
        fecha = request.form.get("fecha", "").strip()
        error = validar(descripcion, monto, categoria, fecha)
        if not error:
            conn.execute(
                "UPDATE gastos SET descripcion=?, monto=?, categoria=?, fecha=? WHERE id=?",
                (descripcion, float(monto), categoria, fecha, id),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("gastos"))
    conn.close()
    return render_template("editar.html", gasto=gasto, error=error)


@app.route("/gastos/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    if not session.get("logueado"):
        return redirect(url_for("login"))
    conn = get_db()
    conn.execute("DELETE FROM gastos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("gastos"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)