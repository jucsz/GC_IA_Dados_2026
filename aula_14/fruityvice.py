"""Consulta dos valores nutricionais por 100 g na API pública Fruityvice."""

import json
from decimal import Decimal
from http.client import HTTPException as ErroDeProtocolo
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen

from fastapi import HTTPException
from pydantic import BaseModel, Field

URL_BASE = "https://www.fruityvice.com/api/fruit"


class Fruta(BaseModel):
    nome: str = Field(min_length=1)
    calorias: int = Field(ge=0, description="Quilocalorias por 100 g.")
    acucar: float = Field(ge=0, allow_inf_nan=False, description="Gramas por 100 g.")


def fruta_ausente(nome: str) -> HTTPException:
    return HTTPException(404, f"Fruta '{nome}' não encontrada. Confira o nome em inglês.")


def consultar_fruta(nome: str) -> Fruta:
    nome = nome.strip().lower()
    # A Fruityvice também aceita IDs e "all". Esta rota só consulta nomes.
    if not nome or not nome[0].isalpha() or nome == "all":
        raise fruta_ausente(nome)

    url = f"{URL_BASE}/{quote(nome, safe='')}"
    try:
        with urlopen(url, timeout=12) as resposta:
            dados = json.load(resposta)
        nutrientes = dados["nutritions"]
        return Fruta(nome=dados["name"], calorias=nutrientes["calories"], acucar=nutrientes["sugar"])
    except HTTPError as erro:
        if erro.code == 404:
            raise fruta_ausente(nome) from erro
        raise HTTPException(502, "A Fruityvice falhou ao responder. Tente novamente.") from erro
    except (URLError, OSError, ErroDeProtocolo) as erro:
        raise HTTPException(503, "Não foi possível acessar a Fruityvice. Tente novamente.") from erro
    except (KeyError, TypeError, ValueError) as erro:
        raise HTTPException(502, "A Fruityvice retornou dados nutricionais inválidos.") from erro


def calcular_receita(frutas: list[str]) -> tuple[list[str], int, float]:
    nomes = [nome.strip().lower() for nome in frutas]
    # Consulta cada nome uma vez. Uma fruta repetida conta como mais 100 g.
    fichas = {nome: consultar_fruta(nome) for nome in dict.fromkeys(nomes)}
    calorias = sum(fichas[nome].calorias for nome in nomes)
    acucar = sum(Decimal(str(fichas[nome].acucar)) for nome in nomes)
    return nomes, calorias, float(acucar)
