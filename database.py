import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def executar_sql(sql, parametros=(), buscar_dados=True):

    conexao = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    cursor = conexao.cursor(dictionary=True)

    try:
        cursor.execute(sql, parametros)

        if buscar_dados:
            return cursor.fetchall()

        conexao.commit()

        if sql.strip().upper().startswith("INSERT"):
            return cursor.lastrowid

        return cursor.rowcount

    finally:
        cursor.close()
        conexao.close()
