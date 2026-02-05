from pymongo import MongoClient
import certifi # Esto es súper importante para que no te dé error de conexión

# RECUERDA: Cambia <password> por la contraseña que creaste (ej: Pacho1234)
# Tu cadena de conexión se saca del botón "Connect" -> "Drivers"
uri = "mongodb+srv://admin_pacho:Pacho1234@cluster0.8waor14.mongodb.net/?appName=Cluster0"

def connect_db():
    try:
        # tlsCAFile=certifi.where() es el secreto para que conecte a la primera
        client = MongoClient(uri, tlsCAFile=certifi.where())
        db = client['DonPachoDB']
        # Esto nos avisará en la terminal si ya funcionó
        print("¡Conectado exitosamente a MongoDB Atlas!")
        return db
    except Exception as e:
        print(f"Error de conexión: {e}")
        return None
if __name__ == "__main__":
    print("Probando conexión...")
    base_datos = connect_db()
    if base_datos is not None:
        print("¡CONECTADO EXITOSAMENTE A MONGO ATLAS!")
    else:
        print("No se pudo conectar.")