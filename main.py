import requests
import pandas as pd
from datetime import date, datetime, timezone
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
    "bogota": (4.71, -74.07),
    "lisboa": (38.72, -9.14),
    "miami": (25.76, -80.19),
}

tabelas = []
falhas = []

hoje = date.today().isoformat()
pasta = Path("dados") / hoje
pasta.mkdir(parents=True, exist_ok=True)


for cidade, coordenadas in cidades.items():
    try:
        clima = buscar_clima(*coordenadas)
    except requests.RequestException as erro:
        print(f"Falha em {cidade}: {erro}")
        falhas.append(cidade)
        continue

    tabela = pd.DataFrame(clima["daily"])
    tabela["cidade"] = cidade
    tabela["data_coleta"] = hoje
    tabela["coletado_em"] = datetime.now(timezone.utc)
    tabela.to_parquet(pasta / f"{cidade}.parquet", index=False)
    tabelas.append(tabela)

if not tabelas:
    raise SystemExit("Nenhuma cidade foi coletada.")

resultado = pd.concat(tabelas, ignore_index=True)
print(resultado)

if falhas:
    raise SystemExit(f"Coleta incompleta. Falharam: {', '.join(falhas)}")

