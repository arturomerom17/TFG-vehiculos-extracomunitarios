"""
notebooks/02_eda_series_temporales.py
======================================
Análisis de series temporales:
  - Descomposición STL (si los datos son mensuales)
  - Test de Dickey-Fuller Aumentado (ADF) para estacionariedad
  - Análisis de correlaciones Spearman entre países
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import os

DATA_PATH = "data/processed/master_annual.csv"
FIG_PATH  = "figures"
os.makedirs(FIG_PATH, exist_ok=True)

MED = "#2E75B6"; RED = "#C0392B"; ORANGE = "#E67E22"


def test_adf_manual(serie: pd.Series, lags: int = 1):
    """
    Test ADF simplificado sin statsmodels.
    Retorna estadístico, p-valor aproximado y decisión.
    """
    # Construcción manual del test ADF básico
    y     = serie.dropna().values
    dy    = np.diff(y)
    y_lag = y[:-1]
    # Construir matriz de regresores
    X = np.column_stack([y_lag, np.ones(len(y_lag))])
    # OLS
    try:
        beta = np.linalg.lstsq(X, dy, rcond=None)[0]
        resid = dy - X @ beta
        s2 = np.sum(resid**2) / (len(dy) - X.shape[1])
        var_beta = s2 * np.linalg.inv(X.T @ X)
        t_stat = beta[0] / np.sqrt(var_beta[0, 0])
        # Valores críticos aproximados (MacKinnon 1994)
        if t_stat < -3.43:   p_aprox = 0.01
        elif t_stat < -2.86: p_aprox = 0.05
        elif t_stat < -2.57: p_aprox = 0.10
        else:                p_aprox = 0.50
        return round(t_stat, 3), p_aprox
    except Exception:
        return np.nan, np.nan


def tabla_estacionariedad(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica test ADF a las series de tasas de crecimiento por país."""
    resultados = []
    top_paises = (df.groupby("pais_iso3")["valor_imp_eur"].sum()
                   .nlargest(10).index.tolist())

    for pais in top_paises:
        serie = df[df["pais_iso3"] == pais]["tc_importaciones"].dropna()
        if len(serie) < 6:
            continue
        stat, pval = test_adf_manual(serie)
        resultados.append({
            "País":              df[df["pais_iso3"]==pais]["nombre_pais"].iloc[0] if "nombre_pais" in df.columns else pais,
            "Estadístico ADF":   stat,
            "p-valor (aprox.)":  pval,
            "Estacionaria":      "SÍ" if pval is not None and pval < 0.10 else "NO",
        })

    tabla = pd.DataFrame(resultados)
    print("\n  ── Test ADF – Tasas de crecimiento de importaciones ──")
    print(tabla.to_string(index=False))
    return tabla


def matriz_correlaciones(df: pd.DataFrame) -> None:
    """Heatmap de correlaciones Spearman entre tasas de crecimiento."""
    if "tc_importaciones" not in df.columns:
        return
    pivot = (df.pivot_table(index="año", columns="pais_iso3",
                             values="tc_importaciones", aggfunc="mean"))
    top10 = (df.groupby("pais_iso3")["valor_imp_eur"].sum()
               .nlargest(10).index.tolist())
    pivot = pivot[[c for c in top10 if c in pivot.columns]].dropna(how="all")

    # Renombrar a nombres legibles
    if "nombre_pais" in df.columns:
        iso_nombre = df[["pais_iso3","nombre_pais"]].drop_duplicates().set_index("pais_iso3")["nombre_pais"]
        pivot.columns = [iso_nombre.get(c, c)[:8] for c in pivot.columns]

    corr = pivot.corr(method="spearman")
    fig, ax = plt.subplots(figsize=(9, 7))
    cmap = sns.diverging_palette(220, 10, as_cmap=True)
    sns.heatmap(corr, annot=True, fmt=".2f", cmap=cmap, center=0,
                vmin=-1, vmax=1, ax=ax, linewidths=0.5, linecolor="white",
                annot_kws={"size": 8},
                cbar_kws={"shrink": 0.8, "label": "Correlación de Spearman"})
    ax.set_title("Matriz de correlaciones de Spearman\n"
                 "Tasas de crecimiento de importaciones por país (2011-2024)",
                 fontsize=11, fontweight="bold")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH, "fig_correlaciones_spearman.png"),
                dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ Guardada: fig_correlaciones_spearman.png")


def main():
    print("\n── EDA Series Temporales ────────────────────────────────")
    if not os.path.exists(DATA_PATH):
        print(f"  ⚠️  No encontrado: {DATA_PATH}")
        return
    df = pd.read_csv(DATA_PATH, sep=";", encoding="utf-8")
    tabla_estacionariedad(df)
    matriz_correlaciones(df)


if __name__ == "__main__":
    main()
