import time
from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb+srv://zate:qwerty123@cluster0.ilnrrjy.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")

db = client["VENTAS_2"]
raw = db["Registros"]
doc = db["Registros_DOC"]


    
def to_number(val):
    # Convierte strings de precio tipo en numero 
    if val in ["#N/D", None, "", " "]:
        return None
    # Si es Mongo NumberInt, Long o Double
    if isinstance(val, dict):
        if "$numberInt" in val:
            return int(val["$numberInt"])
        if "$numberLong" in val:
            return int(val["$numberLong"])
        if "$numberDouble" in val:
            return int(float(val["$numberDouble"]))  # convertimos a entero
        return None

    # quitamos el punto para que quede como numero entero'
    if isinstance(val, str):
        val = val.replace(".", "")  # remover separador de miles
        if val.isdigit():
            return int(val)
        try:
            return int(float(val))
        except:
            return None

    # Cualquier otro caso
    try:
        return int(val)
    except:
        return None

def to_date(val):
   # Convierte BSON Date o string y filtra '#N/D'.
    if val in ["#N/D", None, ""]:
        return None
    try:
        if isinstance(val, dict) and "$date" in val:
            ms = int(val["$date"]["$numberLong"])
            return datetime.utcfromtimestamp(ms / 1000)
        return datetime.strptime(val, "%d/%m/%Y")
    except:
        return None

def clean_field(value):
    """Elimina '#N/D' y limpia espacios."""
    if value in ["#N/D", None, ""]:
        return None
    if isinstance(value, str):
        return value.strip()
    return value

while True:
    processed_ids = {d["id"] for d in doc.find({}, {"id": 1})}

    new_rows = raw.find({"_id": {"$nin": list(processed_ids)}})

    for r in new_rows:

        cleaned = {
            "id": str(r["_id"]),
            "date": to_date(r.get("date")),
            "prod_id": to_number(r.get("prod_id")),
            "prod_name": clean_field(r.get("prod_name")),
            "prod_name_long": clean_field(r.get("prod_name_long")),
            "prod_brand": clean_field(r.get("prod_brand")),
            "category": clean_field(r.get("category")),
            "subcategory": clean_field(r.get("subcategory")),
            "tags": clean_field(r.get("tags")),
            "prod_unit_price": to_number(r.get("prod_unit_price")),
            "prod_units": clean_field(r.get("prod_units")),
            "prod_icon": clean_field(r.get("prod_icon")),
            "prod_source": clean_field(r.get("prod_source")),
            "source_type": to_number(r.get("source_type")),
            "cant_sell": to_number(r.get("cant_sell"))
        }

        # Eliminar llaves con valores None (por "#N/D")
        cleaned = {k: v for k, v in cleaned.items() if v is not None}

        doc.replace_one({"id": cleaned["id"]}, cleaned, upsert=True)
    print("Esperando nuevos registros...")
    
    time.sleep(2)
