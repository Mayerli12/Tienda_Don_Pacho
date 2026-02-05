from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import connect_db
from bson.objectid import ObjectId
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = "pacho_clave_secreta"
db = connect_db()

# --- 1. ACCESO Y SEGURIDAD ---

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')
    user = db.usuarios.find_one({"email": email, "password": password})
    
    if user:
        session['user_id'] = str(user['_id'])
        session['rol'] = user['rol']
        session['nombre'] = user['nombre']
        if user['rol'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('ayudante_dashboard'))
    
    flash("Error: Credenciales incorrectas")
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# --- 2. PANELES PRINCIPALES (VISTAS) ---

@app.route('/admin')
def admin_dashboard():
    if 'rol' in session and session['rol'] == 'admin':
        return render_template('admin.html')
    return redirect(url_for('index'))

@app.route('/inventario')
def ver_inventario():
    if 'rol' in session and session['rol'] == 'admin':
        productos = list(db.productos.find())
        return render_template('inventario.html', productos=productos)
    return redirect(url_for('index'))

@app.route('/proveedores')
def ver_proveedores():
    if 'rol' in session and session['rol'] == 'admin':
        proveedores = list(db.proveedores.find())
        return render_template('proveedores.html', proveedores=proveedores)
    return redirect(url_for('index'))

@app.route('/ventas_admin')
def ventas_admin():
    if 'rol' in session and session['rol'] == 'admin':
        productos = list(db.productos.find())
        return render_template('ventas_admin.html', productos=productos)
    return redirect(url_for('index'))

@app.route('/reportes')
def ver_reportes():
    if 'rol' in session and session['rol'] == 'admin':
        fecha_filtro = request.args.get('fecha', datetime.now().strftime("%Y-%m-%d"))
        ventas = list(db.ventas.find({"fecha": {"$regex": f"^{fecha_filtro}"}}).sort("fecha", -1))
        total = sum(v['total'] for v in ventas)
        return render_template('reportes.html', ventas=ventas, total_dia=total, fecha_actual=fecha_filtro)
    return redirect(url_for('index'))

@app.route('/ayudante')
def ayudante_dashboard():
    if 'rol' in session and session['rol'] == 'ayudante':
        productos = list(db.productos.find())
        return render_template('ayudante.html', productos=productos)
    return redirect(url_for('index'))

# --- 3. GESTIÓN DE PROVEEDORES Y HISTORIAL ---

@app.route('/historial_proveedor/<nombre_prov>')
def historial_proveedor(nombre_prov):
    if 'rol' in session and session['rol'] == 'admin':
        pedidos = list(db.pedidos.find({"proveedor": nombre_prov}).sort("fecha", -1))
        return render_template('historial_proveedor.html', nombre=nombre_prov, pedidos=pedidos)
    return redirect(url_for('index'))

@app.route('/registrar_pedido', methods=['POST'])
def registrar_pedido():
    if 'rol' in session and session['rol'] == 'admin':
        db.pedidos.insert_one({
            "proveedor": request.form.get('proveedor'),
            "producto": request.form.get('producto'),
            "cantidad": int(request.form.get('cantidad')),
            "costo_total": float(request.form.get('costo_total')),
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        flash("Pedido registrado correctamente")
        return redirect(url_for('ver_proveedores'))
    return redirect(url_for('index'))

# --- 4. ACCIONES DE DATOS (PRODUCTOS Y PROVEEDORES) ---

@app.route('/agregar_producto', methods=['POST'])
def agregar_producto():
    if 'rol' in session and session['rol'] == 'admin':
        db.productos.insert_one({
            "nombre": request.form.get('nombre'),
            "stock": int(request.form.get('stock')),
            "stock_minimo": int(request.form.get('stock_minimo')),
            "precio": float(request.form.get('precio')),
            "tipo": request.form.get('tipo')
        })
        return redirect(url_for('ver_inventario'))
    return redirect(url_for('index'))

@app.route('/agregar_provider', methods=['POST'])
def agregar_proveedor():
    if 'rol' in session and session['rol'] == 'admin':
        db.proveedores.insert_one({
            "nombre": request.form.get('nombre'),
            "telefono": request.form.get('telefono'),
            "email": request.form.get('email'),
            "descripcion": request.form.get('descripcion')
        })
        return redirect(url_for('ver_proveedores'))
    return redirect(url_for('index'))

# --- 5. LÓGICA DE VENTAS (EL CARRITO) ---

@app.route('/finalizar_venta_multiple', methods=['POST'])
def finalizar_venta_multiple():
    if 'rol' in session:
        datos_json = request.form.get('datos_venta')
        
        if not datos_json or datos_json == "[]":
            flash("Error: El carrito está vacío")
            return redirect(request.referrer)
            
        lista_productos = json.loads(datos_json)
        
        for item in lista_productos:
            producto_id = item['id']
            cantidad = int(item['cantidad'])
            
            # 1. Restamos stock en MongoDB
            db.productos.update_one(
                {"_id": ObjectId(producto_id)},
                {"$inc": {"stock": -cantidad}}
            )
            
            # 2. Guardamos registro de venta
            db.ventas.insert_one({
                "producto": item['nombre'],
                "cantidad": cantidad,
                "total": item['subtotal'],
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            
        flash("Venta completada con éxito")
        
        # Redirección inteligente según quién vendió
        if session['rol'] == 'admin':
            return redirect(url_for('ventas_admin'))
        else:
            return redirect(url_for('ayudante_dashboard'))
            
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)