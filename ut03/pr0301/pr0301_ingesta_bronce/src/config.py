import os
from dotenv import load_dotenv

# Carga las variables del fichero .env en el entorno del sistema
load_dotenv()

# Recupera las variables con os.getenv()
api_key = os.getenv("AEMET_API_KEY")
bucket_name = os.getenv("S3_BUCKET_NAME")

if not api_key or not bucket_name:
    raise ValueError("Faltan variables de entorno críticas en el archivo .env")
