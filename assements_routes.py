from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Annotated
from dependes import pegar_sessao
from schemas import AvaliacaoSchema
from models import Avaliacoes, Pedidos, Itens_pedidos, Produtos

assements_router = APIRouter(prefix="/assements", tags=["Assements"])

@assements_router.post("/pedidos/{pedido_id}/avaliacoes/")
async def criar_comentario(pedido_id: int,
                           avaliacao_schema: AvaliacaoSchema,
                           session: Annotated[Session, Depends(pegar_sessao)]):
    pedido = session.query(Pedidos).filter(Pedidos.id == pedido_id).first()
    if not pedido:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Pedido não encontrado")
    if pedido.usuario_id != avaliacao_schema.comprador_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Somente o comprador do pedido pode avaliá-lo")

    nova_avaliacao = Avaliacoes(pedido_id=pedido_id,
                                comprador_id=avaliacao_schema.comprador_id,
                                nota=avaliacao_schema.nota,
                                comentario=avaliacao_schema.comentario)
    session.add(nova_avaliacao)
    session.commit()
    return {"Mensagem": f"Comentário criado com sucesso. ID da avaliação: {nova_avaliacao.id}"}

@assements_router.get("/produtos/{produto_id}/avaliacoes/")
async def listar_comentario(produto_id: int,
                            session: Annotated[Session, Depends(pegar_sessao)]):
    produto = session.query(Produtos).filter(Produtos.id == produto_id).first()
    if not produto:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Produto não encontrado")

    # Avaliações dos pedidos que contêm este produto
    avaliacoes = (session.query(Avaliacoes)
                  .join(Itens_pedidos, Itens_pedidos.id_pedido == Avaliacoes.pedido_id)
                  .filter(Itens_pedidos.produto_id == produto_id)
                  .distinct()
                  .all())
    return {"avaliacoes": avaliacoes}
