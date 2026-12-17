"""Convierte los archivos de NHANES 2017-2018 de formato SAS Transport (.xpt) a .csv.

Uso: colocar este script en la carpeta donde están los .xpt (o indicar la ruta
en CARPETA) y ejecutarlo con: python convertir_xpt_a_csv.py
"""
from pathlib import Path

import pandas as pd

CARPETA = Path(__file__).resolve().parent  # cambiar si los .xpt están en otra carpeta
TABLAS = ["DEMO_J", "ALB_CR_J", "GHB_J"]

for nombre in TABLAS:
    df = pd.read_sas(CARPETA / f"{nombre}.xpt", format="xport")
    print(f"{nombre} → filas: {df.shape[0]} | columnas: {df.shape[1]}")
    df.to_csv(CARPETA / f"{nombre}.csv", index=False)

print("Listo: CSV creados en", CARPETA)
