from pydantic import BaseModel , EmailStr, Field


class UsuarioSchema(BaseModel):

    nome: str
    email : EmailStr
    senha: str
    cpf_cnpj : str

    class Config:
        from_attributes = True


class PedidoSchema(BaseModel):
    id_usuario: int
    loja_id: int  # loja onde o pedido é feito (sem ela o pedido não aparece nas vendas nem pode ser apagado)

    class Config:
        from_attributes = True


class StatusPedidoSchema(BaseModel):
    status_pedido: str  # PENDENTE, PAGO, ENVIADO, ENTREGUE, CANCELADO


class AvaliacaoSchema(BaseModel):
    comprador_id: int
    nota: int = Field(ge=1, le=5)
    comentario: str


class LoginSchema(BaseModel):
    email: EmailStr
    senha: str

    class Config:
        from_attributes = True


class LojaSchema(BaseModel):
    dono_id: int
    nome_loja: str
    descricao: str

class ProdutoSchema(BaseModel):
    nome: str
    descricao: str
    quantidade_estoque: int
    categoria: str
    valor_unitario: float

class ProdutoResponseSchema(BaseModel):
    nome: str
    descricao: str
    quantidade_estoque: int
    categoria: str
    valor_unitario: float

    class Config:
        orm_mode = True