"""
notebooks/04_visualizaciones.py
=================================
Genera todas las figuras del TFG a partir del dataset maestro.
Las figuras se guardan en figures/ como PNG de 150 dpi.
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

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.alpha": 0.3,
})

BLUE="#1F3864"; MED="#2E75B6"; RED="#C0392B"; GREEN="#27AE60"
ORANGE="#E67E22"; GREY="#7F8C8D"; DARK="#2C3E50"
COLORS10 = ["#E74C3C","#3498DB","#2ECC71","#F39C12","#9B59B6",
            "#1ABC9C","#E67E22","#34495E","#E91E63","#00BCD4"]


def cargar_datos() -> pd.DataFrame:
    if not os.path.exists(DATA_PATH):
        print(f"  ⚠️  Dataset maestro no encontrado: {DATA_PATH}")
        return pd.DataFrame()
    return pd.read_csv(DATA_PATH, sep=";", encoding="utf-8")


def fig_composicion_importaciones(df: pd.DataFrame) -> None:
    """Barras apiladas: composición de importaciones por país (Top 10)."""
    if "valor_imp_eur" not in df.columns:
        return
    top10_paises = (df.groupby("pais_iso3")["valor_imp_eur"].sum()
                      .nlargest(10).index.tolist())
    pivot = (df[df["pais_iso3"].isin(top10_paises)]
             .groupby(["año","nombre_pais"])["valor_imp_eur"]
             .sum().unstack(fill_value=0)) / 1e9

    años = pivot.index.tolist()
    fig, ax = plt.subplots(figsize=(12, 6))
    bottom = np.zeros(len(años))
    for i, col in enumerate(pivot.columns[:10]):
        ax.bar(años, pivot[col].values, bottom=bottom, color=COLORS10[i],
               label=col, width=0.7, alpha=0.9)
        bottom += pivot[col].values
    ax.set(xlabel="Año", ylabel="Miles de millones (€)",
           title="Composición de las importaciones extracomunitarias de vehículos por país\n(Top 10, 2010-2024)")
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01,1))
    ax.set_xticks(años)
    ax.set_xticklabels([str(y) for y in años], rotation=45, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH,"fig02_composicion_importaciones.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ fig02_composicion_importaciones.png")


def fig_cuota_china(df: pd.DataFrame) -> None:
    """Cuota de China sobre total de importaciones por año."""
    if "cuota_importacion" not in df.columns:
        return
    china = df[df["pais_iso3"]=="CHN"].set_index("año")["cuota_importacion"]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.fill_between(china.index, china, alpha=0.15, color=RED)
    ax.plot(china.index, china, "o-", color=RED, lw=2.2, ms=7)
    ax.set(xlabel="Año", ylabel="Cuota sobre importaciones extra-UE (%)",
           title="Cuota de China en las importaciones extracomunitarias de vehículos (2010-2024)")
    ax.set_xticks(china.index)
    ax.set_xticklabels([str(y) for y in china.index], rotation=45, fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH,"fig03_cuota_china.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ fig03_cuota_china.png")


def fig_distribuciones(df: pd.DataFrame) -> None:
    """Histogramas de tasas de crecimiento con KDE."""
    if "tc_importaciones" not in df.columns:
        return
    top10 = (df.groupby("pais_iso3")["valor_imp_eur"].sum()
               .nlargest(10).index.tolist())
    nombres = {row["pais_iso3"]: row.get("nombre_pais", row["pais_iso3"])
               for _, row in df[["pais_iso3","nombre_pais"]].drop_duplicates().iterrows()} if "nombre_pais" in df.columns else {}

    fig, axes = plt.subplots(2, 5, figsize=(16, 6))
    for i, (pais, ax) in enumerate(zip(top10, axes.flat)):
        data = df.loc[df["pais_iso3"]==pais, "tc_importaciones"].dropna()
        ax.hist(data, bins=8, color=MED, alpha=0.6, edgecolor="white", density=True)
        x = np.linspace(data.min()-5, data.max()+5, 200)
        try:
            kde = stats.gaussian_kde(data)
            ax.plot(x, kde(x), color=RED, lw=1.8)
        except Exception:
            pass
        ax.axvline(data.mean(), color="black", ls="--", lw=1.2, alpha=0.7)
        ax.set_title(nombres.get(pais, pais), fontsize=9, fontweight="bold")
        ax.set_xlabel("Crec. anual (%)", fontsize=7)
        k = float(data.kurt()) if len(data) > 3 else 0.0
        s = float(data.skew()) if len(data) > 3 else 0.0
        ax.text(0.05,0.95,f"Kurt={k:.1f}\nSkew={s:.1f}",
                transform=ax.transAxes, fontsize=7, va="top",
                bbox=dict(boxstyle="round,pad=0.2",facecolor="white",alpha=0.7))
    plt.suptitle("Distribución de tasas de crecimiento de importaciones por país\nvs. distribución normal (KDE en rojo)",
                 fontsize=11, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH,"fig04_distribuciones.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ fig04_distribuciones.png")


def fig_ihh(df: pd.DataFrame) -> None:
    """Doble eje: cuota China + IHH."""
    if "ihh_anual" not in df.columns or "cuota_importacion" not in df.columns:
        return
    china = df[df["pais_iso3"]=="CHN"][["año","cuota_importacion"]].set_index("año")
    ihh   = df.groupby("año")["ihh_anual"].first()

    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.fill_between(china.index, china["cuota_importacion"], alpha=0.12, color=RED)
    ax1.plot(china.index, china["cuota_importacion"], "o-", color=RED, lw=2.2, ms=7, label="Cuota China (%)")
    ax1.set_ylabel("Cuota China en importaciones (%)", color=RED, fontsize=11)
    ax1.tick_params(axis="y", labelcolor=RED)

    ax2 = ax1.twinx()
    ax2.plot(ihh.index, ihh.values, "s--", color=MED, lw=2, ms=6, label="IHH")
    ax2.set_ylabel("Índice Herfindahl-Hirschman (IHH)", color=MED, fontsize=11)
    ax2.tick_params(axis="y", labelcolor=MED)

    ax1.set(title="Cuota de China e IHH de importaciones – Concentración del riesgo\nde aprovisionamiento (2010-2024)",
            xlabel="Año")
    ax1.set_xticks(china.index)
    ax1.set_xticklabels([str(y) for y in china.index], rotation=45, fontsize=9)
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1+lines2, labels1+labels2, loc="upper left", fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH,"fig_ihh_china.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ fig_ihh_china.png")


def fig_regiones(df: pd.DataFrame) -> None:
    """Barras agrupadas por región geográfica."""
    if "region_geografica" not in df.columns or "valor_imp_eur" not in df.columns:
        return
    reg = (df.groupby(["año","region_geografica"])["valor_imp_eur"]
             .sum().unstack(fill_value=0)) / 1e9

    años = reg.index.tolist()
    regs = reg.columns.tolist()
    x    = np.arange(len(años))
    w    = 0.8 / len(regs)
    colors_r = [RED, MED, GREEN, ORANGE]

    fig, ax = plt.subplots(figsize=(12, 5))
    for i, (col, c) in enumerate(zip(regs, colors_r)):
        offset = (i - len(regs)/2 + 0.5) * w
        ax.bar(x + offset, reg[col].values, w, label=col, color=c, alpha=0.85, edgecolor="white")
    ax.set(xticks=x, xlabel="Año", ylabel="Miles de millones (€)",
           title="Importaciones extracomunitarias de vehículos por región geográfica (2010-2024)")
    ax.set_xticklabels([str(y) for y in años], rotation=45, fontsize=9)
    ax.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_PATH,"fig_regiones.png"), dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✅ fig_regiones.png")


def main():
    print("\n── Generación de figuras ────────────────────────────────")
    df = cargar_datos()
    if df.empty:
        return
    fig_composicion_importaciones(df)
    fig_cuota_china(df)
    fig_distribuciones(df)
    fig_ihh(df)
    fig_regiones(df)
    print(f"\n  ✅ Todas las figuras guardadas en '{FIG_PATH}/'")


if __name__ == "__main__":
    main()
