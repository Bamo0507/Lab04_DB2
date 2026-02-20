import csv
import os
import random
from datetime import date, timedelta

PRODUCTOS_CSV = "productos.csv"
CLIENTES_CSV = "clientes.csv"
SALIDA_CSV = "ventas.csv"

TOTAL_VENTAS = 1000
VENTAS_FEB_2026 = 350

# Rango para resto de ventas
RANGO_INICIO = date(2025, 2, 1)
RANGO_FIN = date(2026, 1, 31)

FEB_2026_INICIO = date(2026, 2, 1)
FEB_2026_FIN = date(2026, 2, 28)

SEED = 42

TOP_CLIENTES = [1, 2, 3, 4, 5]
TOP_PRODUCTOS = [1, 2, 3, 4, 5]

CANTIDADES = [(1, 50), (2, 28), (3, 14), (4, 6), (5, 2)]

def elegir_con_pesos(ids, top_ids, peso_top=3, peso_normal=1):
    pesos = [peso_top if i in top_ids else peso_normal for i in ids]
    return random.choices(ids, weights=pesos, k=1)[0]


def elegir_cantidad():
    valores = [c for (c, _) in CANTIDADES]
    pesos = [w for (_, w) in CANTIDADES]
    return random.choices(valores, weights=pesos, k=1)[0]


def fecha_aleatoria(inicio: date, fin: date) -> date:
    delta = (fin - inicio).days
    return inicio + timedelta(days=random.randint(0, delta))


def cargar_productos(path_csv: str):
    precio_por_id = {}
    ids = []
    with open(path_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = int(row["_id"])
            precio = float(row["precio"])
            ids.append(pid)
            precio_por_id[pid] = precio

    if not ids:
        raise ValueError("productos.csv está vacío o no se pudo leer correctamente.")

    return ids, precio_por_id


def cargar_clientes(path_csv: str):
    ids = []
    with open(path_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ids.append(int(row["_id"]))

    return ids if ids else None


def main():
    random.seed(SEED)

    ids_productos, precio_por_id = cargar_productos(PRODUCTOS_CSV)
    ids_clientes = cargar_clientes(CLIENTES_CSV)

    filas = []

    # Generar 350 ventas en febrero 2026
    for i in range(1, VENTAS_FEB_2026 + 1):
        cliente_id = elegir_con_pesos(ids_clientes, TOP_CLIENTES, peso_top=4, peso_normal=1)
        producto_id = elegir_con_pesos(ids_productos, TOP_PRODUCTOS, peso_top=4, peso_normal=1)
        cantidad = elegir_cantidad()

        precio_unitario = precio_por_id[producto_id]
        costo_total = round(precio_unitario * cantidad, 2)

        fecha = fecha_aleatoria(FEB_2026_INICIO, FEB_2026_FIN).isoformat()

        filas.append(
            {
                "_id": i,
                "cliente_id": cliente_id,
                "producto_id": producto_id,
                "cantidad": cantidad,
                "costo_total": costo_total,
                "fecha_compra": fecha,
            }
        )

    # Generar 650 ventas entre feb 2025 y ene 2026
    for i in range(VENTAS_FEB_2026 + 1, TOTAL_VENTAS + 1):
        # Sesgo un poco menor en el resto del año para que no sea exagerado
        cliente_id = elegir_con_pesos(ids_clientes, TOP_CLIENTES, peso_top=3, peso_normal=1)
        producto_id = elegir_con_pesos(ids_productos, TOP_PRODUCTOS, peso_top=3, peso_normal=1)
        cantidad = elegir_cantidad()

        precio_unitario = precio_por_id[producto_id]
        costo_total = round(precio_unitario * cantidad, 2)

        fecha = fecha_aleatoria(RANGO_INICIO, RANGO_FIN).isoformat()

        filas.append(
            {
                "_id": i,
                "cliente_id": cliente_id,
                "producto_id": producto_id,
                "cantidad": cantidad,
                "costo_total": costo_total,
                "fecha_compra": fecha,
            }
        )

    # Mezclar el orden para que no queden las 350 juntas
    random.shuffle(filas)

    # Reasignar _id para que queden 1..1000
    for idx, row in enumerate(filas, start=1):
        row["_id"] = idx

    # Escribir CSV
    with open(SALIDA_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["_id", "cliente_id", "producto_id", "cantidad", "costo_total", "fecha_compra"],
        )
        writer.writeheader()
        writer.writerows(filas)

    print(f"Total ventas: {len(filas)}")


main()