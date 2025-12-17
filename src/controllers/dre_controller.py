from sqlmodel import select
from src.models.account_model import ContaContabil
from src.models.lancamento_model import Lancamento

def calcular_saldo_conta(session, codigo_conta, natureza):
    """Função auxiliar para somar lançamentos de uma conta específica"""
    lancamentos = session.exec(select(Lancamento)).all()
    
    soma_debito = sum(l.valor for l in lancamentos if l.conta_debito.startswith(codigo_conta))
    soma_credito = sum(l.valor for l in lancamentos if l.conta_credito.startswith(codigo_conta))
    
    if natureza == "Credora":
        return soma_credito - soma_debito
    else: # Devedora
        return soma_debito - soma_credito

def gerar_relatorio_dre(session):
    # 1. Calcular Totais por Grupo
    # Receitas (Grupo 3 - Credora)
    receita_bruta = calcular_saldo_conta(session, "3", "Credora")
    
    # Custos (Grupo 4.1 - Devedora)
    custos = calcular_saldo_conta(session, "4.1", "Devedora")
    
    # Despesas (Grupo 4.2 - Devedora)
    despesas = calcular_saldo_conta(session, "4.2", "Devedora")
    
    # 2. Calcular Resultados Intermediários
    lucro_bruto = receita_bruta - custos
    resultado_liquido = lucro_bruto - despesas
    
    # 3. Montar estrutura para exibição
    linhas_dre = [
        {"Descrição": "1. RECEITA OPERACIONAL BRUTA", "Valor": receita_bruta, "Destaque": True},
        {"Descrição": "(-) Custos (CMV/CSP)", "Valor": -custos, "Destaque": False}, # Negativo visualmente
        {"Descrição": "= LUCRO BRUTO", "Valor": lucro_bruto, "Destaque": True},
        {"Descrição": "(-) Despesas Operacionais", "Valor": -despesas, "Destaque": False},
        {"Descrição": "= RESULTADO LÍQUIDO DO EXERCÍCIO", "Valor": resultado_liquido, "Destaque": True},
    ]
    
    return linhas_dre, resultado_liquido