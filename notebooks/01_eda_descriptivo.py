"""
notebooks/01_eda_descriptivo.py
=================================
Análisis exploratorio descriptivo del dataset maestro.
Genera estadísticas y los primeros gráficos de tendencia temporal.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

DATA_PATH  = "data/processed/master_annual.csv"
FIG_PATH   = "figures"
os.makedirs(FIG_PATH, exist_ok=True)

BLUE = "#1F3864"; MED  = "#2E75B6"; RED  = "#C0392B"
GREEN = "#27AE60"; ORANGE = "#E67E22"; GREY = "#7F8C8D"


def cargar_datos() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        print(f"  ⚠️  No encontrado: {DATA_PATH}")
        print("     Ejecuta primero run_pipeline.py")
        return pd.DataFrame()
    return pd.read_csv(DATA_PATH, sep=";", encoding="utf-8")


def estadisticas_descriptivas(df: pd.DataFrame) -> None:
    """Imprime tabla de estadísticas descriptivas de las variables clave."""
    vars_num = ["valor_imp_eur", "valor_exp_eur", "saldo_comercial",
                "cuota_importacion", "tc_importaciones", "ihh_anual"]
    vars_pres = [v for v in vars_num if v in df.columns]
    desc = df[vars_pres].describe().round(2)
    print("\n  ── Estadísticas descriptivas ─────────────────────────")
    print(desc.to_string())


def grafico_evolucion_total(df: pd.DataFrame) -> None:
    """Gráfico de líneas: evolución de importaciones y exportaciones totales."""
    if "valor_imp_eur" not in df.columns:
        return
    totales = df.groupby("año")[["valor_imp_eur","valor_exp_eur"]].sum() / 1e9

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.fill_between(totales.index, totales["valor_imp_eur"], alpha=0.12, color=RED)
    ax.fill_between(totales.index, totales["valor_exp_eur"], alpha=0.12, color=GREEN)
    ax.plot(totales.index, totales["valor_imp_eur"], "o-", color=RED,   lw=2.2, ms=6, label="Importaciones")
    ax.plot(totales.index, totales["valor_exp_eur"], "s-", color=GREEN, lw=2.2, ms=6, label="Exportaciones")

    saldo = (totales["valor_exp_eur"] - totales["valor_imp_eur"])
    ax.plot(totales.index, saldo, "^--", color=GREY, lw=1.5, ms=5, label="Saldo comercial", alpha=0.8)
    ax.axhline(0, color="black", lw=0.7, ls="--", alpha=0.4)

    for x0, x1, c, lbl in [(2019.5,2020.5,"#FF6B6B","COVID-19/Brexit"),
                            (2020.5,2022.5,"#FFB347","Escasez chips"),
                            (2022.5,2024.5,"#87CEEB","VE chinos")]:
        ax.axvspan(x0, x1, alpha=0.1, color=c, label=lbl)

    ax.set(xlabel="Año", ylabel="Miles de millones (€)",
           title="Evolución de las importaciones y exportaciones extra-UE\nde vehículos (HS-87) de España (2010-2024)")
    ax.legend(fontsize=9, loc="upper left", ncol=2)
    ax.set_xticks(totales.index)
    ax.set_xticklabels(totales.index, rotation=45, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH, "fig01_evolucion_total.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ Guardada: fig01_evolucion_total.png")


def grafico_ranking_paises(df: pd.DataFrame, año_ref: int = 2024) -> None:
    """Gráfico de barras horizontales: top 10 países por cuota de importación."""
    if "cuota_importacion" not in df.columns:
        return
    top10 = (df[df["año"] == año_ref]
             .nlargest(10, "cuota_importacion")
             [["nombre_pais","cuota_importacion"]]
             .sort_values("cuota_importacion"))

    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [RED if top10.iloc[-1]["nombre_pais"] == p else MED
              for p in top10["nombre_pais"]]
    ax.barh(top10["nombre_pais"], top10["cuota_importacion"],
            color=colors, alpha=0.85, edgecolor="white")
    for i, (_, row) in enumerate(top10.iterrows()):
        ax.text(row["cuota_importacion"] + 0.2, i,
                f"{row['cuota_importacion']:.1f}%", va="center", fontsize=9)
    ax.set(xlabel="Cuota sobre importaciones extra-UE (%)",
           title=f"Top 10 países proveedores extracomunitarios de vehículos – {año_ref}")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH, f"fig_ranking_{año_ref}.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print(f"  ✅ Guardada: fig_ranking_{año_ref}.png")


def main():
    print("\n── EDA Descriptivo ──────────────────────────────────────")
    df = cargar_datos()
    if df.empty:
        return
    estadisticas_descriptivas(df)
    grafico_evolucion_total(df)
    grafico_ranking_paises(df, 2024)
    grafico_ranking_paises(df, 2010)


if __name__ == "__main__":
    main()
