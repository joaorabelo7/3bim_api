from pydantic import BaseModel
class ProdutoBase(BaseModel):
    nome: str
    preco: float
    quantidade: int

class ProdutoCreate(ProdutoBase):
    pass
class ProdutoResponse(ProdutoBase):
    id: int
    
class Config:
    from_attributes = True

# ROUPAS

class RoupaBase(BaseModel):
    nome: str
    marca: str
    caimento: str
    tamanho: str

class RoupaCreate(RoupaBase):
    pass
class RoupaResponse(RoupaBase):
    id: int
    
class Config:
    from_attributes = True

