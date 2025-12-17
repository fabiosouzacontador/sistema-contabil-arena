from sqlmodel import select
from src.models.account_model import ContaContabil
from src.models.lancamento_model import Lancamento

def obter_dados_razonetes(session):
    """
    Prepara os dados para desenhar os razonetes.
    Retorna uma lista de dicionários, onde cada item é uma conta com seus movimentos.
    """
    # 1. Buscar contas analíticas
    contas = session.exec(select(ContaContabil).where(ContaContabil.tipo == "Analítica")).all()
    
    # 2. Buscar todos os lançamentos
    lancamentos = session.exec(select(Lancamento)).all()
    
    razonetes = []
    
    for conta in contas:
        # Filtra movimentos dessa conta
        debitos = [l.valor for l in lancamentos if l.conta_debito.startswith(conta.codigo)]
        creditos = [l.valor for l in lancamentos if l.conta_credito.startswith(conta.codigo)]
        
        # Se a conta não teve movimento, ignora para não poluir a tela
        if not debitos and not creditos:
            continue
            
        total_d = sum(debitos)
        total_c = sum(creditos)
        
        # Calcula saldo final
        saldo = 0.0
        natureza_saldo = ""
        
        if conta.natureza == "Devedora":
            saldo = total_d - total_c
            natureza_saldo = "D" # Saldo Devedor
        else:
            saldo = total_c - total_d
            natureza_saldo = "C" # Saldo Credor
            
        razonetes.append({
            "codigo": conta.codigo,
            "nome": conta.nome,
            "natureza": conta.natureza,
            "mov_debitos": debitos,
            "mov_creditos": creditos,
            "total_d": total_d,
            "total_c": total_c,
            "saldo_final": saldo,
            "tipo_saldo": natureza_saldo
        })
        
    return razonetes