import os
import pandas as pd
from pymongo import MongoClient, ASCENDING
from datetime import datetime

from dotenv import load_dotenv

# Carga variables desde .env (si existe en el directorio actual)
load_dotenv()

MONGODB_URI = os.environ.get("MONGODB_URI")
DB_NAME = os.environ.get("MONGODB_DB")

PRODUCTOS_CSV = "productos.csv"
CLIENTES_CSV = "clientes.csv"
VENTAS_CSV = "ventas.csv"

COL_PRODUCTOS = "productos"
COL_CLIENTES = "clientes"
COL_VENTAS = "ventas"

def require_env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        raise RuntimeError(f"Falta la variable de entorno {name}.")
    return v

def df_to_records(df: pd.DataFrame):
    # Convierte NaNs a None para Mongo
    return df.where(pd.notnull(df), None).to_dict("records")

def main():
    uri = require_env("MONGODB_URI")
    client = MongoClient(uri)
    db = client[DB_NAME]

    productos = db[COL_PRODUCTOS]
    clientes = db[COL_CLIENTES]
    ventas = db[COL_VENTAS]

    df_prod = pd.read_csv(PRODUCTOS_CSV)
    df_cli = pd.read_csv(CLIENTES_CSV)
    df_ven = pd.read_csv(VENTAS_CSV)

    df_prod["_id"] = df_prod["_id"].astype(int)
    df_prod["precio"] = df_prod["precio"].astype(float)

    # Clientes
    df_cli["_id"] = df_cli["_id"].astype(int)

    # Ventas
    df_ven["_id"] = df_ven["_id"].astype(int)
    df_ven["cliente_id"] = df_ven["cliente_id"].astype(int)
    df_ven["producto_id"] = df_ven["producto_id"].astype(int)
    df_ven["cantidad"] = df_ven["cantidad"].astype(int)
    df_ven["costo_total"] = df_ven["costo_total"].astype(float)

    # "YYYY-MM-DD" a datetime (Mongo Date)
    df_ven["fecha_compra"] = pd.to_datetime(df_ven["fecha_compra"], format="%Y-%m-%d", errors="raise")

    # Insertar
    productos.insert_many(df_to_records(df_prod))
    clientes.insert_many(df_to_records(df_cli))
    ventas.insert_many(df_to_records(df_ven))

main()