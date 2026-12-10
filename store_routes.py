from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependes import pegar_sessao
from models import Usuario,Loja
from schemas import LojaSchema
from typing import Annotated

store_router = APIRouter(prefix="/store", tags=["store"])

@store_router.post("/lojas/")
async def criar_loja(loja_schema:LojaSchema, session: Annotated[Session,Depends(pegar_sessao)]):

    exist_usuario = session.query(Usuario).filter(Usuario.id == loja_schema.dono_id).first()

    if not exist_usuario:
        return {"Mensagem" : "Não existe um usuário com este id"}

    if len(exist_usuario.cpf_cnpj) != 14:
        return {"Aviso" : "Apenas contas empresariais (CNPJ) podem registrar uma loja"}

    nova_loja = Loja(
        dono_id = loja_schema.dono_id,
        nome_loja= loja_schema.nome_loja,
        descricao = loja_schema.descricao
    )
    session.add(nova_loja)
    session.commit()
    return {"Loja criada com sucesso"}
    

@store_router.get("/lojas/")
async def listar_lojas(session: Annotated[Session, Depends(pegar_sessao)]):
    lojas = session.query(Loja).filter(Loja.status_ativa == True).all()
    return {"lojas": lojas}

@store_router.get("/lojas/{loja_id}/")
async def informacoes_loja(loja_id: int, session: Annotated[Session, Depends(pegar_sessao)]):
    loja = session.query(Loja).filter(Loja.id == loja_id).first()
    if not loja:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Loja não encontrada")
    return {"loja": loja}

@store_router.put("/lojas/{loja_id}/")
async def atualizar_loja(loja_id: int, loja_schema: LojaSchema,
                         session: Annotated[Session, Depends(pegar_sessao)]):
    loja = session.query(Loja).filter(Loja.id == loja_id).first()
    if not loja:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Loja não encontrada")
    if loja.dono_id != loja_schema.dono_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Somente o dono pode atualizar a loja")

    loja.nome_loja = loja_schema.nome_loja
    loja.descricao = loja_schema.descricao
    session.commit()
    session.refresh(loja)
    return {"Mensagem": "Loja atualizada com sucesso", "loja": loja}


