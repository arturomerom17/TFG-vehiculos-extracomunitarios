"""
src/transformers/dedup.py
==========================
Elimina registros duplicados entre fuentes según criterio de prioridad:
  Datacomex (prioridad 1) > Eurostat (prioridad 2) > UN Comtrade (prioridad 3)

La clave de duplicado es la combinación: año × pais_iso3 × flujo × subcap_hs.
"""

import pandas as pd
import os

INT_PATH = "data/interim"

PRIORIDAD_FUENTE = {
    "datacomex": 1,
    "eurostat":  2,
    "comtrade":  3,
}

CLAVE_DUPLICADO = ["año", "pais_iso3", "flujo", "subcap_hs"]


def eliminar_duplicados(df: pd.DataFrame) -> pd.DataFrame:
    """
    Para cada combinación clave, conserva el registro de la fuente
    con mayor prioridad (menor número = mayor prioridad).
    """
    df = df.copy()
    df["prioridad"] = df["fuente"].map(PRIORIDAD_FUENTE).fillna(9)

    n_antes = len(df)
    df_dedup = (
        df.sort_values("prioridad")
          .drop_duplicates(subset=CLAVE_DUPLICADO, keep="first")
          .drop(columns=["prioridad"])
    )
    n_duplicados = n_antes - len(df_dedup)

    if n_duplicados > 0:
        print(f"  Duplicados eliminados: {n_duplicados}")
        # Mostrar detalle de los duplicados por fuente eliminada
        fuentes_elim = (
            df[df.duplicated(subset=CLAVE_DUPLICADO, keep=False)]
              ["fuente"].value_counts()
        )
        print(f"  Registros redundantes por fuente:\n{fuentes_elim.to_string()}")
    else:
        print("  No se encontraron duplicados entre fuentes.")

    return df_dedup


def main():
    print("\n── Eliminación de duplicados ─────────────────────────────")
    ruta = os.path.join(INT_PATH, "currency_interim.csv")
    if not os.path.exists(ruta):
        ruta = os.path.join(INT_PATH, "aligned_interim.csv")
    if not os.path.exists(ruta):
        print(f"  ⚠️  No encontrado fichero intermedio.")
        return

    df = pd.read_csv(ruta, sep=";", encoding="utf-8")
    print(f"  Filas antes de dedup: {len(df):,}")
    df = eliminar_duplicados(df)
    print(f"  Filas después de dedup: {len(df):,}")

    salida = os.path.join(INT_PATH, "dedup_interim.csv")
    df.to_csv(salida, sep=";", index=False, encoding="utf-8")
    print(f"  ✅ Guardado: {salida}")


if __name__ == "__main__":
    main()
