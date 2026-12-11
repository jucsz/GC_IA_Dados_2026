"""Armazenamento local das receitas em SQLite."""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

ARQUIVO = Path(__file__).with_name("sucos.db")


@contextmanager
def conexao():
    banco = sqlite3.connect(ARQUIVO)
    banco.row_factory = sqlite3.Row
    try:
        with banco:
            yield banco
    finally:
        banco.close()


def iniciar():
    with conexao() as banco:
        banco.execute("""
            CREATE TABLE IF NOT EXISTS sucos (
                id INTEGER PRIMARY KEY,
                nome TEXT NOT NULL,
                frutas TEXT NOT NULL,
                tem_gosto_de TEXT NOT NULL,
                total_calorias INTEGER NOT NULL,
                total_acucar REAL NOT NULL
            )
        """)


def receita(linha):
    dados = dict(linha)
    dados["frutas"] = json.loads(dados["frutas"])
    return dados


def listar():
    with conexao() as banco:
        return [receita(linha) for linha in banco.execute("SELECT * FROM sucos ORDER BY id")]


def existe(id_suco: int) -> bool:
    with conexao() as banco:
        linha = banco.execute("SELECT 1 FROM sucos WHERE id = ?", (id_suco,)).fetchone()
        return linha is not None


def cadastrar(nome: str, gosto: str, frutas: list[str], calorias: int, acucar: float):
    with conexao() as banco:
        cursor = banco.execute("""
            INSERT INTO sucos (nome, tem_gosto_de, frutas, total_calorias, total_acucar)
            VALUES (?, ?, ?, ?, ?)
        """, (nome, gosto, json.dumps(frutas, ensure_ascii=False), calorias, acucar))
        linha = banco.execute("SELECT * FROM sucos WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return receita(linha)


def atualizar(id_suco: int, frutas: list[str], calorias: int, acucar: float):
    with conexao() as banco:
        banco.execute("""
            UPDATE sucos SET frutas = ?, total_calorias = ?, total_acucar = ?
            WHERE id = ?
        """, (json.dumps(frutas, ensure_ascii=False), calorias, acucar, id_suco))
        linha = banco.execute("SELECT * FROM sucos WHERE id = ?", (id_suco,)).fetchone()
        return receita(linha)
