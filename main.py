# ============================================================
# IMPORTAÇÕES
# ============================================================

# Importa o FastAPI, que será usado para criar nossa API.
# Depends permite criar dependências, como a conexão com o banco.
from fastapi import FastAPI, Depends

# Importa a classe Session do SQLAlchemy.
# Ela representa uma sessão/conexão usada para realizar operações
# no banco de dados.
from sqlalchemy.orm import Session

# Importa:
# Base   -> classe base usada pelos modelos do SQLAlchemy
# engine -> configuração/conexão com o banco de dados
# get_db -> função que fornece uma sessão do banco para cada requisição
from database import Base, engine, get_db

# Importa o modelo ProdutoDB.
# Esse modelo representa a tabela de produtos no banco de dados.
from models import ProdutoDB

# Importa o modelo RoupaDB.
# Esse modelo representa a tabela de roupas no banco de dados.
from models import RoupaDB

# Importa os schemas relacionados aos produtos.
#
# ProdutoCreate:
#   Define os dados necessários para criar/atualizar um produto.
#
# ProdutoResponse:
#   Define o formato dos dados que a API irá devolver.
from schemas import ProdutoCreate, ProdutoResponse

# Importa os schemas relacionados às roupas.
from schemas import RoupaCreate, RoupaResponse

# HTTPException permite retornar erros HTTP personalizados,
# por exemplo, erro 404 quando um produto não existe.
from fastapi import HTTPException

# Importa o middleware CORS.
# CORS permite que aplicações de outros domínios/portas,
# como um frontend React, possam acessar essa API.
from fastapi.middleware.cors import CORSMiddleware


# ============================================================
# CRIAÇÃO DA APLICAÇÃO
# ============================================================

# Essa linha poderia criar as tabelas diretamente:
#
# Base.metadata.create_all(bind=engine)
#
# Ela verifica os modelos registrados no Base e cria as tabelas
# que ainda não existem no banco.
#
# Porém, ela está comentada porque vamos fazer isso no evento
# de inicialização da aplicação.
#
# Base.metadata.create_all(bind=engine)


# Cria a aplicação FastAPI.
#
# A variável "app" será usada para registrar todas as rotas
# da nossa API.
app = FastAPI()


# ============================================================
# CRIAÇÃO DAS TABELAS AO INICIAR A API
# ============================================================

# @app.on_event("startup") indica que a função abaixo será
# executada quando a aplicação FastAPI iniciar.
#
# OBSERVAÇÃO:
# Em versões mais novas do FastAPI, recomenda-se utilizar
# lifespan em vez de on_event.
@app.on_event("startup")
def criar_tabelas():

    # Cria no banco de dados todas as tabelas definidas
    # pelos modelos que ainda não existirem.
    #
    # "bind=engine" informa qual banco de dados será utilizado.
    Base.metadata.create_all(bind=engine)


# ============================================================
# FUNÇÃO PARA BUSCAR UM PRODUTO
# ============================================================

# Essa função recebe:
#
# db:
#   Sessão do banco de dados.
#
# produto_id:
#   ID do produto que queremos encontrar.
#
# O retorno será o produto encontrado ou None caso não exista.
def buscar_produto(db: Session, produto_id: int):

    # db.query(ProdutoDB)
    #   -> inicia uma consulta na tabela representada por ProdutoDB.
    #
    # .filter(...)
    #   -> adiciona uma condição à consulta.
    #
    # ProdutoDB.id == produto_id
    #   -> procura um produto cujo ID seja igual ao ID recebido.
    #
    # .first()
    #   -> pega apenas o primeiro resultado.
    #   -> se não encontrar nada, retorna None.
    return db.query(ProdutoDB).filter(ProdutoDB.id == produto_id).first()


# ============================================================
# PRODUTOS - GET /produtos
# ============================================================

# @app.get define uma rota HTTP do tipo GET.
#
# Quando alguém acessar:
#
# GET /produtos
#
# essa função será executada.
#
# response_model=list[ProdutoResponse]
# indica que a resposta será uma lista de objetos
# no formato definido pelo schema ProdutoResponse.
@app.get('/produtos', response_model=list[ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):

    # Consulta todos os registros da tabela ProdutoDB.
    #
    # .all() retorna todos os produtos encontrados.
    return db.query(ProdutoDB).all()


# ============================================================
# PRODUTOS - POST /produtos
# ============================================================

# @app.post define uma rota HTTP do tipo POST.
#
# POST normalmente é utilizado para criar novos registros.
#
# response_model=ProdutoResponse
# define o formato da resposta.
#
# status_code=201
# significa "Created" (recurso criado com sucesso).
@app.post('/produtos', response_model=ProdutoResponse, status_code=201)
def criar_produto(
    # "produto" recebe os dados enviados pelo cliente.
    #
    # ProdutoCreate é o schema que valida esses dados.
    produto: ProdutoCreate,

    # Depends(get_db) solicita uma sessão do banco de dados.
    #
    # O FastAPI executa get_db e entrega a sessão nessa variável.
    db: Session = Depends(get_db)
):

    # Cria um novo objeto ProdutoDB.
    #
    # produto.dict() transforma os dados do schema em um dicionário.
    #
    # ** faz o "desempacotamento" do dicionário.
    #
    # Por exemplo:
    #
    # produto.dict() =
    # {
    #     "nome": "Camisa",
    #     "preco": 50,
    #     "quantidade": 10
    # }
    #
    # O ** transforma isso em:
    #
    # ProdutoDB(
    #     nome="Camisa",
    #     preco=50,
    #     quantidade=10
    # )
    novo_produto = ProdutoDB(**produto.dict())

    # Adiciona o novo produto à sessão do banco.
    #
    # Nesse momento, ele ainda não foi necessariamente gravado
    # definitivamente no banco.
    db.add(novo_produto)

    # Confirma a transação.
    #
    # É aqui que a alteração é efetivamente enviada ao banco.
    db.commit()

    # Atualiza o objeto "novo_produto" com os dados que foram
    # gerados pelo banco.
    #
    # Por exemplo, o banco pode ter gerado automaticamente
    # o ID do produto.
    db.refresh(novo_produto)

    # Retorna o produto criado.
    return novo_produto


# ============================================================
# PRODUTOS - GET /produtos/{produto_id}
# ============================================================

# Essa rota recebe um ID pela URL.
#
# Exemplo:
#
# GET /produtos/5
#
# Nesse caso:
#
# produto_id = 5
@app.get('/produtos/{produto_id}', response_model=ProdutoResponse)
def obter_produto(
    produto_id: int,
    db: Session = Depends(get_db)
):

    # Procura o produto utilizando a função auxiliar
    # que criamos anteriormente.
    produto = buscar_produto(db, produto_id)

    # Se o produto não existir, "buscar_produto" retorna None.
    if produto is None:

        # Retorna um erro HTTP 404.
        #
        # 404 significa "Not Found".
        raise HTTPException(
            status_code=404,
            detail='Produto não encontrado'
        )

    # Se o produto existir, retorna os dados dele.
    return produto


# ============================================================
# PRODUTOS - PUT /produtos/{produto_id}
# ============================================================

# PUT é utilizado para atualizar um registro existente.
#
# Exemplo:
#
# PUT /produtos/5
#
# O corpo da requisição deverá conter os novos dados do produto.
@app.put('/produtos/{produto_id}', response_model=ProdutoResponse)
def atualizar_produto(
    produto_id: int,
    dados: ProdutoCreate,
    db: Session = Depends(get_db)
):

    # Primeiro procura o produto que será atualizado.
    produto = buscar_produto(db, produto_id)

    # Verifica se o produto existe.
    if produto is None:

        # Se não existir, retorna erro 404.
        raise HTTPException(
            status_code=404,
            detail='Produto não encontrado'
        )

    # Atualiza o nome do produto.
    produto.nome = dados.nome

    # Atualiza o preço.
    produto.preco = dados.preco

    # Atualiza a quantidade.
    produto.quantidade = dados.quantidade

    # Salva as alterações no banco.
    db.commit()

    # Atualiza o objeto com os dados atuais do banco.
    db.refresh(produto)

    # Retorna o produto atualizado.
    return produto


# ============================================================
# PRODUTOS - DELETE /produtos/{produto_id}
# ============================================================

# DELETE é utilizado para remover um registro.
#
# Exemplo:
#
# DELETE /produtos/5
#
# status_code=204 significa:
#
# "No Content"
#
# Ou seja, a operação deu certo, mas não há conteúdo para
# devolver na resposta.
@app.delete('/produtos/{produto_id}', status_code=204)
def remover_produto(
    produto_id: int,
    db: Session = Depends(get_db)
):

    # Procura o produto pelo ID.
    produto = buscar_produto(db, produto_id)

    # Verifica se encontrou o produto.
    if produto is None:

        # Caso não exista, retorna erro 404.
        raise HTTPException(
            status_code=404,
            detail='Produto não encontrado'
        )

    # Marca o produto para ser excluído.
    db.delete(produto)

    # Confirma a exclusão no banco.
    db.commit()


# ============================================================
# ROUPAS
# ============================================================


# ============================================================
# FUNÇÃO PARA BUSCAR UMA ROUPA
# ============================================================

# Essa função é semelhante à buscar_produto.
#
# A diferença é que ela procura na tabela/modelo RoupaDB.
def buscar_roupa(db: Session, roupa_id: int):

    # Procura uma roupa cujo ID seja igual ao roupa_id.
    #
    # .first() retorna a primeira encontrada ou None.
    return db.query(RoupaDB).filter(RoupaDB.id == roupa_id).first()


# ============================================================
# ROUPAS - GET /roupas
# ============================================================

# Cria uma rota GET para listar todas as roupas.
#
# Exemplo:
#
# GET /roupas
#
# A resposta será uma lista de RoupaResponse.
@app.get('/roupas', response_model=list[RoupaResponse])
def listar_roupas(
    db: Session = Depends(get_db)
):

    # Busca todas as roupas no banco.
    return db.query(RoupaDB).all()


# ============================================================
# ROUPAS - POST /roupas
# ============================================================

# Cria uma rota POST para cadastrar uma nova roupa.
#
# Exemplo:
#
# POST /roupas
@app.post('/roupas', response_model=RoupaResponse, status_code=201)
def criar_roupa(
    roupa