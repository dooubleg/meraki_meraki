from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os
import json
from collections import defaultdict

# --- CONFIGURACIÓN ---
app = Flask(__name__)
app.secret_key = "meraki_secret_key"

DB_NAME = "meraki.db"

MERAKI_WHATSAPP = os.getenv("MERAKI_WHATSAPP", "527229805940")


# --- CONEXIÓN A LA BD ---
def create_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# --- INICIALIZACIÓN DE LA BD ---
def init_db():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_cliente TEXT NOT NULL,
            telefono TEXT NOT NULL,
            detalles TEXT NOT NULL,
            total REAL NOT NULL,
            estatus TEXT NOT NULL DEFAULT 'pendiente',
            tiempo_estimado TEXT
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pedido_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            nombre_producto TEXT NOT NULL,
            precio REAL NOT NULL,
            cantidad INTEGER NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos(id)
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL UNIQUE,
            contraseña TEXT NOT NULL
        );
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO admins (id, usuario, contraseña)
        VALUES (1, 'admin', '1234');
    """)

    conn.commit()
    conn.close()


init_db()


def get_items(pedido_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT nombre_producto, precio, cantidad
        FROM pedido_items
        WHERE pedido_id = ?
    """, (pedido_id,))
    items = cursor.fetchall()
    conn.close()
    return items


app.jinja_env.globals.update(get_items=get_items)


# --- RUTAS PÚBLICAS ---

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/menu")
def menu():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos")
    productos_rows = cursor.fetchall()
    conn.close()

    productos_por_cat = defaultdict(list)
    for p in productos_rows:
        productos_por_cat[p["categoria"]].append(p)

    return render_template("menu.html", productos=productos_por_cat)


@app.route("/pedido", methods=["POST"])
def pedido():
    nombre = request.form["nombre"]
    telefono = request.form["telefono"]
    detalles = request.form["detalles"]
    total = request.form["total"]
    items_json = request.form.get("items_json", "[]")

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pedidos (nombre_cliente, telefono, detalles, total)
        VALUES (?, ?, ?, ?)
    """, (nombre, telefono, detalles, total))

    pedido_id = cursor.lastrowid

    try:
        items = json.loads(items_json)
    except Exception:
        items = []

    for item in items:
        cursor.execute("""
            INSERT INTO pedido_items (pedido_id, nombre_producto, precio, cantidad)
            VALUES (?, ?, ?, ?)
        """, (
            pedido_id,
            item.get("nombre", "Producto"),
            item.get("precio", 0),
            item.get("cantidad", 1)
        ))

    conn.commit()
    conn.close()

    texto = (
        f"Hola, soy {nombre} y quiero confirmar este pedido:%0A"
        f"{detalles}%0A"
        f"Total: ${total}%0A"
        f"Número de pedido: PED-{pedido_id:03d}%0A"
        f"Mi teléfono: {telefono}"
    )

    wa_link = f"https://wa.me/{MERAKI_WHATSAPP}?text={texto}"

    return render_template(
        "confirmacion.html",
        nombre=nombre,
        total=total,
        pedido_id=pedido_id,
        estatus="pendiente",
        wa_link=wa_link
    )


# --- CLIENTES: CONSULTA DE PEDIDO ---

@app.route("/clientes")
def cliente_login():
    return render_template("cliente_login.html")


@app.route("/clientes/consultar", methods=["POST"])
def cliente_consultar():
    busqueda = request.form.get("busqueda", "").strip()

    pedido_id = None

    # Buscar por formato PED-001
    if busqueda.upper().startswith("PED-"):
        try:
            pedido_id = int(busqueda.upper().replace("PED-", ""))
        except ValueError:
            pedido_id = None

    # Buscar por número simple de pedido: 1, 2, 3
    elif busqueda.isdigit() and len(busqueda) <= 4:
        pedido_id = int(busqueda)

    conn = create_connection()
    cursor = conn.cursor()

    if pedido_id is not None:
        cursor.execute("""
            SELECT * FROM pedidos
            WHERE id = ?
            ORDER BY id DESC
        """, (pedido_id,))
    else:
        # Buscar por teléfono exacto
        cursor.execute("""
            SELECT * FROM pedidos
            WHERE telefono = ?
            ORDER BY id DESC
        """, (busqueda,))

    pedidos = cursor.fetchall()
    conn.close()

    return render_template(
        "cliente_pedidos.html",
        pedidos=pedidos,
        busqueda=busqueda
    )


# --- LOGIN ADMIN ---

@app.route("/admin")
def admin_login():
    return render_template("admin_login.html")


@app.route("/admin/login", methods=["POST"])
def admin_login_action():
    usuario = request.form["usuario"]
    contraseña = request.form["contraseña"]

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM admins WHERE usuario=? AND contraseña=?",
        (usuario, contraseña)
    )
    admin = cursor.fetchone()
    conn.close()

    if admin:
        session["admin"] = usuario
        return redirect("/admin/pedidos")
    else:
        return render_template(
            "admin_login.html",
            error="Usuario o contraseña incorrectos"
        )


# --- ADMIN: PEDIDOS ---

@app.route("/admin/pedidos")
def admin_pedidos():
    if "admin" not in session:
        return redirect("/admin")

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pedidos ORDER BY id DESC")
    pedidos = cursor.fetchall()
    conn.close()

    return render_template("admin_pedidos.html", pedidos=pedidos)


@app.route("/admin/pedidos/<int:id>")
def ver_pedido(id):
    if "admin" not in session:
        return redirect("/admin")

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pedidos WHERE id = ?", (id,))
    pedido = cursor.fetchone()

    cursor.execute("""
        SELECT nombre_producto, precio, cantidad
        FROM pedido_items
        WHERE pedido_id = ?
    """, (id,))
    items = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_pedido_detalle.html",
        pedido=pedido,
        items=items
    )


@app.route("/admin/pedidos/actualizar/<int:id>", methods=["POST"])
def actualizar_pedido(id):
    if "admin" not in session:
        return redirect("/admin")

    estatus = request.form.get("estatus")
    tiempo_estimado = request.form.get("tiempo_estimado")

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE pedidos
        SET estatus = ?, tiempo_estimado = ?
        WHERE id = ?
    """, (estatus, tiempo_estimado, id))

    conn.commit()
    conn.close()

    return redirect("/admin/pedidos")


@app.route("/admin/pedidos/eliminar/<int:id>", methods=["POST"])
def eliminar_pedido(id):
    if "admin" not in session:
        return redirect("/admin")

    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM pedido_items WHERE pedido_id = ?",
        (id,)
    )

    cursor.execute(
        "DELETE FROM pedidos WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin/pedidos")


# --- ADMIN: PRODUCTOS ---

@app.route("/admin/productos")
def admin_productos():
    if "admin" not in session:
        return redirect("/admin")

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    conn.close()

    return render_template("admin_productos.html", productos=productos)


@app.route("/admin/productos/agregar", methods=["POST"])
def agregar_producto():
    if "admin" not in session:
        return redirect("/admin")

    nombre = request.form["nombre"]
    categoria = request.form["categoria"]
    precio = float(request.form["precio"])

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO productos (nombre, categoria, precio)
        VALUES (?, ?, ?)
    """, (nombre, categoria, precio))
    conn.commit()
    conn.close()

    return redirect("/admin/productos")


@app.route("/admin/productos/eliminar/<int:id>")
def eliminar_producto(id):
    if "admin" not in session:
        return redirect("/admin")

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM productos WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin/productos")


# --- LOGOUT ---

@app.route("/admin/logout")
def logout():
    session.pop("admin", None)
    return redirect("/admin")


# --- RUN ---
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)