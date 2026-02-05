from database import connect_db

db = connect_db()
# Limpiar datos viejos
db.productos.delete_many({})
db.proveedores.delete_many({})

# Productos de ejemplo (Perecederos y no perecederos)
db.productos.insert_many([
    {"nombre": "Leche (Perecedero)", "stock": 5, "stock_minimo": 10, "precio": 0.90, "tipo": "perecedero"},
    {"nombre": "Arroz 1kg", "stock": 50, "stock_minimo": 20, "precio": 1.20, "tipo": "no perecedero"},
    {"nombre": "Pan (Perecedero)", "stock": 2, "stock_minimo": 15, "precio": 0.15, "tipo": "perecedero"}
])

# Proveedores de ejemplo
db.proveedores.insert_many([
    {"nombre": "Distribuidora Lácteos", "telefono": "09999999", "email": "ventas@lacteos.com"},
    {"nombre": "Arrocera Nacional", "telefono": "08888888", "email": "pedidos@arroz.com"}
])
print("Datos de prueba cargados")