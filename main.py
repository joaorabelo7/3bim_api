from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import ProdutoDB
from models import RoupaDB
from schemas import ProdutoCreate, ProdutoResponse
from schemas import RoupaCreate, RoupaResponse
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware


Base.metadata.create_all(bind=engine) # cria as tabelas, se ainda não existirem
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    # em produção, restringir para o domínio real do front-end
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.get('/produtos', response_model=list[ProdutoResponse])
def listar_produtos(db: Session = Depends(get_db)):
    return db.query(ProdutoDB).all()

@app.post('/produtos', response_model=ProdutoResponse, status_code=201)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    novo_produto = ProdutoDB(**produto.model_dump())
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_pr

# GET /produtos/{id} -> retorna um único produto pe5lo id
@app.get('/produtos/{produto_id}', response_model=ProdutoResponse)
def obter_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(ProdutoDB).filter(ProdutoDB.id ==
    produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail='Produto nãoencontrado')
    return produto

# DELETE /produtos/{id} -> remove um produto do banco de dados
@app.delete('/produtos/{produto_id}', status_code=204)
def remover_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = db.query(ProdutoDB).filter(ProdutoDB.id ==produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail='Produto não encontrado')
    db.delete(produto)
    db.commit()


# PUT /produtos/{id} -> atualiza um produto existente no banco
@app.put('/produtos/{produto_id}', response_model=ProdutoResponse)
def atualizar_produto(produto_id: int, dados: ProdutoCreate, db:
Session = Depends(get_db)):
    produto = db.query(ProdutoDB).filter(ProdutoDB.id ==produto_id).first()
    if produto is None:
        raise HTTPException(status_code=404, detail='Produto nãoencontrado')
    produto.nome = dados.nome
    produto.preco = dados.preco
    produto.quantidade = dados.quantidade
    db.commit()
    db.refresh(produto)
    return produto


# ROUPAS

#GET
@app.get('/roupas', response_model=list[RoupaResponse])
def listar_roupas(db: Session = Depends(get_db)):
    return db.query(RoupaDB).all()

#POST
@app.post('/roupas', response_model=RoupaResponse, status_code=201)
def criar_roupa(roupa: RoupaCreate, db: Session = Depends(get_db)):
    novo_roupa = RoupaDB(**roupa.dict())
    db.add(novo_roupa)
    db.commit()
    db.refresh(novo_roupa)
    return novo_roupa

@app.get('/roupas/{roupa_id}', response_model=RoupaResponse)
def obter_roupa(roupa_id: int, db: Session = Depends(get_db)):
    roupa = db.query(RoupaDB).filter(RoupaDB.id==roupa_id).first()
    if roupa is None:
        raise HTTPException(status_code=404, detail='Roupa não encontrada')
    return roupa

# DELETE /produtos/{id} -> remove um produto do banco de dados
@app.delete('/roupas/{roupa_id}', status_code=204)
def remover_reoupa(roupa_id: int, db: Session = Depends(get_db)):
    roupa = db.query(RoupaDB).filter(RoupaDB.id==roupa_id).first()
    if roupa is None:
        raise HTTPException(status_code=404, detail='Roupa não encontrado')
    db.delete(roupa)
    db.commit()

# PUT /produtos/{id} -> atualiza um produto existente no banco
@app.put('/roupas/{roupa_id}', response_model=RoupaResponse)
def atualizar_roupa(roupa_id: int, dados: RoupaCreate, db:
Session = Depends(get_db)):
    roupa = db.query(RoupaDB).filter(RoupaDB.id==roupa_id).first()
    if roupa is None:
        raise HTTPException(status_code=404, detail='Roupa nãoencontrado')
    roupa.nome = dados.nome
    roupa.marca = dados.marca
    roupa.caimento = dados.caimento
    roupa.tamanho = dados.tamanho
    db.commit()
    db.refresh(roupa)
    return roupa



