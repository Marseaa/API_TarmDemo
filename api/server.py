from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from core import aguardar, gerar_orientacoes

app = FastAPI(
    title="API de Orientações Médicas",
    description="Endpoint que recebe a queixa e retorna orientações normalizadas.",
    version="1.0.0"
)

class QueixaRequest(BaseModel):
    queixa: str

class OrientacoesResponse(BaseModel):
    resultado: str


@app.on_event("startup")
def on_startup():
    aguardar(timeout_total=600)


@app.post("/orientacoes", response_model=OrientacoesResponse)
def orientacoes(body: QueixaRequest):
    resultado = gerar_orientacoes(body.queixa)
    if not resultado:
        raise HTTPException(status_code=500, detail="Não foi possível gerar orientações.")
    return OrientacoesResponse(resultado=resultado)
