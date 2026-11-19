import requests
import json
import time

from src.config import api_key

id_playa = "0301101"


def obtener_prediccion_playa():

    url_endpoint = f"https://opendata.aemet.es/opendata/api/prediccion/especifica/playa/{id_playa}"
    headers = {"api_key": api_key, "Accept": "application/json"}

    # PASO 1: Petición inicial para obtener la URL de los datos
    resp_control = requests.get(url_endpoint, headers=headers, timeout=10)
    resp_control.raise_for_status()
    info_control = resp_control.json()

    # Verificamos el estado interno que devuelve AEMET
    if info_control.get("estado") == 200:

        url_datos_finales = info_control["datos"]

        # PASO 2: Descarga de los datos reales desde la URL temporal
        resp_datos = requests.get(url_datos_finales, timeout=10)
        resp_datos.raise_for_status()

        # Forzamos la codificación correcta
        resp_datos.encoding = "ISO-8859-15"
        datos_prediccion = resp_datos.json()

        # Guardamos los datos en un fichero local
        with open(f"./data/pred_{id_playa}.json", "w", encoding="utf-8") as f:
            json.dump(datos_prediccion, f, ensure_ascii=False, indent=2)

        return datos_prediccion

    # Pausa para no saturar la cuota de la API
    time.sleep(1.5)