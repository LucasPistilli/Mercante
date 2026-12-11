from fastapi import APIRouter , Depends , HTTPException
from sqlalchemy.orm import Session
from starlette import status

from models import Usuario
from dependes import pegar_sessao
from jose import jwt
from datetime import datetime, timedelta, timezone
from main import bcrypt_context, SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

from schemas import UsuarioSchema, LoginSchema
from typing import Annotated

auth_router = APIRouter(prefix="/auth", tags=["auth"])


def criar_token(id_usuario):
    duracao = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    data_expiracao = datetime.now(timezone.utc) + duracao
    dic_info = {"sub": str(id_usuario), "exp": data_expiracao}
    jwt_codificado = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)
    return jwt_codificado


def autenticar_usuario(email, senha, session):
    usuario = session.query(Usuario).filter(Usuario.email==email).first()
    if not usuario:
        return False
    elif not bcrypt_context.verify(senha, usuario.senha):
        return False
    return usuario

@auth_router.post("/usuarios/")
async def cadastro(usuario_schema : UsuarioSchema, session: Annotated[Session,Depends(pegar_sessao)]):
    usuario = session.query(Usuario).filter(Usuario.email == usuario_schema.email).first()

    if usuario:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    else:
        usuario_schema.cpf_cnpj = usuario_schema.cpf_cnpj.replace(".","").replace("-","").replace("/","")
        senha_cript = bcrypt_context.hash(usuario_schema.senha)
        novo_usuario = Usuario(nome=usuario_schema.nome , email=usuario_schema.email, senha=senha_cript, cpf_cnpj=usuario_schema.cpf_cnpj) 
        session.add(novo_usuario)   
        session.commit()
        return{"Mensagem": f"Usuario cadastrado com Sucesso {usuario_schema.email}"}

@auth_router.post("/login/")
async def login(login_schema: LoginSchema,
                session: Annotated[Session, Depends(pegar_sessao)]):
    usuario = autenticar_usuario(login_schema.email, login_schema.senha, session)
    if not usuario:
        raise HTTPException(status_code=400,
                            detail="Usuário não encontrado ou credenciais inválidas")
    else:
        access_token = criar_token(usuario.id)
        return {"access_token": access_token, "token_type": "Bearer"}
        
@auth_router.get("/usuarios/me/")
async def retorno_dados(usuario_id,session: Annotated[Session, Depends(pegar_sessao)]):
    dados_usuario = session.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not dados_usuario :
        raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Usuário não encontrado"
                    )
    return dados_usuario
    
@auth_router.put("/usuarios/me/")
async def atualizar_dados(usuario_id : int,usuario_schema : UsuarioSchema, session: Annotated[Session,Depends(pegar_sessao)]):
    atualizar_usuario = session.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not atualizar_usuario :
            raise HTTPException(
                            status_code=status.HTTP_404_NOT_FOUND,
                            detail="Usuário não encontrado"
                        )
    senha_cript = bcrypt_context.hash(usuario_schema.senha)
    atualizar_usuario.nome = usuario_schema.nome
    atualizar_usuario.email = usuario_schema.email
    atualizar_usuario.senha= senha_cript
    atualizar_usuario.cpf_cnpj = usuario_schema.cpf_cnpj


    session.commit()
    session.refresh(atualizar_usuario)
    return {"Usuário atualizado com sucesso"}

@auth_router.delete("/usuario/{usuario_id}/")
async def remover_usuario(usuario_id: int,  session: Annotated[Session, Depends(pegar_sessao)]):
    deletar = session.query(Usuario).filter(Usuario.id == usuario_id).first()
    if not deletar:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario não encontrado."
            )
    session.delete(deletar)
    session.commit()
    return {"Usuário deletado com sucesso!"}
    
