from datetime import datetime

from pymongo.errors import DuplicateKeyError

from mongo_cursos.conexao import obter_banco

_db = None


def _banco():
    global _db
    if _db is None:
        _db = obter_banco()
    return _db


def buscar_cursos(categoria=None, preco_max=None, tag=None):
    filtro = {}
    if categoria is not None:
        filtro["categoria"] = categoria
    if preco_max is not None:
        filtro["preco"] = {"$lte": preco_max}
    if tag is not None:
        filtro["tags"] = tag

    return list(_banco()["cursos"].find(filtro, {"modulos": 0}))


def adicionar_modulo(curso_id, modulo):
    resultado = _banco()["cursos"].update_one(
        {"_id": curso_id}, {"$push": {"modulos": modulo}}
    )
    return resultado.matched_count


def atualizar_progresso(matricula_id, progresso):
    if progresso < 0 or progresso > 100:
        raise ValueError("O progresso deve estar entre 0 e 100.")

    campos = {"progresso": progresso}
    if progresso == 100:
        campos["concluida"] = True

    resultado = _banco()["matriculas"].update_one(
        {"_id": matricula_id}, {"$set": campos}
    )
    return resultado.matched_count


def remover_aluno(aluno_id):
    db = _banco()
    db["matriculas"].delete_many({"aluno_id": aluno_id})
    resultado = db["alunos"].delete_one({"_id": aluno_id})
    return resultado.deleted_count


def matricular_aluno(aluno_id, curso_id):
    db = _banco()

    if db["alunos"].count_documents({"_id": aluno_id}) == 0:
        raise ValueError("Aluno inexistente.")

    vaga = db["cursos"].update_one(
        {"_id": curso_id, "vagas": {"$gt": 0}}, {"$inc": {"vagas": -1}}
    )
    if vaga.matched_count == 0:
        raise ValueError("Curso sem vagas ou inexistente.")

    try:
        resultado = db["matriculas"].insert_one({
            "aluno_id": aluno_id,
            "curso_id": curso_id,
            "data": datetime.now(),
            "progresso": 0,
            "concluida": False,
        })
    except DuplicateKeyError:
        db["cursos"].update_one({"_id": curso_id}, {"$inc": {"vagas": 1}})
        raise ValueError("O aluno já está matriculado neste curso.")

    return resultado.inserted_id


def avaliar(matricula_id, nota):
    if nota < 1 or nota > 5:
        raise ValueError("A nota deve estar entre 1 e 5.")

    resultado = _banco()["matriculas"].update_one(
        {"_id": matricula_id, "concluida": True}, {"$set": {"nota": nota}}
    )
    if resultado.matched_count == 0:
        raise ValueError("Só é possível avaliar uma matrícula concluída.")


def listar_alunos():
    return list(_banco()["alunos"].find({}, {"nome": 1, "email": 1}))


def listar_matriculas():
    pipeline = [
        {"$lookup": {"from": "alunos", "localField": "aluno_id",
                     "foreignField": "_id", "as": "aluno"}},
        {"$lookup": {"from": "cursos", "localField": "curso_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$aluno"},
        {"$unwind": "$curso"},
        {"$project": {"progresso": 1, "concluida": 1, "nota": 1,
                      "aluno": "$aluno.nome", "curso": "$curso.titulo"}},
    ]
    return list(_banco()["matriculas"].aggregate(pipeline))


def relatorio_matriculas_por_categoria():
    pipeline = [
        {"$lookup": {"from": "cursos", "localField": "curso_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$group": {"_id": "$curso.categoria", "total_matriculas": {"$sum": 1}}},
        {"$sort": {"total_matriculas": -1}},
    ]
    return list(_banco()["matriculas"].aggregate(pipeline))


def relatorio_nota_media_por_curso():
    pipeline = [
        {"$match": {"nota": {"$exists": True}}},
        {"$group": {"_id": "$curso_id", "nota_media": {"$avg": "$nota"},
                    "avaliacoes": {"$sum": 1}}},
        {"$lookup": {"from": "cursos", "localField": "_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$project": {"_id": 0, "titulo": "$curso.titulo",
                      "nota_media": 1, "avaliacoes": 1}},
        {"$sort": {"nota_media": -1}},
    ]
    return list(_banco()["matriculas"].aggregate(pipeline))


def relatorio_progresso_por_curso():
    pipeline = [
        {"$group": {"_id": "$curso_id", "matriculas": {"$sum": 1},
                    "progresso_medio": {"$avg": "$progresso"},
                    "concluidas": {"$sum": {"$cond": ["$concluida", 1, 0]}}}},
        {"$lookup": {"from": "cursos", "localField": "_id",
                     "foreignField": "_id", "as": "curso"}},
        {"$unwind": "$curso"},
        {"$project": {"_id": 0, "titulo": "$curso.titulo", "matriculas": 1,
                      "progresso_medio": 1, "concluidas": 1}},
        {"$sort": {"progresso_medio": -1}},
    ]
    return list(_banco()["matriculas"].aggregate(pipeline))