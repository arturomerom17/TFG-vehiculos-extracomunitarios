"""
src/extractors/extract_datacomex.py
====================================
Carga los ficheros CSV exportados manualmente desde el portal Datacomex
(https://datacomex.comercio.es/) y los prepara para la fase de transformación.

Cómo obtener los ficheros:
  1. Ir a https://datacomex.comercio.es/
  2. Seleccionar: Flujo = Importación (y repetir para Exportación)
  3. Período = 2010-2024  |  Capítulo = 87  |  País = Extracomunitarios
  4. Exportar como CSV y guardar en data/raw/datacomex/
"""

import pandas as pd
import os
from datetime import datetime

RAW_PATH = "data/raw/datacomex"
OUT_PATH = "data/interim"
LOG_FILE = "data/raw/download_log.txt"

FICHEROS = {
    "IMPORTACION": "datacomex_hs87_imp_2010_2024.csv",
    "EXPORTACION": "datacomex_hs87_exp_2010_2024.csv",
}

# Mapeo de nombres de columna habituales en Datacomex → nombres internos
COL_MAP = {
    "Año":              "año",
    "AÑO":              "año",
    "Pais":             "pais_nombre",
    "País":             "pais_nombre",
    "PAIS":             "pais_nombre",
    "CodPais":          "pais_cod_datacomex",
    "Valor":            "valor_eur",
    "VALOR":            "valor_eur",
    "Valor (Miles €)":  "valor_miles_eur",
    "Peso (Tm)":        "peso_tm",
    "SubCapitulo":      "subcap_hs",
    "SubCapítulo":      "subcap_hs",
}


def registrar_log(fichero: str, flujo: str, n_filas: int) -> None:
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
            f"{fichero} | {flujo} | {n_filas} filas | OK\n"
        )


def cargar_datacomex(fichero: str, flujo: str) -> pd.DataFrame:
    ruta = os.path.join(RAW_PATH, fichero)
    if not os.path.exists(ruta):
        print(f"  ⚠️  Fichero no encontrado: {ruta}")
        print("     Descárgalo desde https://datacomex.comercio.es/ y guárdalo ahí.")
        return pd.DataFrame()

    # Datacomex suele usar codificación latin1 y separador punto y coma
    df = pd.read_csv(ruta, sep=";", encoding="latin1", decimal=",", thousands=".")

    # Renombrar columnas al estándar interno
    df = df.rename(columns={k: v for k, v in COL_MAP.items() if k in df.columns})

    # Añadir columna de flujo
    df["flujo"] = flujo

    # Convertir valor a euros si viene en miles
    if "valor_miles_eur" in df.columns and "valor_eur" not in df.columns:
        df["valor_eur"] = df["valor_miles_eur"] * 1000
        df = df.drop(columns=["valor_miles_eur"])

    # Convertir peso de toneladas a kg si procede
    if "peso_tm" in df.columns:
        df["peso_kg"] = df["peso_tm"] * 1000
        df = df.drop(columns=["peso_tm"])

    # Filtros básicos de calidad
    df = df.dropna(subset=["año"])
    df["año"] = df["año"].astype(int)
    df = df[df["año"].between(2010, 2024)]

    registrar_log(fichero, flujo, len(df))
    print(f"  [{flujo}] Cargado: {len(df):,} filas | "
          f"Años: {df['año'].min()}–{df['año'].max()} | "
          f"Países: {df['pais_nombre'].nunique()} | "
          f"Nulos: {df.isnull().sum().sum()}")
    return df


def main():
    print("\n── Extracción Datacomex ──────────────────────────────────")
    os.makedirs(OUT_PATH, exist_ok=True)
    frames = []
    for flujo, fichero in FICHEROS.items():
        df = cargar_datacomex(fichero, flujo)
        if not df.empty:
            frames.append(df)

    if frames:
        df_total = pd.concat(frames, ignore_index=True)
        salida = os.path.join(OUT_PATH, "datacomex_interim.csv")
        df_total.to_csv(salida, sep=";", index=False, encoding="utf-8")
        print(f"\n  ✅ Guardado en {salida}  ({len(df_total):,} filas)")
    else:
        print("\n  ⚠️  No se encontraron ficheros Datacomex. Ver instrucciones en README.")


if __name__ == "__main__":
    main()
