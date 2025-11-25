#qwerty123
from pymongo import MongoClient
import pandas as pd
import time
from datetime import datetime, timezone

client = MongoClient("mongodb+srv://zate:qwerty123@cluster0.ilnrrjy.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

db = client["VENTAS_2"]
collection = db["Registros"]

# Insertar prueba
# collection.insert_one({"test": "conexión exitosa"})
print("Conexión establecida y documento insertado.")

CSV_PATH = r"D:\yo\Universidad\Semestre 6\Electiva Herramientas Big Data\proyecto\datos_productos.csv"
# === LECTURA DEL CSV ===
try:
    df = pd.read_csv(
        CSV_PATH,
        sep=';',                # Forzar separador punto y coma
        encoding='utf-8',
        engine='python',
        on_bad_lines='skip'     # Ignorar filas dañadas
    )
    df.columns = df.columns.str.strip()  # Limpiar espacios en los nombres
    print(f"Columnas detectadas: {len(df.columns)}")
    print(f"Encabezados: {list(df.columns)}\n")
    print(df.head(3))
except Exception as e:
    print(f"Error al leer el CSV: {e}")
    exit()


print("\nIniciando envío de datos a MongoDB )...\n")

lote = 1        # número de filas por lote
intervalo = 30     # 30  segundos

for inicio in range(0, len(df), lote):
    final = inicio + lote
    batch = df.iloc[inicio:final] #extrae las filas del DataFrame del índice

    if batch.empty:
        break


    for i, row in batch.iterrows(): #recorre las filas
        try:
            data = row.to_dict() #convierte la fila a un diccionario json clave:valor
            data["timestamp"] = datetime.now(timezone.utc) #añade una marca temporal con zona UTC
            collection.insert_one(data) #inserta el documento en la colección de MongoDB
            print(f"Insertado ({i+1}/{len(df)}): {data.get('prod_name', 'sin nombre')}")
        except Exception as e:
            print(f"Error al insertar fila {i}: {e}")

    # Esperar 30 segundos antes de enviar el siguiente lote
    if final < len(df):
        print(f"Esperando 30 segundos antes del siguiente lote...")
        time.sleep(intervalo)

print("\nTodos los datos han sido enviados correctamente.")