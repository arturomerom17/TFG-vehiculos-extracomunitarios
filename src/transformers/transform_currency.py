"""
src/transformers/transform_currency.py
========================================
Convierte los valores monetarios de dólares USD a euros (EUR) utilizando
los tipos de cambio medios anuales publicados por el Banco Central Europeo.
Solo se aplica a los registros procedentes de UN Comtrade (valor en USD).
"""

import pandas as pd
import os

INT_PATH = "data/interim"

# Tipos de cambio EUR/USD medios anuales (fuente: BCE / ECB Statistical Data Warehouse)
# 1 EUR = X USD
TCE_EUR_USD = {
    2010: 1.3257, 2011: 1.3920, 2012: 1.2848, 2013: 1.3281,
    2014: 1.3285, 2015: 1.0850, 2016: 1.1069, 2017: 1.1297,
    2018: 1.1810, 2019: 1.1195, 2020: 1.1422, 2021: 1.1827,
    2022: 1.0530, 2023: 1.0813, 2024: 1.0850,
}


def convertir_usd_a_eur(df: pd.DataFrame) -> pd.DataFrame:
    """
    Para las filas de fuente='comtrade' con valor en USD,
    calcula valor_eur = valor_usd / tipo_cambio.
    Las filas de Datacomex y Eurostat ya vienen en EUR y no se modifican.
    """
    if "valor_usd" not in df.columns:
        return df  # ya está en EUR

    mask_comtrade = df["fuente"] == "comtrade"
    df.loc[mask_comtrade, "tce"] = df.loc[mask_comtrade, "año"].map(TCE_EUR_USD)
    df.loc[mask_comtrade, "valor_eur"] = (
        df.loc[mask_comtrade, "valor_usd"] / df.loc[mask_comtrade, "tce"]
    )
    df = df.drop(columns=["valor_usd", "tce"], errors="ignore")

    sin_tce = df.loc[mask_comtrade, "valor_eur"].isna().sum()
    if sin_tce > 0:
        print(f"  ⚠️  {sin_tce} registros de Comtrade sin tipo de cambio aplicable")
    return df


def main():
    print("\n── Conversión USD → EUR ──────────────────────────────────")
    ruta = os.path.join(INT_PATH, "aligned_interim.csv")
    if not os.path.exists(ruta):
        print(f"  ⚠️  No encontrado: {ruta}")
        return

    df = pd.read_csv(ruta, sep=";", encoding="utf-8")
    n_antes = df["valor_eur"].isna().sum() if "valor_eur" in df.columns else "n/a"
    df = convertir_usd_a_eur(df)
    n_despues = df["valor_eur"].isna().sum()
    print(f"  Nulos en valor_eur antes: {n_antes}  |  después: {n_despues}")

    salida = os.path.join(INT_PATH, "currency_interim.csv")
    df.to_csv(salida, sep=";", index=False, encoding="utf-8")
    print(f"  ✅ Guardado: {len(df):,} filas → {salida}")


if __name__ == "__main__":
    main()
