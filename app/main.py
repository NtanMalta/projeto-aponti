import os #ler variaveis de ambiente do container
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException #cria a aolicaçao web e  gerencia a injeçao de dependencias
from pydantic import BaseModel #valida o formato e os tipos dos dados JSON que chega da requisiçao
from sqlalchemy import create_engine, Column, Integer, String, Boolean # tipos de colunas da tabela e o gerenciador de sessoes para consulta
from sqlalchemy.orm import sessionmaker, declarative_base, Session #

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://admin:admin123@db:5432/tarefas_db"
)

engine = create_engine(DATABASE_URL) #cria o canal de comunicação
SessionLocal = sessionmaker(autocommit = False, autoflush = False, bind=engine) #cada HTTP usará uma sessão isolada
Base = declarative_base() #permite transformar classes python em tabelas reais

class TarefaDB(Base):
    __tablename__ = "tarefas"

    id = Column(Integer, primary_key = True, index = True)
    titulo = Column(String, nullable = False)
    concluida = Column(Boolean, default = False)

Base.metadata.create_all(bind = engine)

app = FastAPI(title = "API de tarefas")

class TarefaCreate(BaseModel):
    titulo: str
    concluida: bool = False

class TarefaUpdate(BaseModel):
    titulo: Optional[str] = None
    concluida: Optional[bool] = None

def get_db(): #evitar vazamento de conexoes abertas no banco
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 

@app.post("/tarefas", status_code=201)
def criar_tarefa(tarefa: TarefaCreate, db: Session = Depends(get_db)):
    nova_tarefa = TarefaDB(titulo = tarefa.titulo, concluida = tarefa.concluida)
    db.add(nova_tarefa)
    db.commit()
    db.refresh(nova_tarefa)
    return nova_tarefa

@app.get("/tarefas")
def listar_tarefas(db: Session = Depends(get_db)):
    return db.query(TarefaDB).all()

@app.put("/tarefas/{tarefa_id}")
def atualizar_tarefa(
    tarefa_id: int, dados: TarefaUpdate, db: Session = Depends(get_db)
):
    tarefa = db.query(TarefaDB).filter(TarefaDB.id == tarefa_id).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")

    if dados.titulo is not None:
        tarefa.titulo = dados.titulo
    if dados.concluida is not None:
        tarefa.concluida = dados.concluida

    db.commit()
    db.refresh(tarefa)
    return tarefa


@app.delete("/tarefas/{tarefa_id}")
def deletar_tarefa(tarefa_id: int, db: Session = Depends(get_db)):
    tarefa = db.query(TarefaDB).filter(TarefaDB.id == tarefa_id).first()
    if not tarefa:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")

    db.delete(tarefa)
    db.commit()
    return {"mensagem": f"Tarefa {tarefa_id} removida com sucesso"}
