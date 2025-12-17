from sqlmodel import SQLModel, Session, create_engine, select, delete
from src.models.account_model import ContaContabil
from src.models.lancamento_model import Lancamento 
import os

sqlite_file_name = "data/contabilidade.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url)

def get_session():
    return Session(engine)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def salvar_lancamento(lancamento: Lancamento):
    with Session(engine) as session:
        session.add(lancamento)
        session.commit()
        session.refresh(lancamento)
    return lancamento

def limpar_todos_lancamentos():
    with Session(engine) as session:
        statement = delete(Lancamento)
        session.exec(statement)
        session.commit()

def populate_initial_data():
    with Session(engine) as session:
        statement = select(ContaContabil)
        results = session.exec(statement).first()
        
        if not results:
            print("Inserindo Plano de Contas Expandido...")
            contas_iniciais = [
                # --- ATIVO ---
                ContaContabil(codigo="1", nome="ATIVO", nivel=1, tipo="Sintética", natureza="Devedora", grupo="Ativo"),
                
                # Ativo Circulante
                ContaContabil(codigo="1.1", nome="ATIVO CIRCULANTE", nivel=2, tipo="Sintética", natureza="Devedora", grupo="Ativo"),
                ContaContabil(codigo="1.1.1", nome="Caixa e Equivalentes", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Ativo"),
                ContaContabil(codigo="1.1.2", nome="Bancos Conta Movimento", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Ativo"),
                ContaContabil(codigo="1.1.3", nome="Clientes a Receber", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Ativo"),
                ContaContabil(codigo="1.1.4", nome="Estoques de Mercadorias", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Ativo"),
                
                # Ativo Não Circulante
                ContaContabil(codigo="1.2", nome="ATIVO NÃO CIRCULANTE", nivel=2, tipo="Sintética", natureza="Devedora", grupo="Ativo"),
                ContaContabil(codigo="1.2.1", nome="Imobilizado (Móveis/Veículos)", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Ativo"),
                
                # --- PASSIVO ---
                ContaContabil(codigo="2", nome="PASSIVO", nivel=1, tipo="Sintética", natureza="Credora", grupo="Passivo"),
                
                # Passivo Circulante
                ContaContabil(codigo="2.1", nome="PASSIVO CIRCULANTE", nivel=2, tipo="Sintética", natureza="Credora", grupo="Passivo"),
                ContaContabil(codigo="2.1.1", nome="Fornecedores", nivel=3, tipo="Analítica", natureza="Credora", grupo="Passivo"),
                ContaContabil(codigo="2.1.2", nome="Salários e Encargos a Pagar", nivel=3, tipo="Analítica", natureza="Credora", grupo="Passivo"),
                ContaContabil(codigo="2.1.3", nome="Impostos a Recolher", nivel=3, tipo="Analítica", natureza="Credora", grupo="Passivo"),
                
                # Passivo Não Circulante (NOVO)
                ContaContabil(codigo="2.2", nome="PASSIVO NÃO CIRCULANTE", nivel=2, tipo="Sintética", natureza="Credora", grupo="Passivo"),
                ContaContabil(codigo="2.2.1", nome="Empréstimos Longo Prazo", nivel=3, tipo="Analítica", natureza="Credora", grupo="Passivo"),
                ContaContabil(codigo="2.2.2", nome="Provisões para Contingências", nivel=3, tipo="Analítica", natureza="Credora", grupo="Passivo"),

                # Patrimônio Líquido
                ContaContabil(codigo="2.3", nome="PATRIMÔNIO LÍQUIDO", nivel=2, tipo="Sintética", natureza="Credora", grupo="Patrimônio Líquido"),
                ContaContabil(codigo="2.3.1", nome="Capital Social", nivel=3, tipo="Analítica", natureza="Credora", grupo="Patrimônio Líquido"),

                # --- RESULTADO (DRE) ---
                # Receitas
                ContaContabil(codigo="3", nome="RECEITAS", nivel=1, tipo="Sintética", natureza="Credora", grupo="Resultado"),
                ContaContabil(codigo="3.1", nome="Venda de Mercadorias", nivel=3, tipo="Analítica", natureza="Credora", grupo="Resultado"),
                ContaContabil(codigo="3.2", nome="Receitas Financeiras", nivel=3, tipo="Analítica", natureza="Credora", grupo="Resultado"),

                # Custos e Despesas
                ContaContabil(codigo="4", nome="CUSTOS E DESPESAS", nivel=1, tipo="Sintética", natureza="Devedora", grupo="Resultado"),
                ContaContabil(codigo="4.1", nome="CMV (Custo Mercadoria Vendida)", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Resultado"),
                ContaContabil(codigo="4.2", nome="Despesas Administrativas", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Resultado"),
                ContaContabil(codigo="4.3", nome="Despesas com Pessoal", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Resultado"),
                ContaContabil(codigo="4.4", nome="Despesas Tributárias", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Resultado"),
                ContaContabil(codigo="4.5", nome="Despesas com Provisões", nivel=3, tipo="Analítica", natureza="Devedora", grupo="Resultado"),
            ]
            for conta in contas_iniciais:
                session.add(conta)
            session.commit()
            print("Plano de Contas inserido com sucesso!")