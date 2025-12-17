from datetime import date
from typing import Optional
from sqlmodel import Field, SQLModel

class Lancamento(SQLModel, table=True):
    # Esta linha previne o erro nos lançamentos também
    __table_args__ = {"extend_existing": True}

    id: Optional[int] = Field(default=None, primary_key=True)
    data_lancamento: date
    historico: str
    valor: float
    conta_debito: str 
    conta_credito: str