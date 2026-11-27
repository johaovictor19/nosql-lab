import random
from collections import Counter
from datetime import datetime, timedelta

from pymongo.errors import WriteError

from mongo_cursos.conexao import obter_banco

random.seed(42)

VALIDADOR = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["titulo", "categoria", "preco", "vagas", "modulos"],
        "properties": {
            "titulo": {"bsonType": "string"},
            "categoria": {"bsonType": "string"},
            "preco": {"bsonType": "number", "minimum": 0},
            "vagas": {"bsonType": ["int", "long"], "minimum": 0},
            "modulos": {"bsonType": "array"},
        },
    }
}

TITULOS_POR_CATEGORIA = {
    "Dados": [
        "Python para Análise de Dados",
        "SQL do Zero",
        "Estatística Aplicada",
        "Power BI na Prática",
        "Introdução a Machine Learning",
        "Visualização de Dados",
    ],
    "Programação": [
        "Lógica de Programação",
        "JavaScript Moderno",
        "Java Orientado a Objetos",
        "APIs com Python",
        "Git e GitHub",
        "Desenvolvimento Web com HTML e CSS",
    ],
    "Design": [
        "Fundamentos de UX",
        "Figma para Iniciantes",
        "Tipografia e Cor",
        "Design de Interfaces Mobile",
        "Identidade Visual",
        "Prototipação Rápida",
    ],
    "Marketing": [
        "Marketing Digital",
        "SEO na Prática",
        "Gestão de Redes Sociais",
        "Copywriting",
        "Marketing de Conteúdo",
        "Métricas e Analytics",
    ],
    "Idiomas": [
        "Inglês Instrumental",
        "Espanhol Básico",
        "Inglês para Negócios",
        "Francês Iniciante",
        "Conversação em Inglês",
        "Redação em Língua Inglesa",
    ],
}

TAGS_POR_CATEGORIA = {
    "Dados": ["python", "pandas", "sql", "estatistica", "iniciante", "avancado"],
    "Programação": ["python", "javascript", "java", "web", "iniciante", "avancado"],
    "Design": ["ux", "ui", "figma", "cores", "iniciante", "avancado"],
    "Marketing": ["seo", "redes-sociais", "conteudo", "analytics", "iniciante", "avancado"],
    "Idiomas": ["ingles", "espanhol", "frances", "conversacao", "iniciante", "avancado"],
}

INSTRUTORES = [
    {"nome": "Ana Lima", "email": "ana@aprendamais.com"},
    {"nome": "Carlos Souza", "email": "carlos@aprendamais.com"},
    {"nome": "Marina Alves", "email": "marina@aprendamais.com"},
    {"nome": "Paulo Ribeiro", "email": "paulo@aprendamais.com"},
    {"nome": "Julia Mendes", "email": "julia@aprendamais.com"},
    {"nome": "Rafael Costa", "email": "rafael@aprendamais.com"},
]

TOPICOS_MODULO = [
    "Fundamentos",
    "Ferramentas",
    "Prática guiada",
    "Aprofundamento",
    "Projeto",
]

AULAS = [
    "Introdução",
    "Conceitos básicos",
    "Exemplo prático",
    "Exercícios",
    "Estudo de caso",
    "Revisão",
]

NOMES_ALUNOS = [
    "Beatriz Santos",
    "Lucas Pereira",
    "Fernanda Oliveira",
    "Gabriel Rocha",
    "Camila Martins",
    "Rodrigo Ferreira",
    "Larissa Gomes",
    "Thiago Barbosa",
    "Isabela Nunes",
    "Mateus Carvalho",
]


def criar_estrutura(banco):
    if "cursos" not in banco.list_collection_names():
        banco.create_collection("cursos", validator=VALIDADOR)

    banco["alunos"].create_index("email", unique=True)
    banco["matriculas"].create_index(
        [("aluno_id", 1), ("curso_id", 1)], unique=True
    )


def gerar_cursos():
    cursos = []
    for categoria, titulos in TITULOS_POR_CATEGORIA.items():
        for titulo in titulos:
            modulos = []
            for ordem in range(1, random.randint(3, 20) + 1):
                modulos.append({
                    "ordem": ordem,
                    "titulo": f"{random.choice(TOPICOS_MODULO)} {ordem}",
                    "aulas": random.sample(AULAS, random.randint(2, 4)),
                })

            cursos.append({
                "titulo": titulo,
                "categoria": categoria,
                "carga_horaria": random.choice([20, 30, 40, 60]),
                "preco": round(random.uniform(49.9, 499.9), 2),
                "vagas": random.randint(10, 40),
                "tags": random.sample(TAGS_POR_CATEGORIA[categoria], 3),
                "instrutor": random.choice(INSTRUTORES),
                "modulos": modulos,
            })
    return cursos


def gerar_alunos():
    alunos = []
    for nome in NOMES_ALUNOS:
        alunos.append({
            "nome": nome,
            "email": nome.lower().replace(" ", ".") + "@email.com",
            "data_cadastro": datetime.now() - timedelta(days=random.randint(120, 400)),
        })
    return alunos


def gerar_matriculas(ids_alunos, ids_cursos):
    todos_os_pares = [(a, c) for a in ids_alunos for c in ids_cursos]
    pares = random.sample(todos_os_pares, 30)

    matriculas = []
    for aluno_id, curso_id in pares:
        matricula = {
            "aluno_id": aluno_id,
            "curso_id": curso_id,
            "data": datetime.now() - timedelta(days=random.randint(1, 120)),
        }
        if random.random() < 0.4:
            matricula["progresso"] = 100
            matricula["concluida"] = True
            matricula["nota"] = random.randint(1, 5)
        else:
            matricula["progresso"] = random.choice([0, 10, 25, 40, 60, 80])
            matricula["concluida"] = False
        matriculas.append(matricula)
    return matriculas


def popular(banco):
    if banco["cursos"].count_documents({}) == 0:
        resultado = banco["cursos"].insert_many(gerar_cursos())
        print(f"{len(resultado.inserted_ids)} cursos inseridos.")
    else:
        print("Cursos já existem: nada a inserir.")

    if banco["alunos"].count_documents({}) == 0:
        resultado = banco["alunos"].insert_many(gerar_alunos())
        print(f"{len(resultado.inserted_ids)} alunos inseridos.")
    else:
        print("Alunos já existem: nada a inserir.")

    if banco["matriculas"].count_documents({}) == 0:
        ids_alunos = [a["_id"] for a in banco["alunos"].find({}, {"_id": 1})]
        ids_cursos = [c["_id"] for c in banco["cursos"].find({}, {"_id": 1})]
        matriculas = gerar_matriculas(ids_alunos, ids_cursos)
        resultado = banco["matriculas"].insert_many(matriculas)
        print(f"{len(resultado.inserted_ids)} matrículas inseridas.")

        por_curso = Counter(m["curso_id"] for m in matriculas)
        for curso_id, quantidade in por_curso.items():
            banco["cursos"].update_one(
                {"_id": curso_id}, {"$inc": {"vagas": -quantidade}}
            )
    else:
        print("Matrículas já existem: nada a inserir.")


def demonstrar_validacao(banco):
    curso_invalido = {
        "titulo": "Curso com preço negativo",
        "categoria": "Dados",
        "preco": -10,
        "vagas": 5,
        "modulos": [],
    }
    try:
        resultado = banco["cursos"].insert_one(curso_invalido)
        print("ERRO: o documento inválido foi aceito.")
        banco["cursos"].delete_one({"_id": resultado.inserted_id})
    except WriteError as erro:
        print(f"Documento com preço negativo REJEITADO (código {erro.code}): falhou na validação.")


def main():
    banco = obter_banco()
    criar_estrutura(banco)
    popular(banco)
    demonstrar_validacao(banco)


if __name__ == "__main__":
    main()