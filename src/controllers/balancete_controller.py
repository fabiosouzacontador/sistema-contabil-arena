import pandas as pd
from sqlmodel import select
from src.models.account_model import ContaContabil
from src.models.lancamento_model import Lancamento

def gerar_balancete(session):
    """
    Gera um DataFrame com o saldo de todas as contas ANALÍTICAS.
    Lógica:
    - Ativo/Despesa (Natureza Devedora): Saldo = Débitos - Créditos
    - Passivo/Receita (Natureza Credora): Saldo = Créditos - Débitos
    """
    # 1. Buscar todas as contas analíticas (que recebem lançamentos)
    statement_contas = select(ContaContabil).where(ContaContabil.tipo == "Analítica")
    contas = session.exec(statement_contas).all()
    
    # 2. Buscar todos os lançamentos
    lancamentos = session.exec(select(Lancamento)).all()
    
    dados_balancete = []
    
    total_debito_geral = 0.0
    total_credito_geral = 0.0

    for conta in contas:
        # Soma todos os débitos feitos nesta conta
        soma_debito = sum(l.valor for l in lancamentos if l.conta_debito.startswith(conta.codigo))
        
        # Soma todos os créditos feitos nesta conta
        soma_credito = sum(l.valor for l in lancamentos if l.conta_credito.startswith(conta.codigo))
        
        # Se a conta não teve movimento, pulamos (ou mostramos zerado, opcional)
        if soma_debito == 0 and soma_credito == 0:
            continue
            
        # Cálculo do Saldo
        if conta.natureza == "Devedora":
            saldo_final = soma_debito - soma_credito
        else: # Credora
            saldo_final = soma_credito - soma_debito
            
        dados_balancete.append({
            "Código": conta.codigo,
            "Conta": conta.nome,
            "Natureza": conta.natureza,
            "Total Débitos": soma_debito,
            "Total Créditos": soma_credito,
            "Saldo Atual": saldo_final
        })

        total_debito_geral += soma_debito
        total_credito_geral += soma_credito

    # Cria o DataFrame
    df = pd.DataFrame(dados_balancete)
    
    return df, total_debito_geral, total_credito_geral