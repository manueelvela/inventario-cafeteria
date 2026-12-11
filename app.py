import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

load_dotenv()

app = Flask(__name__)
database_url = os.getenv("DATABASE_URL", "sqlite:///cafeteria.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "cafeteria-pos-2026"

db = SQLAlchemy(app)


class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.String(60), nullable=False)
    precio = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)


with app.app_context():
    db.create_all()
    if Producto.query.count() == 0:
        productos_iniciales = [
            Producto(nombre="Espresso Americano", categoria="Bebidas Calientes", precio=42.00, stock=85),
            Producto(nombre="Capuchino Clásico", categoria="Bebidas Calientes", precio=55.00, stock=60),
            Producto(nombre="Cold Brew", categoria="Bebidas Frías", precio=65.00, stock=40),
            Producto(nombre="Croissant de Mantequilla", categoria="Panadería", precio=38.00, stock=8),
        ]
        db.session.add_all(productos_iniciales)
        db.session.commit()


@app.route("/")
def index():
    busqueda = request.args.get("q", "").strip()
    if busqueda:
        filtro = f"%{busqueda}%"
        productos = Producto.query.filter(
            (Producto.nombre.ilike(filtro)) | (Producto.categoria.ilike(filtro))
        ).order_by(Producto.id.asc()).all()
    else:
        productos = Producto.query.order_by(Producto.id.asc()).all()

    total_productos = len(productos)
    stock_bajo = sum(1 for p in productos if p.stock <= 10)
    return render_template(
        "index.html",
        productos=productos,
        busqueda=busqueda,
        total_productos=total_productos,
        stock_bajo=stock_bajo,
    )


@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        nuevo = Producto(
            nombre=request.form["nombre"].strip(),
            categoria=request.form["categoria"].strip(),
            precio=float(request.form["precio"]),
            stock=int(request.form["stock"]),
        )
        db.session.add(nuevo)
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("agregar.html")


@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    producto = Producto.query.get_or_404(id)
    if request.method == "POST":
        producto.nombre = request.form["nombre"].strip()
        producto.categoria = request.form["categoria"].strip()
        producto.precio = float(request.form["precio"])
        producto.stock = int(request.form["stock"])
        db.session.commit()
        return redirect(url_for("index"))
    return render_template("editar.html", producto=producto)


@app.route("/eliminar/<int:id>")
def eliminar(id):
    producto = Producto.query.get_or_404(id)
    db.session.delete(producto)
    db.session.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)