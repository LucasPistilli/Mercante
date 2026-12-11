from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from dependes import pegar_sessao
from schemas import PedidoSchema, StatusPedidoSchema
from models import Pedidos, Itens_pedidos, Loja, Usuario

orders_router = APIRouter(prefix="/orders", tags=["orders"])

STATUS_VALIDOS = ["PENDENTE", "PAGO", "ENVIADO", "ENTREGUE", "CANCELADO"]


@orders_router.get("/pedidos/meus-pedidos/")
async def lista_compras(usuario_id: int,
                        session: Annotated[Session, Depends(pegar_sessao)]):
    pedidos = session.query(Pedidos).filter(Pedidos.usuario_id == usuario_id).all()
    return {"pedidos": pedidos}

@orders_router.get("/lojas/{loja_id}/pedidos/")
async def lista_vendas(loja_id: int,
                       session: Annotated[Session, Depends(pegar_sessao)]):
    loja = session.query(Loja).filter(Loja.id == loja_id).first()
    if not loja:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Loja não encontrada")
    pedidos = session.query(Pedidos).filter(Pedidos.loja_id == loja_id).all()
    return {"pedidos": pedidos}

@orders_router.get("/pedidos/{pedido_id}/")
async def detalhes_pedido(pedido_id: int,
                          session: Annotated[Session, Depends(pegar_sessao)]):
    pedido = session.query(Pedidos).filter(Pedidos.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Pedido não encontrado")
    itens = session.query(Itens_pedidos).filter(Itens_pedidos.id_pedido == pedido_id).all()
    return {"pedido": pedido, "itens": itens}

@orders_router.post("/pedidos/", status_code=status.HTTP_201_CREATED)
async def criar_pedido(pedido_schema: PedidoSchema,
                       session: Annotated[Session, Depends(pegar_sessao)]):
    # O SQLite não confere a ForeignKey sozinho, então verificamos aqui
    usuario = session.query(Usuario).filter(Usuario.id == pedido_schema.id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Usuário não encontrado")
    loja = session.query(Loja).filter(Loja.id == pedido_schema.loja_id).first()
    if not loja:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Loja não encontrada")

    novo_pedido = Pedidos(usuario_id=pedido_schema.id_usuario, loja_id=pedido_schema.loja_id)
    session.add(novo_pedido)
    session.commit()
    return {"Mensagem": f"Pedido criado com sucesso. ID do pedido: {novo_pedido.id}"}

@orders_router.put("/pedidos/{pedido_id}/status")
async def atualizar_pedido(pedido_id: int,
                           status_schema: StatusPedidoSchema,
                           session: Annotated[Session, Depends(pegar_sessao)]):
    novo_status = status_schema.status_pedido.upper()
    if novo_status not in STATUS_VALIDOS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Status inválido. Use um destes: {', '.join(STATUS_VALIDOS)}")

    pedido = session.query(Pedidos).filter(Pedidos.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Pedido não encontrado")

    pedido.status_pedido = novo_status
    session.commit()
    session.refresh(pedido)
    return {"Mensagem": "Pedido atualizado com sucesso", "pedido": pedido}

@orders_router.delete("/pedidos/{pedido_id}/")
async def remover_pedido(pedido_id: int, usuario_id: int, loja_id:int,  session: Annotated[Session, Depends(pegar_sessao)]):
    deletar = session.query(Pedidos).filter(  Pedidos.id == pedido_id
                                            , Pedidos.usuario_id == usuario_id
                                            , Pedidos.loja_id == loja_id).first()
    if not deletar:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pedido não encontrado"
            )
    session.delete(deletar)
    session.commit()
    return {"Pedido deletado com sucesso"}