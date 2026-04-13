"""
src/features/build_features.py
================================
Construye los indicadores derivados del dataset maestro y genera el
fichero final master_annual.csv en data/processed/.

Variables derivadas construidas:
  saldo_comercial      : Exportaciones - Importaciones (EUR)
  tasa_cobertura       : Exportaciones / Importaciones × 100 (%)
  cuota_importacion    : % sobre total importaciones extra-UE por año
  cuota_exportacion    : % sobre total exportaciones extra-UE por año
  tc_importaciones     : Tasa de crecimiento interanual importaciones (%)
  tc_exportaciones     : Tasa de crecimiento interanual exportaciones (%)
  log_imp              : Logaritmo natural de importaciones
  log_exp              : Logaritmo natural de exportaciones
  ihh_anual            : Índice Herfindahl-Hirschman por año
  periodo              : Categoría de subperíodo analítico
"""

import pandas as pd
import numpy as np
import os

INT_PATH = "data/interim"
OUT_PATH = "data/processed"

# Categorías de subperíodo
PERIODO_BINS   = [2009, 2012, 2018, 2020, 2022, 2024]
PERIODO_LABELS = ["Pre-crisis (2010-12)", "Expansión (2013-18)",
                  "Brexit/COVID (2019-20)", "Disrupciones (2021-22)",
                  "Reconfiguración (2023-24)"]


def pivotar_flujos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transforma el dataset de formato largo (una fila por flujo)
    a formato ancho (una fila por país-año con columnas imp y exp).
    """
    imp = (df[df["flujo"] == "IMPORTACION"]
           .groupby(["año", "pais_iso3", "nombre_pais", "region_geografica"])
           ["valor_eur"].sum()
           .reset_index()
           .rename(columns={"valor_eur": "valor_imp_eur"}))

    exp = (df[df["flujo"] == "EXPORTACION"]
           .groupby(["año", "pais_iso3"])
           ["valor_eur"].sum()
           .reset_index()
           .rename(columns={"valor_eur": "valor_exp_eur"}))

    merged = imp.merge(exp, on=["año", "pais_iso3"], how="outer")
    merged[["valor_imp_eur", "valor_exp_eur"]] = (
        merged[["valor_imp_eur", "valor_exp_eur"]].fillna(0)
    )
    return merged


def construir_features(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula todos los indicadores derivados."""
    df = df.sort_values(["pais_iso3", "año"]).copy()

    # 1. Saldo comercial
    df["saldo_comercial"] = df["valor_exp_eur"] - df["valor_imp_eur"]

    # 2. Tasa de cobertura (evitar división por cero)
    df["tasa_cobertura"] = np.where(
        df["valor_imp_eur"] > 0,
        df["valor_exp_eur"] / df["valor_imp_eur"] * 100,
        np.nan
    )

    # 3. Cuotas sobre el total extra-UE por año
    totales_imp = df.groupby("año")["valor_imp_eur"].transform("sum")
    totales_exp = df.groupby("año")["valor_exp_eur"].transform("sum")
    df["cuota_importacion"] = np.where(totales_imp > 0,
                                        df["valor_imp_eur"] / totales_imp * 100, np.nan)
    df["cuota_exportacion"] = np.where(totales_exp > 0,
                                        df["valor_exp_eur"] / totales_exp * 100, np.nan)

    # 4. Tasas de crecimiento interanuales
    df["tc_importaciones"] = (
        df.groupby("pais_iso3")["valor_imp_eur"]
          .pct_change() * 100
    )
    df["tc_exportaciones"] = (
        df.groupby("pais_iso3")["valor_exp_eur"]
          .pct_change() * 100
    )

    # 5. Transformación logarítmica (clip para evitar log(0))
    df["log_imp"] = np.log(df["valor_imp_eur"].clip(lower=1))
    df["log_exp"] = np.log(df["valor_exp_eur"].clip(lower=1))

    # 6. IHH por año (concentración de riesgo de aprovisionamiento)
    cuota_frac = (df["cuota_importacion"] / 100).fillna(0)
    ihh_serie  = (cuota_frac ** 2).groupby(df["año"]).transform("sum")
    df["ihh_anual"] = ihh_serie

    # 7. Período analítico
    df["periodo"] = pd.cut(df["año"], bins=PERIODO_BINS, labels=PERIODO_LABELS,
                           right=True, include_lowest=True)

    return df


def main():
    print("\n── Feature Engineering ──────────────────────────────────")
    ruta = os.path.join(INT_PATH, "clean_interim.csv")
    if not os.path.exists(ruta):
        ruta = os.path.join(INT_PATH, "aligned_interim.csv")
    if not os.path.exists(ruta):
        print("  ⚠️  No encontrado fichero limpio.")
        return

    df = pd.read_csv(ruta, sep=";", encoding="utf-8")

    # Pivotar flujos si están en formato largo
    if "flujo" in df.columns:
        df = pivotar_flujos(df)

    df = construir_features(df)

    # Estadísticas descriptivas básicas
    print(f"\n  Dataset maestro: {len(df):,} filas × {len(df.columns)} columnas")
    print(f"  Países: {df['pais_iso3'].nunique()} | Años: {df['año'].nunique()}")
    print("\n  Variables construidas:")
    for col in ["saldo_comercial","tasa_cobertura","cuota_importacion",
                "tc_importaciones","log_imp","ihh_anual","periodo"]:
        if col in df.columns:
            n_nulos = df[col].isna().sum()
            print(f"    {col:25s}: OK  (nulos: {n_nulos})")

    # Guardar dataset maestro final
    os.makedirs(OUT_PATH, exist_ok=True)
    csv_out  = os.path.join(OUT_PATH, "master_annual.csv")
    xlsx_out = os.path.join(OUT_PATH, "master_annual.xlsx")
    df.to_csv(csv_out,  sep=";", index=False, encoding="utf-8")
    df.to_excel(xlsx_out, index=False)
    print(f"\n  ✅ Dataset maestro guardado:")
    print(f"     CSV : {csv_out}")
    print(f"     XLSX: {xlsx_out}")


if __name__ == "__main__":
    main()
