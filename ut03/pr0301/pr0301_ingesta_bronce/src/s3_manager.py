
import boto3
import json

from datetime import datetime, timezone
from src.config import bucket_name


s3_client = boto3.client("s3")

def crear_bucket():
    s3_client.create_bucket(
        Bucket=bucket_name
    )

def subir_archivo_s3(ruta_archivo, nombre_archivo, source):
    """Sube un fichero local a Amazon S3."""

    # Generamos marca de tiempo actual en UTC
    ahora = datetime.now(timezone.utc)
    timestamp_iso = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")

    s3_client.upload_file(
        Filename=ruta_archivo,
        Bucket=bucket_name,
        Key=nombre_archivo,
        ExtraArgs={
            "Metadata": {
                "source": source,
                "ingestion_timestamp": timestamp_iso
            }
        },
    )


def subir_json_s3(datos_prediccion, id_playa):
    """Sube un JSON directamente desde memoria RAM a S3."""

    # Generamos marca de tiempo actual en UTC
    ahora = datetime.now(timezone.utc)
    timestamp_iso = ahora.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Variables de particionado
    ruta_particion = f"year={ahora.year}/month={ahora.month:02d}/day={ahora.day:02d}"

    # Convertimos el JSON a bytes UTF-8
    json_en_bytes = json.dumps(
        datos_prediccion,
        ensure_ascii=False,
        indent=2
    ).encode("utf-8")

    s3_key_json = f"bronce/meteorologia/aemet_prediccion_playas/{ruta_particion}/pred_playa_{id_playa}_{ahora.strftime('%H%M%S')}.json"

    s3_client.put_object(
        Bucket=bucket_name,
        Key=s3_key_json,
        Body=json_en_bytes,
        ContentType="application/json",
        Metadata={
            "source": "AEMET_API",
            "ingestion_timestamp": timestamp_iso
        },
    )
