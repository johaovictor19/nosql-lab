import os

from pymongo import MongoClient


def obter_banco():
    uri = os.environ.get("MONGO_URI")
    nome_banco = os.environ.get("MONGO_DB")

    if not uri or not nome_banco:
        raise RuntimeError(
            "Defina as variáveis de ambiente MONGO_URI e MONGO_DB antes de executar."
        )

    cliente = MongoClient(uri)
    return cliente[nome_banco]