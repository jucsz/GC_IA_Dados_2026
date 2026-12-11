"""API da Casa de Sucos. Execute com python -m uvicorn main:app --reload."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

import banco
from fruityvice import Fruta, calcular_receita, consultar_fruta


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    banco.iniciar()
    yield


app = FastAPI(
    title="Casa de Sucos",
    version="1.0",
    description="Monte receitas com dados da Fruityvice. Cada fruta da lista equivale a 100 g.",
    lifespan=ciclo_de_vida,
)

Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
ListaDeFrutas = Annotated[list[Texto], Field(min_length=1)]
IdSuco = Annotated[int, Path(ge=1)]


class AlteracaoDeFrutas(BaseModel):
    model_config = ConfigDict(extra="forbid")
    frutas: ListaDeFrutas = Field(
        description="Nomes em inglês. Repetir um nome acrescenta outra porção de 100 g.",
        examples=[["banana", "banana"]],
    )


class NovoSuco(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nome: Texto = Field(examples=["Vitamina Tropical"])
    frutas: ListaDeFrutas = Field(examples=[["banana", "strawberry"]])
    tem_gosto_de: Texto = Field(examples=["Tamarindo"])


class Suco(NovoSuco):
    id: int
    total_calorias: int = Field(description="Total da receita em kcal.")
    total_acucar: float = Field(description="Total da receita em gramas.")


ERROS_CONSULTA = {
    404: {"description": "Fruta não encontrada."},
    502: {"description": "A Fruityvice retornou uma resposta inválida ou de erro."},
    503: {"description": "Falha de conexão com a Fruityvice."},
}


@app.get("/frutas/{nome}", tags=["Frutas"], responses=ERROS_CONSULTA)
def buscar_fruta(nome: Annotated[str, Path(description="Nome em inglês.", examples=["banana"])]) -> Fruta:
    """Consulta nome, calorias e açúcar em uma porção de 100 g."""
    return consultar_fruta(nome)


@app.post("/sucos", status_code=201, tags=["Sucos"], responses=ERROS_CONSULTA)
def cadastrar_suco(suco: NovoSuco) -> Suco:
    """Calcula os totais e salva a receita depois de validar todas as frutas."""
    frutas, calorias, acucar = calcular_receita(suco.frutas)
    return banco.cadastrar(suco.nome, suco.tem_gosto_de, frutas, calorias, acucar)


@app.get("/sucos", tags=["Sucos"])
def listar_sucos() -> list[Suco]:
    """Lista as receitas salvas em ordem de cadastro."""
    return banco.listar()


@app.put("/sucos/{id}", tags=["Sucos"], responses={
    **ERROS_CONSULTA, 404: {"description": "Suco ou fruta não encontrados."},
})
def atualizar_frutas(id: IdSuco, alteracao: AlteracaoDeFrutas) -> Suco:
    """Substitui a lista de frutas e recalcula os totais, preservando nome e gosto."""
    if not banco.existe(id):
        raise HTTPException(404, f"Suco de ID {id} não encontrado.")
    frutas, calorias, acucar = calcular_receita(alteracao.frutas)
    return banco.atualizar(id, frutas, calorias, acucar)
