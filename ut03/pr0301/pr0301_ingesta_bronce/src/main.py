
import logging
import requests
import pandas as pd

from pathlib import Path

from src import aemet_client
from src import s3_manager


# Configuración básica de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

s3_manager.crear_bucket()
logging.info("Bucket S3 creado correctamente.")

url_csv = "https://vgonzalez165.github.io/apuntes_bda/practicas/ut03/data/playas.csv"

ruta_destino = Path("./data/playas.csv")

# Crea la carpeta ./data si no existe
ruta_destino.parent.mkdir(parents=True, exist_ok=True)

response = requests.get(url_csv, timeout=15)
response.raise_for_status()

# Guardamos el contenido binario directamente en disco
with open(ruta_destino, "wb") as f:
    f.write(response.content)

logging.info("Catálogo MITECO descargado correctamente.")


# -------------------------
# LECTURA DEL CSV

df_miteco = pd.read_csv(
    "./data/playas.csv",
    sep=",",
    encoding="utf-8",
    dtype={"Código_IN": str}
)

# Aseguramos que el código INE tenga siempre 5 dígitos
df_miteco["Código_IN"] = df_miteco["Código_IN"].str.zfill(5)

logging.info("Catálogo MITECO leído correctamente.")

# -------------------------
# LECTURA DEL CSV AEMET

df_aemet = pd.read_csv(
    "./data/playas_codigos.csv",
    sep=";",
    encoding="ISO-8859-1",
    dtype={"ID_PLAYA": str, "ID_MUNICIPIO": str}
)

logging.info("Catálogo AEMET leído correctamente.")


# -------------------------
# SUBIDA DEL CSV A S3

# Subida del catálogo MITECO
s3_manager.subir_archivo_s3(
    "./data/playas.csv",
    "bronce/catalogos/miteco_playas/v1/playas.csv",
    "MITECO_OpenData"
)

logging.info("Catálogo MITECO subido a S3 correctamente.")


# Subida del catálogo AEMET
s3_manager.subir_archivo_s3(
    "./data/playas_codigos.csv",
    "bronce/catalogos/aemet_codigos/v1/playas_codigos.csv",
    "AEMET_Catalogo"
)

logging.info("Catálogo AEMET subido a S3 correctamente.")


# -------------------------
# CONSULTA AEMET

datos_prediccion = aemet_client.obtener_prediccion_playa()

logging.info("Predicción AEMET obtenida correctamente.")


# -------------------------
# SUBIDA DEL JSON A S3

if datos_prediccion is not None:

    s3_manager.subir_json_s3(
        datos_prediccion,
        aemet_client.id_playa
    )

    logging.info("Predicción AEMET subida a S3 correctamente.")


logging.info("Proceso de ingesta finalizado.")
