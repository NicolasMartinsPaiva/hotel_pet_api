import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from mysql.connector import Error as MySQLError

from database import executar_sql

app = FastAPI(title="API Hotel Pet")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro de BD: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro em acesso ao BD"}
    )


class TutorEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str = Field(min_length=8, max_length=20)


class PetEntrada(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    especie: str = Field(min_length=2, max_length=50)
    tutorId: int = Field(gt=0)


def representar_tutores(tutor):
    return {
        "id": tutor["id"],
        "nome": tutor["nome"],
        "telefone": tutor["telefone"]
    }


def representar_pets(pet):
    return {
        "id": pet["id"],
        "nome": pet["nome"],
        "especie": pet["especie"],
        "tutorId": pet["tutorId"]
    }


# LISTAR TUTORES
@app.get("/listartutores")
def listar_tutores():
    sql = "SELECT * FROM tutores"
    tutores = executar_sql(sql)

    return {
        "dados": [representar_tutores(t) for t in tutores]
    }


# LISTAR PETS
@app.get("/listarpets")
def listar_pets():
    sql = "SELECT * FROM pets"
    pets = executar_sql(sql)

    return {
        "dados": [representar_pets(p) for p in pets]
    }


# CONSULTAR TUTOR POR ID
@app.get("/consultartutor/{id}")
def consultar_tutor(id: int = Path(gt=0)):
    sql = "SELECT * FROM tutores WHERE id = %s"
    tutores = executar_sql(sql, (id,))

    if not tutores:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {"dados": representar_tutores(tutores[0])}


# CONSULTAR PET POR ID
@app.get("/consultarpet/{id}")
def consultar_pet(id: int = Path(gt=0)):
    sql = "SELECT * FROM pets WHERE id = %s"
    pets = executar_sql(sql, (id,))

    if not pets:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {"dados": representar_pets(pets[0])}


# CRIAR TUTOR
@app.post("/criartutor")
def criar_tutor(tutor: TutorEntrada):
    sql = "INSERT INTO tutores (nome, telefone) VALUES (%s, %s)"
    parametros = (tutor.nome, tutor.telefone)

    novo_id = executar_sql(
        sql, parametros, buscar_dados=False
    )

    return {
        "mensagem": "Tutor cadastrado com sucesso",
        "id": novo_id
    }


# CRIAR PET
@app.post("/criarpet")
def criar_pet(pet: PetEntrada):
    sql_tutor = "SELECT id FROM tutores WHERE id = %s"

    if not executar_sql(sql_tutor, (pet.tutorId,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """
        INSERT INTO pets (nome, especie, tutorId)
        VALUES (%s, %s, %s)
    """

    parametros = (pet.nome, pet.especie, pet.tutorId)

    novo_id = executar_sql(
        sql, parametros, buscar_dados=False
    )

    return {
        "mensagem": "Pet cadastrado com sucesso",
        "id": novo_id
    }


# ATUALIZAR TUTOR
@app.put("/atualizatutor/{id}")
def atualizar_tutor(tutor: TutorEntrada, id: int = Path(gt=0)):
    existe = executar_sql(
        "SELECT id FROM tutores WHERE id = %s", (id,)
    )

    if not existe:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    sql = """
        UPDATE tutores
        SET nome = %s, telefone = %s
        WHERE id = %s
    """

    executar_sql(
        sql,
        (tutor.nome, tutor.telefone, id),
        buscar_dados=False
    )

    return {"mensagem": "Tutor atualizado com sucesso"}


# ATUALIZAR PET
@app.put("/atualizapet/{id}")
def atualizar_pet(pet: PetEntrada, id: int = Path(gt=0)):
    if not executar_sql(
        "SELECT id FROM tutores WHERE id = %s", (pet.tutorId,)
    ):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    existe = executar_sql(
        "SELECT id FROM pets WHERE id = %s", (id,)
    )

    if not existe:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    sql = """
        UPDATE pets
        SET nome = %s, especie = %s, tutorId = %s
        WHERE id = %s
    """

    executar_sql(
        sql,
        (pet.nome, pet.especie, pet.tutorId, id),
        buscar_dados=False
    )

    return {"mensagem": "Pet atualizado com sucesso"}


# EXCLUIR TUTOR
@app.delete("/excluitutor/{id}")
def excluir_tutor(id: int = Path(gt=0)):
    sql = "DELETE FROM tutores WHERE id = %s"

    linhas = executar_sql(
        sql, (id,), buscar_dados=False
    )

    if linhas == 0:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")

    return {"mensagem": "Tutor excluído com sucesso"}


# EXCLUIR PET
@app.delete("/excluipet/{id}")
def excluir_pet(id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"

    linhas = executar_sql(
        sql, (id,), buscar_dados=False
    )

    if linhas == 0:
        raise HTTPException(status_code=404, detail="Pet não encontrado")

    return {"mensagem": "Pet excluído com sucesso"}
