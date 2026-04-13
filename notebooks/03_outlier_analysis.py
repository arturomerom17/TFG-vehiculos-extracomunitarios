"""
notebooks/03_outlier_analysis.py
==================================
Análisis de outliers mediante el método IQR.
DECISIÓN documentada: se conservan todos los outliers (son eventos reales).
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

DATA_PATH = "data/processed/master_annual.csv"
FIG_PATH  = "figures"
os.makedirs(FIG_PATH, exist_ok=True)

RED = "#C0392B"; MED = "#2E75B6"; ORANGE = "#E67E22"; GREY = "#7F8C8D"


def analizar_outliers_iqr(df: pd.DataFrame, col: str = "tc_importaciones") -> pd.DataFrame:
    """
    Identifica outliers por método IQR para cada país.
    Retorna tabla de resumen con recuento y porcentaje.
    DECISIÓN: Los outliers se DOCUMENTAN pero NO se eliminan.
    """
    if col not in df.columns:
        print(f"  Columna '{col}' no disponible.")
        return pd.DataFrame()

    top_paises = (df.groupby("pais_iso3")["valor_imp_eur"].sum()
                   .nlargest(10).index.tolist())
    resultados = []
    for pais in top_paises:
        s = df.loc[df["pais_iso3"] == pais, col].dropna()
        if len(s) < 4:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr    = q3 - q1
        lower  = q1 - 1.5 * iqr
        upper  = q3 + 1.5 * iqr
        n_out  = ((s < lower) | (s > upper)).sum()
        nombre = df.loc[df["pais_iso3"]==pais, "nombre_pais"].iloc[0] if "nombre_pais" in df.columns else pais
        resultados.append({
            "País":           nombre,
            "N outliers":     int(n_out),
            "% outliers":     round(n_out / len(s) * 100, 1),
            "Lím. inferior":  round(lower, 1),
            "Lím. superior":  round(upper, 1),
            "Decisión":       "CONSERVAR",
        })

    tabla = pd.DataFrame(resultados)
    print("\n  ── Análisis IQR de Outliers ──────────────────────────")
    print(tabla.to_string(index=False))
    print("\n  DECISIÓN GLOBAL: Se conservan todos los valores extremos.")
    print("  Justificación: corresponden a eventos reales del mercado")
    print("  (COVID-19 2020, rebote 2021, VE chinos 2023-24, Brexit).")
    return tabla


def grafico_outliers(df: pd.DataFrame, col: str = "tc_importaciones") -> None:
    """Scatter temporal de outliers para el país con más outliers."""
    if col not in df.columns or df.empty:
        return
    # Tomar China como ejemplo principal
    pais = "CHN"
    s = df.loc[df["pais_iso3"] == pais, ["año", col]].dropna()
    if s.empty:
        return
    s = s.set_index("año")[col]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr    = q3 - q1
    lower, upper = q1 - 1.5*iqr, q3 + 1.5*iqr

    is_pos = s > upper
    is_neg = s < lower
    is_ok  = ~(is_pos | is_neg)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.scatter(s.index[is_ok],  s[is_ok],  color=GREY,  s=60, label="Normal", zorder=3)
    ax.scatter(s.index[is_pos], s[is_pos], color=RED,   s=90, marker="^", label="Outlier positivo", zorder=4)
    ax.scatter(s.index[is_neg], s[is_neg], color=MED,   s=90, marker="v", label="Outlier negativo", zorder=4)
    ax.axhline(upper, color=ORANGE, ls="--", lw=1.3, label=f"Límite sup. IQR ({upper:.1f}%)")
    ax.axhline(lower, color=MED,    ls="--", lw=1.3, label=f"Límite inf. IQR ({lower:.1f}%)")
    ax.axhline(0, color="black", lw=0.5, alpha=0.4)
    ax.set(title="Outliers en tasa de crecimiento de importaciones – China (2011-2024)\n"
                 "DECISIÓN: se CONSERVAN (son eventos reales del mercado)",
           xlabel="Año", ylabel="Tasa de crecimiento anual (%)")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_xticks(list(s.index))
    ax.set_xticklabels(list(s.index), rotation=45, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH, "fig_outliers_china.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ Guardada: fig_outliers_china.png")


def main():
    print("\n── Análisis de Outliers IQR ─────────────────────────────")
    if not os.path.exists(DATA_PATH):
        print(f"  ⚠️  No encontrado: {DATA_PATH}")
        return
    df = pd.read_csv(DATA_PATH, sep=";", encoding="utf-8")
    analizar_outliers_iqr(df)
    grafico_outliers(df)


if __name__ == "__main__":
    main()
