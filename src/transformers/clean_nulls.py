"""
src/transformers/clean_nulls.py
=================================
Trata los valores nulos del dataset integrado mediante:
  - Forward-fill (límite 1 año) para variables críticas de valor
  - Backward-fill para el primer año de cada serie
  - Aceptación de nulos para variables no críticas (peso_kg)
  - Flag de imputación para trazabilidad
"""

import pandas as pd
import os

INT_PATH  = "data/interim"
OUT_PATH  = "data/interim"

VARS_CRITICAS = ["valor_eur"]
VARS_ACEPTAR  = ["peso_kg"]  # nulos tolerados, no críticos para el análisis


def imputar_nulos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica estrategia de imputación para cada tipo de variable.
    """
    df = df.sort_values(["pais_iso3", "año"]).copy()

    # ── Diagnóstico inicial ──
    print("\n  Nulos ANTES del tratamiento:")
    cols_diagnostico = VARS_CRITICAS + VARS_ACEPTAR
    for col in cols_diagnostico:
        if col in df.columns:
            n = df[col].isna().sum()
            pct = n / len(df) * 100
            print(f"    {col:30s}: {n:4d}  ({pct:.1f}%)")

    # ── Marcar nulos originales ──
    df["flag_nulo"] = 0
    for col in VARS_CRITICAS:
        if col in df.columns:
            df.loc[df[col].isna(), "flag_nulo"] = 1

    # ── Forward-fill por país (máximo 1 año de propagación) ──
    for col in VARS_CRITICAS:
        if col not in df.columns:
            continue
        df[col] = (
            df.groupby("pais_iso3")[col]
              .transform(lambda s: s.fillna(method="ffill", limit=1))
        )

    # ── Backward-fill para valores al inicio de la serie ──
    for col in VARS_CRITICAS:
        if col not in df.columns:
            continue
        df[col] = (
            df.groupby("pais_iso3")[col]
              .transform(lambda s: s.fillna(method="bfill", limit=1))
        )

    # ── Diagnóstico final ──
    print("\n  Nulos DESPUÉS del tratamiento:")
    for col in cols_diagnostico:
        if col in df.columns:
            n = df[col].isna().sum()
            pct = n / len(df) * 100
            print(f"    {col:30s}: {n:4d}  ({pct:.1f}%)")

    tasa_completitud = (1 - df[VARS_CRITICAS].isna().any(axis=1).mean()) * 100
    print(f"\n  Tasa de completitud (vars. críticas): {tasa_completitud:.1f}%")

    return df


def main():
    print("\n── Tratamiento de valores nulos ─────────────────────────")
    ruta = os.path.join(INT_PATH, "dedup_interim.csv")
    if not os.path.exists(ruta):
        ruta = os.path.join(INT_PATH, "aligned_interim.csv")
    if not os.path.exists(ruta):
        print("  ⚠️  No encontrado fichero intermedio.")
        return

    df = pd.read_csv(ruta, sep=";", encoding="utf-8")
    df = imputar_nulos(df)

    salida = os.path.join(OUT_PATH, "clean_interim.csv")
    df.to_csv(salida, sep=";", index=False, encoding="utf-8")
    print(f"\n  ✅ Guardado: {len(df):,} filas → {salida}")


if __name__ == "__main__":
    main()
