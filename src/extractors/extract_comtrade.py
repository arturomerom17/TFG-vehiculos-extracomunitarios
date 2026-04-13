"""
src/extractors/extract_comtrade.py
====================================
Descarga datos de comercio de vehículos (HS-87) de España con países
extracomunitarios desde la API REST de UN Comtrade Plus.

Documentación API: https://comtradeplus.un.org/
Requiere registro gratuito para obtener una API key.
"""

import requests
import pandas as pd
import time
import os
import json
from datetime import datetime

OUT_PATH   = "data/raw/comtrade"
INT_PATH   = "data/interim"
LOG_FILE   = "data/raw/download_log.txt"

# Endpoint principal de UN Comtrade Plus
BASE_URL = "https://comtradeapi.un.org/data/v1/get/C/A/HS"

# ── Configuración ────────────────────────────────────────────────────
# Pon aquí tu API key gratuita de comtradeplus.un.org
API_KEY = "TU_API_KEY_AQUI"

# Códigos de países extracomunitarios (muestra; completar con los 70)
EXTRA_UE_CODES = [
    "156",  # China
    "392",  # Japón
    "792",  # Turquía
    "410",  # Corea del Sur
    "826",  # Reino Unido
    "504",  # Marruecos
    "356",  # India
    "484",  # México
    "840",  # EE.UU.
    "764",  # Tailandia
    "076",  # Brasil
    "012",  # Argelia
    "682",  # Arabia Saudí
    "784",  # EAU
    "376",  # Israel
]


def descargar_año_flujo(año: int, flujo: str) -> pd.DataFrame:
    """
    Descarga importaciones (M) o exportaciones (X) de España,
    capítulo HS-87, para un año concreto.
    """
    params = {
        "reporterCode": "724",          # España
        "cmdCode":      "87",           # Capítulo HS-87 Vehículos
        "flowCode":     flujo,          # 'M' = imports, 'X' = exports
        "period":       str(año),
        "partnerCode":  ",".join(EXTRA_UE_CODES),
        "format_output": "JSON",
        "max_records":   "500",
        "subscription-key": API_KEY,
    }
    try:
        r = requests.get(BASE_URL, params=params, timeout=30)
        r.raise_for_status()
        data = r.json().get("data", [])
        df = pd.json_normalize(data)
        time.sleep(1.2)  # Respetar límite de la API (≈ 1 petición/segundo)
        return df
    except requests.exceptions.RequestException as e:
        print(f"    ⚠️  Error descargando {año} {flujo}: {e}")
        return pd.DataFrame()


def normalizar_comtrade(df: pd.DataFrame, flujo: str) -> pd.DataFrame:
    """Selecciona y renombra las columnas relevantes de UN Comtrade."""
    if df.empty:
        return df
    col_map = {
        "period":          "año",
        "reporterCode":    "pais_reporter_cod",
        "partnerCode":     "pais_cod_un",
        "partnerDesc":     "pais_nombre",
        "cmdCode":         "subcap_hs",
        "primaryValue":    "valor_usd",
        "netWgt":          "peso_kg",
        "qty":             "unidades",
    }
    df = df.rename(columns={k: v for k, v in col_map.items() if k in df.columns})
    df["flujo"]  = "IMPORTACION" if flujo == "M" else "EXPORTACION"
    df["fuente"] = "comtrade"
    # Mantener solo columnas relevantes
    cols = [c for c in col_map.values() if c in df.columns] + ["flujo", "fuente"]
    return df[cols]


def main():
    print("\n── Extracción UN Comtrade ────────────────────────────────")

    if API_KEY == "TU_API_KEY_AQUI":
        print("  ⚠️  No se ha configurado API key de UN Comtrade.")
        print("     Regístrate en https://comtradeplus.un.org/ (gratuito)")
        print("     y edita la variable API_KEY en este fichero.")
        return

    os.makedirs(OUT_PATH, exist_ok=True)
    frames = []
    for año in range(2010, 2025):
        for flujo in ["M", "X"]:
            print(f"    Descargando {año} {'IMP' if flujo=='M' else 'EXP'}...", end=" ")
            df = descargar_año_flujo(año, flujo)
            if not df.empty:
                df = normalizar_comtrade(df, flujo)
                frames.append(df)
                print(f"{len(df)} registros")
            else:
                print("sin datos")

    if frames:
        df_total = pd.concat(frames, ignore_index=True)
        # Guardar raw
        salida_raw = os.path.join(OUT_PATH, "comtrade_hs87_2010_2024.csv")
        df_total.to_csv(salida_raw, sep=";", index=False, encoding="utf-8")
        # Guardar interim
        os.makedirs(INT_PATH, exist_ok=True)
        salida_int = os.path.join(INT_PATH, "comtrade_interim.csv")
        df_total.to_csv(salida_int, sep=";", index=False, encoding="utf-8")
        print(f"\n  ✅ Guardado: {len(df_total):,} filas")
        # Log
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
                    f"comtrade_hs87_2010_2024.csv | AMBOS | {len(df_total)} filas | OK\n")


if __name__ == "__main__":
    main()
