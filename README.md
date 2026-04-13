# TFG – Análisis de la Importación y Exportación de Vehículos de España con Países Extracomunitarios (2010-2024)

**Autor:** Arturo Romero Muñoz  
**Grado:** Business Analytics  
**Universidad:** Universidad Francisco de Vitoria (UFV Madrid)  
**Curso:** 2025-2026  

---

## Descripción del proyecto

Este repositorio contiene el código y los datos del Trabajo de Fin de Grado que analiza la evolución del comercio exterior de vehículos (capítulo arancelario HS-87) entre España y los países extracomunitarios durante el período 2010-2024.

El proyecto se estructura en dos grandes fases:
- **Ingeniería del Dato**: Pipeline ETL completo desde la descarga de cuatro fuentes oficiales hasta la construcción del dataset maestro.
- **Análisis del Dato**: Análisis descriptivo, PCA, clustering y cuantificación del impacto de shocks globales (COVID-19, Brexit, escasez de chips, irrupción VE chinos).

---

## Estructura del repositorio

```
TFG-vehiculos-extracomunitarios/
├── README.md
├── requirements.txt            # Dependencias Python
├── run_pipeline.py             # Script maestro: ejecuta todo el pipeline
│
├── data/
│   ├── raw/                    # Ficheros originales descargados (sin modificar)
│   │   ├── datacomex/          # CSVs exportados desde el portal Datacomex
│   │   ├── comtrade/           # JSONs descargados de la API UN Comtrade
│   │   └── download_log.txt    # Log con fecha y hora de cada descarga
│   ├── interim/                # Ficheros intermedios tras limpieza por fuente
│   └── processed/              # Dataset maestro final
│       ├── master_annual.csv   # Dataset maestro (CSV, sep=';', UTF-8)
│       └── master_annual.xlsx  # Dataset maestro (Excel)
│
├── src/
│   ├── extractors/
│   │   ├── extract_datacomex.py    # Carga de CSVs de Datacomex
│   │   ├── extract_comtrade.py     # Descarga API REST UN Comtrade
│   │   └── extract_eurostat.py     # Descarga API Eurostat
│   ├── transformers/
│   │   ├── transform_align.py      # Resampleo mensual → anual + homogeneización
│   │   ├── transform_currency.py   # Conversión USD → EUR (tipos BCE)
│   │   ├── dedup.py                # Eliminación de duplicados entre fuentes
│   │   └── clean_nulls.py          # Tratamiento de valores nulos
│   └── features/
│       └── build_features.py       # Feature engineering (cuotas, tasas, IHH…)
│
├── notebooks/
│   ├── 01_eda_descriptivo.py       # Análisis exploratorio: tendencias y ranking
│   ├── 02_eda_series_temporales.py # Descomposición STL y test ADF
│   ├── 03_outlier_analysis.py      # Análisis de outliers IQR
│   └── 04_visualizaciones.py       # Generación de todas las figuras del TFG
│
└── figures/                    # Gráficos exportados (PNG, 150 dpi)
```

---

## Instalación y uso

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/TFG-vehiculos-extracomunitarios.git
cd TFG-vehiculos-extracomunitarios
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Colocar los datos de Datacomex

Descarga manualmente los ficheros CSV desde [Datacomex](https://datacomex.comercio.es/) con los siguientes filtros:
- **Flujo:** Importación y Exportación (ficheros separados)
- **Período:** 2010 – 2024
- **Capítulo arancelario:** 87
- **Países:** Extracomunitarios

Guarda los ficheros en `data/raw/datacomex/` con los nombres:
- `datacomex_hs87_imp_2010_2024.csv`
- `datacomex_hs87_exp_2010_2024.csv`

### 4. Ejecutar el pipeline completo

```bash
python run_pipeline.py
```

El pipeline ejecuta en orden: extracción → transformación → limpieza → feature engineering → EDA → visualizaciones.

El dataset maestro final se guarda en `data/processed/master_annual.csv`.

---

## Fuentes de datos

| Fuente | URL | Capítulo | Período |
|--------|-----|----------|---------|
| Datacomex | https://datacomex.comercio.es/ | HS-87 | 2010-2024 |
| Eurostat | https://ec.europa.eu/eurostat | HS-87 | 2010-2024 |
| UN Comtrade | https://comtradeplus.un.org/ | HS-87 | 2010-2024 |
| ICEX | https://www.icex.es/ | Automoción | 2010-2024 |

---

## Tecnologías utilizadas

- Python 3.11
- pandas, numpy, scipy, matplotlib, seaborn, statsmodels, scikit-learn
- Jupyter Notebook

---

## Licencia

Proyecto académico. Uso libre para fines educativos con cita al autor.
