# Casa de Sucos

API em Python e FastAPI para consultar frutas e montar receitas de sucos. Os valores de calorias (kcal) e açúcar (g) vêm da [Fruityvice](https://www.fruityvice.com/). Cada ocorrência de uma fruta na lista representa uma porção de **100 g**. O campo `tem_gosto_de` descreve o sabor e não entra na soma.

## Como executar

É preciso ter Python 3.10 ou superior e conexão com a internet para consultar a Fruityvice. Abra o terminal na raiz do repositório e execute os comandos correspondentes ao seu sistema.

### Windows (PowerShell)

```powershell
cd aula_14
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### Linux ou macOS

```bash
cd aula_14
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn main:app --reload
```

Com o servidor aberto, acesse o [Swagger local](http://127.0.0.1:8000/docs). Para encerrar, pressione **Ctrl+C**. O SQLite cria o arquivo `sucos.db` no primeiro início. As receitas permanecem disponíveis após reiniciar a aplicação. A listagem usa o banco local e funciona mesmo quando a Fruityvice está fora do ar.

## Endpoints

| Método | Rota | O que faz | Sucesso |
| --- | --- | --- | --- |
| GET | `/frutas/{nome}` | Consulta uma fruta pelo nome em inglês. Retorna `nome`, `calorias` e `acucar`. | 200 |
| POST | `/sucos` | Recebe `nome`, `frutas` e `tem_gosto_de`. Soma os nutrientes e salva o suco. | 201 |
| GET | `/sucos` | Lista as receitas com seus IDs e totais. Um banco novo retorna `[]`. | 200 |
| PUT | `/sucos/{id}` | Substitui as frutas, preserva nome e gosto e recalcula os totais. | 200 |

## Como repetir os testes no Swagger

Abra cada rota, clique em **Try it out**, preencha os dados e clique em **Execute**. Confira o código HTTP e o JSON na seção **Server response**.

1. **Consultar a fruta.** Em `GET /frutas/{nome}`, use `banana`. Repita com `strawberry` para conferir as duas parcelas da soma.
2. **Cadastrar o suco.** Em `POST /sucos`, envie o JSON abaixo. Anote o `id` retornado no cadastro.

   ```json
   {
     "nome": "Vitamina Tropical",
     "frutas": ["banana", "strawberry"],
     "tem_gosto_de": "Tamarindo"
   }
   ```

3. **Listar.** Execute `GET /sucos`. Localize a receita pelo `id` e compare seus totais com os do cadastro.
4. **Atualizar.** Em `PUT /sucos/{id}`, informe o ID anotado e envie `{"frutas": ["banana", "banana"]}`. A lista agora representa 200 g de banana. Execute a listagem novamente para conferir o resultado.
5. **Testar o erro 404.** Em `GET /frutas/{nome}`, consulte `frutainventada`. Para verificar que uma falha no meio de uma receita não altera o banco, tente um PUT com `{"frutas": ["banana", "frutainventada"]}` e confira a receita em `GET /sucos`.

## Resultados observados

| Operação no Swagger | HTTP | Resultado | Captura |
| --- | --- | --- | --- |
| Consultar `banana` | 200 | Banana, 96 kcal e 17,2 g de açúcar por 100 g | [Consulta](evidencias/01-consulta.png) |
| Cadastrar banana e morango | 201 | Receita de ID 1, com 96 + 29 = **125 kcal** e 17,2 + 5,4 = **22,6 g** de açúcar | [Cadastro](evidencias/02-cadastro.png) |
| Listar após o cadastro | 200 | A lista contém a receita cadastrada com os mesmos totais | [Listagem](evidencias/03-listagem.png) |
| Trocar por duas porções de banana | 200 | Mesmo ID, nome e gosto, com **192 kcal** e **34,4 g** de açúcar | [Atualização](evidencias/04-atualizacao.png) |
| Consultar `frutainventada` | 404 | Mensagem em português com o nome da fruta ausente | [Fruta ausente](evidencias/05-fruta-ausente.png) |

Os números acima foram observados durante os testes. Em cada novo cadastro ou atualização, o código consulta os valores disponíveis na Fruityvice. As requisições e as respostas dos testes estão no [registro de execução do Swagger](evidencias/respostas-swagger.json).

## Tratamento de erros

| HTTP | Quando ocorre |
| --- | --- |
| 404 | A fruta não foi encontrada, ou o ID informado na atualização não pertence a um suco cadastrado. |
| 422 | O corpo da requisição é inválido, por exemplo, uma receita com lista de frutas vazia. |
| 502 | A Fruityvice retornou um erro do serviço ou dados nutricionais inválidos. |
| 503 | A comunicação com a Fruityvice falhou ou excedeu o tempo de espera. |

Uma receita só é gravada depois da consulta de todas as frutas. Se uma delas falhar, o cadastro é cancelado ou, no caso do PUT, a receita anterior é preservada.

## Organização do código

- `main.py` define as quatro rotas e os modelos dos dados de entrada e saída.
- `fruityvice.py` faz as consultas HTTP, seleciona os campos e calcula os totais.
- `banco.py` cria o banco SQLite e executa o cadastro, a listagem e a atualização.
- `evidencias/` contém capturas do Swagger e os resultados dos testes.
- `.gitignore` exclui o ambiente virtual, os caches do Python e o banco local.

[Material de referência da aula 14](https://github.com/lisiELD/GC_IA_DADOS_2026/tree/main/aula_14)
