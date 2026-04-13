"""
src/extractors/extract_eurostat.py
====================================
Descarga datos de comercio extra-UE de vehículos de España desde la API
de Eurostat (https://ec.europa.eu/eurostat/data/database).

Dataset utilizado: DS-016894 – Extra-EU trade by partner and product (HS)
"""

import requests
import pandas as pd
import os
from datetime import datetime

OUT_PATH = "data/interim"
LOG_FILE = "data/raw/download_log.txt"

# Base URL de la API de Eurostat (formato JSON)
BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
DATASET  = "DS-016894"


def descargar_eurostat(flujo_code: str) -> pd.DataFrame:
    """
    Descarga datos de la tabla DS-016894 para España y HS87.
    flujo_code: '1' = importaciones, '2' = exportaciones
    """
    params = {
        "format":   "JSON",
        "lang":     "EN",
        "REPORTER": "ES",           # España
        "PRODUCT":  "87",           # Capítulo HS-87
        "FLOW":     flujo_code,
        "PERIOD":   "2010,2011,2012,2013,2014,2015,2016,2017,"
                    "2018,2019,2020,2021,2022,2023,2024",
    }
    url = f"{BASE_URL}/{DATASET}"
    try:
        r = requests.get(url, params=params, timeout=60)
        r.raise_for_status()
        datos = r.json()
        # Parsear estructura de Eurostat (formato SDMX-like)
        values  = datos.get("value", {})
        dims    = datos.get("dimension", {})
        geo     = dims.get("partner", {}).get("category", {}).get("index", {})
        time_   = dims.get("time",    {}).get("category", {}).get("index", {})
        rows = []
        for geo_code, geo_idx in geo.items():
            for time_code, time_idx in time_.items():
                key = str(geo_idx * len(time_) + time_idx)
                if key in values:
                    rows.append({
                        "año":          int(time_code),
                        "pais_cod_un":  geo_code,
                        "valor_eur":    float(values[key]) * 1000,  # suele venir en miles
                        "flujo":        "IMPORTACION" if flujo_code == "1" else "EXPORTACION",
                        "fuente":       "eurostat",
                    })
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"  ⚠️  Error Eurostat (flujo={flujo_code}): {e}")
        return pd.DataFrame()


def main():
    print("\n── Extracción Eurostat ───────────────────────────────────")
    os.makedirs(OUT_PATH, exist_ok=True)
    frames = []
    for flujo_code, nombre in [("1", "IMPORTACION"), ("2", "EXPORTACION")]:
        print(f"  Descargando {nombre}...", end=" ")
        df = descargar_eurostat(flujo_code)
        if not df.empty:
            frames.append(df)
            print(f"{len(df):,} registros")
        else:
            print("sin datos")

    if frames:
        df_total = pd.concat(frames, ignore_index=True)
        salida   = os.path.join(OUT_PATH, "eurostat_interim.csv")
        df_total.to_csv(salida, sep=";", index=False, encoding="utf-8")
        print(f"\n  ✅ Guardado: {len(df_total):,} filas → {salida}")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
                    f"eurostat_DS016894 | AMBOS | {len(df_total)} filas | OK\n")


if __name__ == "__main__":
    main()
