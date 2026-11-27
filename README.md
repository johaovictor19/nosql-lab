# Aprenda+ - Catálogo de Cursos em MongoDB

Projeto desenvolvido em Python com PyMongo para a migração do catálogo de cursos da plataforma Aprenda+ para o MongoDB.

## Estrutura do projeto

```text
nosql-lab/
├── README.md
└── mongo_cursos/
    ├── __init__.py
    ├── conexao.py
    ├── seed.py
    ├── repositorio.py
    └── main.py
```

## Como executar

1. Instale a biblioteca `pymongo`:

```bash
pip install pymongo
```

2. Configure as variáveis de ambiente `MONGO_URI` e `MONGO_DB` (usando MongoDB Atlas ou local):

No PowerShell (Windows):
```powershell
$env:MONGO_URI="mongodb+srv://<usuario>:<senha>@<cluster>.mongodb.net/"
# ou local: $env:MONGO_URI="mongodb://localhost:27017"
$env:MONGO_DB="aprendamais"
```

No Linux/macOS:
```bash
export MONGO_URI="mongodb+srv://<usuario>:<senha>@<cluster>.mongodb.net/"
# ou local: export MONGO_URI="mongodb://localhost:27017"
export MONGO_DB="aprendamais"
```
> **Importante:** use um banco novo e vazio (por exemplo, `MONGO_DB="aprendamais_seunome"`).
> O seed só insere dados em coleções vazias, então um banco já usado por outro projeto não será populado corretamente.

3. Dentro da pasta `nosql-lab/`, execute primeiro a carga inicial e depois o menu:

```bash
python -m mongo_cursos.seed
python -m mongo_cursos.main
```

O `seed.py` cria a coleção `cursos` com validação (`titulo`, `categoria`, `preco >= 0`, `vagas >= 0` e `modulos` como array), cria os índices únicos, insere 30 cursos em 5 categorias, 10 alunos e 30 matrículas usando `insert_many` e demonstra a rejeição de um curso com preço negativo. O script é idempotente: rodar duas vezes não duplica os dados.

Saída esperada do `seed.py`:

```text
# 1ª execução
30 cursos inseridos.
10 alunos inseridos.
30 matrículas inseridas.
Documento com preço negativo REJEITADO (código 121): falhou na validação.

# 2ª execução
Cursos já existem: nada a inserir.
Alunos já existem: nada a inserir.
Matrículas já existem: nada a inserir.
Documento com preço negativo REJEITADO (código 121): falhou na validação.
```

No menu (`main.py`), é possível buscar cursos, matricular aluno, atualizar progresso, avaliar cursos concluídos e exibir os três relatórios: **matrículas por categoria**, **nota média por curso** e **progresso médio por curso**.

## Justificativas de modelagem

O banco usa três coleções: `cursos`, `alunos` e `matriculas`.

- **Instrutor (embutido em `cursos`):** tem poucos dados (nome e e-mail), é sempre lido junto com o curso e não cresce ao longo do tempo. Embutir evita uma consulta extra sem impacto no tamanho do documento.
- **Módulos e aulas (embutidos em `cursos`):** a página de um curso precisa carregar o curso inteiro e sua lista ordenada de módulos de uma vez só. Embutir resolve isso em uma única leitura, eliminando os vários joins do modelo relacional. Como a quantidade de módulos por curso é limitada (de 3 a 20 módulos), o documento fica muito abaixo do limite de 16 MB do MongoDB. Na listagem de cursos (`buscar_cursos`), é usada projeção para não retornar os módulos e manter a consulta leve.
- **Alunos (coleção própria `alunos`):** entidade independente, com índice único de e-mail, que pode se relacionar com vários cursos.
- **Matrículas (coleção própria `matriculas` com `aluno_id` e `curso_id`):** a quantidade de matrículas cresce continuamente e sem limite fixo, além de sofrer atualizações frequentes de progresso e avaliação. Referenciar em coleção separada evita estourar o limite de 16 MB no documento do curso e impede que a página do curso carregue todas as matrículas sem necessidade.

## Pergunta do desafio

**Em que situação embutir as matrículas dentro do documento do curso seria um erro de modelagem?**

Seria um erro sempre que o curso puder receber um número grande ou ilimitado de alunos ao longo do tempo, como acontece em plataformas de cursos livres. Como o array de matrículas só cresceria, o documento do curso poderia atingir o limite máximo de 16 MB do MongoDB e impedir novas matrículas.

Mesmo antes de chegar aos 16 MB, esse desenho prejudicaria o desempenho: toda leitura da página do curso traria um documento pesado cheio de matrículas desnecessárias para aquela tela; atualizações de progresso de vários alunos disputariam escrita no mesmo documento; e consultas voltadas ao aluno (como listar os cursos de um aluno específico) ou relatórios consolidados ficariam mais complexos e lentos.