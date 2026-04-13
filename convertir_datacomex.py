import pandas as pd
import os

# ── Ruta del fichero descargado de Datacomex ────────────────────────
FICHERO = "data/raw/datacomex/DataComex_20251117_224829.xlsx"

# ── Años en el orden que aparecen en el fichero ──────────────────────
ANOS = [2024,2023,2022,2021,2020,2018,2019,2017,2016,2015,2014,2013,2012,2011,2010]

print("Leyendo fichero de Datacomex...")

# Leer el fichero saltando la fila de título (fila 0)
df_raw = pd.read_excel(FICHERO, header=1)

# Asignar nombres de columnas correctos
col_names = ["pais", "EXP_TOTAL", "IMP_TOTAL"]
for ano in ANOS:
    col_names.append(f"EXP_{ano}")
    col_names.append(f"IMP_{ano}")

df_raw.columns = col_names

# Quitar la fila de totales generales
df = df_raw[df_raw["pais"] != "Total seleccionado"].copy()

# Limpiar nombres de países (quitar el código numérico del principio)
df["pais"] = df["pais"].str.replace(r"^\d{3}\s", "", regex=True).str.strip()

print(f"Países encontrados: {df['pais'].tolist()}")

# Transformar a formato largo (una fila por país - año - flujo)
filas = []
for _, row in df.iterrows():
    for ano in ANOS:
        # Exportación
        val_exp = row.get(f"EXP_{ano}")
        if pd.notna(val_exp) and val_exp > 0:
            filas.append({
                "pais_nombre": row["pais"],
                "ano":         ano,
                "flujo":       "EXPORTACION",
                "valor_eur":   val_exp * 1_000_000  # viene en millones de euros
            })
        # Importación
        val_imp = row.get(f"IMP_{ano}")
        if pd.notna(val_imp) and val_imp > 0:
            filas.append({
                "pais_nombre": row["pais"],
                "ano":         ano,
                "flujo":       "IMPORTACION",
                "valor_eur":   val_imp * 1_000_000
            })

df_largo = pd.DataFrame(filas)

# Crear carpetas si no existen
os.makedirs("data/interim", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# Guardar fichero intermedio
salida_interim = "data/interim/datacomex_interim.csv"
df_largo.to_csv(salida_interim, sep=";", index=False, encoding="utf-8")

# Guardar también una versión resumida como dataset maestro simplificado
salida_master = "data/processed/master_annual.csv"
df_largo.to_csv(salida_master, sep=";", index=False, encoding="utf-8")

print("")
print("=" * 50)
print("CONVERSION COMPLETADA CORRECTAMENTE")
print("=" * 50)
print(f"  Filas totales:  {len(df_largo):,}")
print(f"  Paises:         {df_largo['pais_nombre'].nunique()}")
print(f"  Anos:           {sorted(df_largo['ano'].unique())}")
print(f"  Flujos:         {df_largo['flujo'].unique().tolist()}")
print("")
print(f"  Guardado en: {salida_interim}")
print(f"  Guardado en: {salida_master}")
print("")
print("Ya puedes usar los datos para el analisis!")
