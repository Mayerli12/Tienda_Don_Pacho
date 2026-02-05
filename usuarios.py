from database import connect_db

db = connect_db()
if db is not None:
    # Borramos si existía algo antes para empezar de cero
    db.usuarios.delete_many({})
    
    # Creamos los dos roles que pide tu informe
    usuarios = [
        {
            "nombre": "Don Pacho",
            "email": "admin@tienda.com",
            "password": "pacho123", # En un sistema real iría encriptada
            "rol": "admin"
        },
        {
            "nombre": "Ayudante",
            "email": "apoyo@tienda.com",
            "password": "apoyo123",
            "rol": "ayudante"
        }
    ]
    
    db.usuarios.insert_many(usuarios)
    print("¡Usuarios iniciales creados con éxito!")