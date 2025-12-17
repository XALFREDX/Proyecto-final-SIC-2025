#  PanaRemedy v.2.0 - Análisis de Medicamentos Avanzado con IA's

PanaRemedy es una colección de utilidades y scripts en Python para limpiar, analizar y visualizar datos de medicamentos y farmacias. El proyecto incluye un pipeline de limpieza (ETL), scripts de análisis y modelos sencillos (regresión y clustering), y una interfaz gráfica (Tkinter) para explorar visualizaciones: histogramas, violines/cajas, mapas de calor, clustering y pronósticos.

### Planteamiento
- Muchas organizaciones tienen datos heterogéneos de precios y existencias (encodings distintos, delimitadores mixtos, columnas renombradas). Este proyecto plantea un flujo reproducible para transformar esos datos a un esquema canónico listo para análisis y ML.

### Objetivos
- Normalizar y limpiar datasets de medicamentos para análisis comparables.
- Proveer visualizaciones exploratorias y herramientas de diagnóstico de datos.
- Entregar scripts reproducibles de ML (regresión ligera y clustering) sobre el esquema canónico.

### Resultado del proyecto (resumen)
- Cleaner robusto que detecta encoding/delimitador y exporta CSV limpios y reportes JSON (`Proyecto/ml/cleaner.py`).
- Tabla canónica en formato "long" para ML (`long_monthly_all.csv` y `long_monthly_all_dedup.csv`).
- Visualizaciones reproducibles (histogramas, violin, heatmaps) en `Proyecto/viz` y `run_tests/output`.
- Interfaz (`Proyecto/interfaz.py`) que facilita generar y explorar todas las gráficas y ejecutar smoke-tests de ML.

### Tecnologías utilizadas
- Python 3.10+
- pandas, numpy, matplotlib, scikit-learn, pillow
- Tkinter para la GUI

### Estructura clave del repo

### Nuevo: Geolocalización con OpenStreetMap
Se ha añadido un módulo de geolocalización basado en OpenStreetMap usando `geopy` (Nominatim) y `folium` para generar mapas HTML. Está en `Proyecto/geolocation/` y provee funciones para geocodificar direcciones y generar mapas con marcadores.

Avisos:
- Nominatim impone límites de uso y requiere respetar su política; para cargas altas considera usar un servicio con cuota o cachear resultados.
- Asegúrate de instalar las nuevas dependencias (`geopy`, `folium`) y que el equipo tenga acceso a la red para las consultas OSM.

---
A continuación se incluyen instrucciones prácticas para ejecutar la interfaz y reproducir las visualizaciones (si ya conoces el proyecto puedes saltar a la sección "Ejecutar la interfaz").

## Ejecutar la interfaz (GUI) y asegurarse de que se muestren todas las visualizaciones

Estas instrucciones asumen que estás en Windows/PowerShell y que ya instalaste las dependencias con `requirements.txt`.

- 1) Preparar entorno (si aún no lo hiciste)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

- 2) Generar/validar datos limpios

El GUI espera los datasets limpios en `Proyecto/data/cleaned/` (ej. `cleaned_data-v1.csv` y `long_monthly_all_dedup.csv`). Si esos archivos no están en el repositorio (o están en `.gitignore`), genera los datos con el cleaner:

```powershell
# ejecuta el cleaner para procesar los CSV de entrada
python Proyecto/ml/cleaner.py --input Proyecto/data/medicamentos.csv --output Proyecto/data/cleaned/


Si tu **equipo** no tiene los CSV de entrada, comparte `Proyecto/data/cleaned/*.csv` o indícales que ejecuten el cleaner localmente.


- 3) Ejecutar la interfaz (GUI)

```powershell
python Proyecto/interfaz.py
```