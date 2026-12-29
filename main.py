import requests
import pandas as pd
from datetime import date
from pathlib import Path

URL = "https://api.open-meteo.com/v1/forecast"


def buscar_clima(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,precipitation_sum",
        "timezone": "auto",
    }
    resposta = requests.get(URL, params=params, timeout=30)
    resposta.raise_for_status()
    return resposta.json()

cidades = {
    "Bogotá": (4.71, -74.07),
    "Lisboa": (38.72, -9.14),
    "Miami": (25.76, -80.19),
}

tabelas = []

for cidade, coordenadas in cidades.items():
    clima = buscar_clima(*coordenadas)
    tabela = pd.DataFrame(clima["daily"])
    tabela["cidade"] = cidade
    tabelas.append(tabela)

resultado = pd.concat(tabelas, ignore_index=True)
hoje = date.today().isoformat()
resultado["data_coleta"] = hoje

pasta = Path("dados")
pasta.mkdir(exist_ok=True)
resultado.to_parquet(pasta / f"clima_{hoje}.parquet", index=False)

print(resultado)

