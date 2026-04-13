"""
src/transformers/transform_align.py
=====================================
Alinea todos los ficheros intermedios a una frecuencia anual común y
homogeneiza las nomenclaturas de países (ISO-3) y productos (HS2017).
"""

import pandas as pd
import numpy as np
import os

INT_PATH  = "data/interim"
OUT_PATH  = "data/interim"

# ── Tabla de concordancia: código Datacomex / Eurostat → ISO-3 ───────
# (muestra; en el proyecto completo contiene los 70 países)
PAIS_A_ISO3 = {
    "China":          "CHN", "CHINA":         "CHN",
    "Japón":          "JPN", "JAPON":         "JPN",
    "Turquía":        "TUR", "TURQUIA":       "TUR",
    "Corea del Sur":  "KOR", "COREA DEL SUR": "KOR",
    "Reino Unido":    "GBR", "REINO UNIDO":   "GBR",
    "Marruecos":      "MAR", "MARRUECOS":     "MAR",
    "India":          "IND", "INDIA":         "IND",
    "México":         "MEX", "MEXICO":        "MEX",
    "Estados Unidos": "USA", "EE.UU.":        "USA",
    "Tailandia":      "THA", "TAILANDIA":     "THA",
    "Brasil":         "BRA", "BRASIL":        "BRA",
    "Argelia":        "DZA", "ARGELIA":       "DZA",
    "Arabia Saudí":   "SAU", "ARABIA SAUDI":  "SAU",
    "Emiratos Árabes":"ARE", "EAU":           "ARE",
    "Israel":         "ISR", "ISRAEL":        "ISR",
}

# ── Tabla de concordancia: ISO-3 → Nombre estándar ───────────────────
ISO3_A_NOMBRE = {
    "CHN": "China",        "JPN": "Japón",       "TUR": "Turquía",
    "KOR": "Corea del Sur","GBR": "Reino Unido",  "MAR": "Marruecos",
    "IND": "India",        "MEX": "México",       "USA": "EE.UU.",
    "THA": "Tailandia",    "BRA": "Brasil",       "DZA": "Argelia",
    "SAU": "Arabia Saudí", "ARE": "EAU",          "ISR": "Israel",
}

# ── Regiones geográficas ──────────────────────────────────────────────
ISO3_A_REGION = {
    "CHN": "Asia Oriental", "JPN": "Asia Oriental", "KOR": "Asia Oriental",
    "THA": "Asia Oriental", "IND": "Asia Oriental",
    "TUR": "Europa no UE",  "GBR": "Europa no UE",
    "MEX": "América",       "BRA": "América",       "USA": "América",
    "MAR": "MENA/África",   "DZA": "MENA/África",
    "SAU": "MENA/África",   "ARE": "MENA/África",   "ISR": "MENA/África",
}


def resamplear_a_anual(df: pd.DataFrame) -> pd.DataFrame:
    """
    Agrega registros mensuales a frecuencia anual sumando los meses.
    Solo incluye años con >= 9 meses de datos disponibles.
    """
    if "mes" not in df.columns:
        return df  # ya es anual

    conteo = df.groupby(["año", "pais_iso3"])["valor_eur"].count()
    pares_validos = conteo[conteo >= 9].reset_index()[["año", "pais_iso3"]]

    df_anual = (
        df.merge(pares_validos, on=["año", "pais_iso3"], how="inner")
          .groupby(["año", "pais_iso3", "flujo", "subcap_hs"])
          .agg(
              valor_eur = ("valor_eur", "sum"),
              peso_kg   = ("peso_kg",   "sum"),
          )
          .reset_index()
    )
    n_excluidos = len(df) - len(df_anual)
    if n_excluidos > 0:
        print(f"  Resampleo: {n_excluidos} registros excluidos (año incompleto)")
    return df_anual


def homogeneizar_paises(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza nombres de países a código ISO-3."""
    if "pais_nombre" in df.columns and "pais_iso3" not in df.columns:
        df["pais_iso3"] = df["pais_nombre"].str.strip().map(PAIS_A_ISO3)
        sin_iso = df["pais_iso3"].isna().sum()
        if sin_iso:
            print(f"  ⚠️  {sin_iso} registros sin código ISO-3 (se conservan con NaN)")

    if "pais_iso3" in df.columns:
        df["nombre_pais"]      = df["pais_iso3"].map(ISO3_A_NOMBRE).fillna(df.get("pais_nombre",""))
        df["region_geografica"] = df["pais_iso3"].map(ISO3_A_REGION).fillna("Otras")
    return df


def main():
    print("\n── Alineación temporal y homogeneización ────────────────")
    ficheros = [
        ("datacomex_interim.csv", "datacomex"),
        ("comtrade_interim.csv",  "comtrade"),
        ("eurostat_interim.csv",  "eurostat"),
    ]
    frames = []
    for fichero, fuente in ficheros:
        ruta = os.path.join(INT_PATH, fichero)
        if not os.path.exists(ruta):
            print(f"  ⚠️  No encontrado: {ruta} (saltar)")
            continue
        df = pd.read_csv(ruta, sep=";", encoding="utf-8")
        df["fuente"] = fuente
        df = resamplear_a_anual(df)
        df = homogeneizar_paises(df)
        frames.append(df)
        print(f"  {fuente}: {len(df):,} filas cargadas")

    if not frames:
        print("  ❌ No hay ficheros intermedios. Ejecuta primero los extractores.")
        return

    df_merged = pd.concat(frames, ignore_index=True)
    # Añadir tipo_vehiculo según subcapítulo HS
    tipo_map = {"8703": "Turismo", "8704": "Comercial/Industrial",
                "8705": "Especial", "8706": "Chasis", "8707": "Carrocería"}
    df_merged["tipo_vehiculo"] = df_merged["subcap_hs"].astype(str).str[:4].map(tipo_map).fillna("Otros")

    salida = os.path.join(OUT_PATH, "aligned_interim.csv")
    df_merged.to_csv(salida, sep=";", index=False, encoding="utf-8")
    print(f"\n  ✅ Dataset alineado guardado: {len(df_merged):,} filas → {salida}")


if __name__ == "__main__":
    main()
