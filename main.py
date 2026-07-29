from fastapi import FastAPI

app = FastAPI(title="Minha primeira API")

@app.get('/')
def ola_mundo():
    return{'mensagem': 'Minha primeira API em FastAPI'}

@app.get('/sobre')
def sobre():
    return{'mensagem': 'Sobre eu'}

