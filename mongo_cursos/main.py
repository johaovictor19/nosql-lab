from mongo_cursos import repositorio


def ler_numero(mensagem, minimo, maximo):
    while True:
        texto = input(mensagem).strip()
        if texto.isdigit() and minimo <= int(texto) <= maximo:
            return int(texto)
        print(f"Digite um número entre {minimo} e {maximo}.")


def descrever_curso(curso):
    return (
        f"{curso['titulo']} | {curso['categoria']} | R$ {curso['preco']:.2f} "
        f"| {curso['carga_horaria']}h | vagas: {curso['vagas']} "
        f"| tags: {', '.join(curso['tags'])}"
    )


def descrever_matricula(matricula):
    situacao = "concluída" if matricula["concluida"] else "em andamento"
    texto = (
        f"{matricula['aluno']} em {matricula['curso']} "
        f"| progresso: {matricula['progresso']}% ({situacao})"
    )
    if "nota" in matricula:
        texto += f" | nota: {matricula['nota']}"
    return texto


def opcao_buscar_cursos():
    categoria = input("Categoria (Enter para ignorar): ").strip() or None
    texto_preco = input("Preço máximo (Enter para ignorar): ").strip()
    tag = input("Tag (Enter para ignorar): ").strip() or None

    preco_max = None
    if texto_preco:
        try:
            preco_max = float(texto_preco.replace(",", "."))
        except ValueError:
            print("Preço inválido.")
            return

    cursos = repositorio.buscar_cursos(categoria, preco_max, tag)
    if not cursos:
        print("Nenhum curso encontrado.")
        return

    print(f"\n{len(cursos)} curso(s) encontrado(s):")
    for curso in cursos:
        print(f"  - {descrever_curso(curso)}")


def opcao_matricular_aluno():
    alunos = repositorio.listar_alunos()
    if not alunos:
        print("Nenhum aluno encontrado.")
        return

    print("\nAlunos:")
    for posicao, aluno in enumerate(alunos, start=1):
        print(f"  {posicao}. {aluno['nome']} ({aluno['email']})")

    escolha_aluno = ler_numero("Número (0 para cancelar): ", 0, len(alunos))
    if escolha_aluno == 0:
        return
    aluno = alunos[escolha_aluno - 1]

    cursos = repositorio.buscar_cursos()
    if not cursos:
        print("Nenhum curso encontrado.")
        return

    print("\nCursos:")
    for posicao, curso in enumerate(cursos, start=1):
        print(f"  {posicao}. {descrever_curso(curso)}")

    escolha_curso = ler_numero("Número (0 para cancelar): ", 0, len(cursos))
    if escolha_curso == 0:
        return
    curso = cursos[escolha_curso - 1]

    try:
        repositorio.matricular_aluno(aluno["_id"], curso["_id"])
        print(f"{aluno['nome']} matriculado(a) em {curso['titulo']}.")
    except ValueError as erro:
        print(f"Não foi possível matricular: {erro}")


def opcao_atualizar_progresso():
    matriculas = repositorio.listar_matriculas()
    if not matriculas:
        print("Nenhuma matrícula encontrada.")
        return

    print("\nMatrículas:")
    for posicao, matricula in enumerate(matriculas, start=1):
        print(f"  {posicao}. {descrever_matricula(matricula)}")

    escolha = ler_numero("Número (0 para cancelar): ", 0, len(matriculas))
    if escolha == 0:
        return
    matricula = matriculas[escolha - 1]

    progresso = ler_numero("Novo progresso (0 a 100): ", 0, 100)
    repositorio.atualizar_progresso(matricula["_id"], progresso)
    print("Progresso atualizado.")


def opcao_avaliar():
    concluidas = [m for m in repositorio.listar_matriculas() if m["concluida"]]
    if not concluidas:
        print("Nenhuma matrícula concluída encontrada.")
        return

    print("\nMatrículas concluídas:")
    for posicao, matricula in enumerate(concluidas, start=1):
        print(f"  {posicao}. {descrever_matricula(matricula)}")

    escolha = ler_numero("Número (0 para cancelar): ", 0, len(concluidas))
    if escolha == 0:
        return
    matricula = concluidas[escolha - 1]

    nota = ler_numero("Nota (1 a 5): ", 1, 5)
    try:
        repositorio.avaliar(matricula["_id"], nota)
        print("Avaliação registrada.")
    except ValueError as erro:
        print(f"Não foi possível avaliar: {erro}")


def opcao_relatorios():
    print("\n=== Relatório 1: matrículas por categoria ===")
    for linha in repositorio.relatorio_matriculas_por_categoria():
        print(f"  {linha['_id']}: {linha['total_matriculas']} matrícula(s)")

    print("\n=== Relatório 2: nota média por curso ===")
    for linha in repositorio.relatorio_nota_media_por_curso():
        print(
            f"  {linha['titulo']}: {linha['nota_media']:.2f} "
            f"({linha['avaliacoes']} avaliação(ões))"
        )

    print("\n=== Relatório 3: progresso médio por curso ===")
    for linha in repositorio.relatorio_progresso_por_curso():
        print(
            f"  {linha['titulo']}: {linha['progresso_medio']:.1f}% "
            f"| {linha['matriculas']} matrícula(s) "
            f"| {linha['concluidas']} concluída(s)"
        )


def main():
    while True:
        print("\n===== Aprenda+ =====")
        print("1 - Buscar cursos")
        print("2 - Matricular aluno")
        print("3 - Atualizar progresso")
        print("4 - Avaliar")
        print("5 - Exibir relatórios")
        print("0 - Sair")

        escolha = ler_numero("Opção: ", 0, 5)
        if escolha == 0:
            print("Até logo!")
            break
        elif escolha == 1:
            opcao_buscar_cursos()
        elif escolha == 2:
            opcao_matricular_aluno()
        elif escolha == 3:
            opcao_atualizar_progresso()
        elif escolha == 4:
            opcao_avaliar()
        elif escolha == 5:
            opcao_relatorios()


if __name__ == "__main__":
    main()