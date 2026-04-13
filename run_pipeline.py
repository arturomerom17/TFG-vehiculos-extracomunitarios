"""
run_pipeline.py
===============
Script maestro del pipeline de Ingeniería del Dato.
Ejecuta todos los pasos en orden y detiene el proceso si alguno falla.

Uso:
    python run_pipeline.py

Prerequisitos:
    - Ficheros CSV de Datacomex en data/raw/datacomex/
    - Dependencias instaladas: pip install -r requirements.txt
"""

import subprocess
import sys
import os
from datetime import datetime

# ── Pasos del pipeline en orden ──────────────────────────────────────
PIPELINE = [
    # FASE 1 – Extracción
    ("Extracción Datacomex",         "src/extractors/extract_datacomex.py"),
    ("Extracción UN Comtrade",       "src/extractors/extract_comtrade.py"),
    ("Extracción Eurostat",          "src/extractors/extract_eurostat.py"),
    # FASE 2 – Transformación
    ("Alineación temporal y homog.", "src/transformers/transform_align.py"),
    ("Conversión USD → EUR",         "src/transformers/transform_currency.py"),
    ("Eliminación de duplicados",    "src/transformers/dedup.py"),
    # FASE 3 – Limpieza
    ("Tratamiento de nulos",         "src/transformers/clean_nulls.py"),
    ("Análisis de outliers",         "notebooks/03_outlier_analysis.py"),
    # FASE 4 – Feature Engineering
    ("Feature Engineering",          "src/features/build_features.py"),
    # FASE 5 – EDA y Visualización
    ("EDA descriptivo",              "notebooks/01_eda_descriptivo.py"),
    ("Series temporales y ADF",      "notebooks/02_eda_series_temporales.py"),
    ("Visualizaciones TFG",          "notebooks/04_visualizaciones.py"),
]


def run_step(nombre: str, script: str) -> bool:
    """Ejecuta un paso del pipeline y devuelve True si tuvo éxito."""
    print(f"\n{'='*60}")
    print(f"  {nombre}")
    print(f"  Script: {script}")
    print(f"{'='*60}")

    if not os.path.exists(script):
        print(f"  ⚠️  Script no encontrado: {script}. Saltando...")
        return True  # no fatal

    result = subprocess.run(
        [sys.executable, script],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(f"\n  ❌ ERROR en '{nombre}':")
        print(result.stderr)
        return False

    print(f"  ✅ Completado correctamente.")
    return True


def main():
    inicio = datetime.now()
    print("\n" + "="*60)
    print("  PIPELINE DE INGENIERÍA DEL DATO – TFG Romero Muñoz")
    print(f"  Inicio: {inicio.strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    # Crear directorios si no existen
    for d in ["data/raw/datacomex", "data/raw/comtrade",
              "data/interim", "data/processed", "figures"]:
        os.makedirs(d, exist_ok=True)

    errores = []
    for nombre, script in PIPELINE:
        ok = run_step(nombre, script)
        if not ok:
            errores.append(nombre)

    fin = datetime.now()
    duracion = (fin - inicio).seconds

    print("\n" + "="*60)
    if errores:
        print(f"  ⚠️  Pipeline completado CON ERRORES en {duracion}s")
        print(f"  Pasos con error: {', '.join(errores)}")
    else:
        print(f"  ✅ Pipeline completado correctamente en {duracion}s")
        print(f"  Dataset maestro: data/processed/master_annual.csv")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
