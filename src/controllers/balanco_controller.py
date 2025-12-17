from sqlmodel import select
from src.models.lancamento_model import Lancamento
from src.models.account_model import ContaContabil
from src.controllers.dre_controller import gerar_relatorio_dre

def calcular_saldo_grupo(session, codigo_base, natureza):
    """Soma o saldo de todas as contas que começam com o código base (ex: '1.1')"""
    # Busca contas analíticas desse grupo
    contas = session.exec(select(ContaContabil).where(ContaContabil.tipo == "Analítica")).all()
    contas_grupo = [c for c in contas if c.codigo.startswith(codigo_base)]
    
    # Busca lançamentos
    lancamentos = session.exec(select(Lancamento)).all()
    
    saldo_total = 0.0
    
    for conta in contas_grupo:
        deb = sum(l.valor for l in lancamentos if l.conta_debito.startswith(conta.codigo))
        cred = sum(l.valor for l in lancamentos if l.conta_credito.startswith(conta.codigo))
        
        if natureza == "Devedora":
            saldo_total += (deb - cred)
        else:
            saldo_total += (cred - deb)
            
    return saldo_total

def gerar_dados_balanco(session):
    # 1. Calcular Saldo dos Grandes Grupos
    ativo_circulante = calcular_saldo_grupo(session, "1.1", "Devedora")
    ativo_nao_circulante = calcular_saldo_grupo(session, "1.2", "Devedora")
    
    passivo_circulante = calcular_saldo_grupo(session, "2.1", "Credora")
    passivo_nao_circulante = calcular_saldo_grupo(session, "2.2", "Credora")
    patrimonio_liquido = calcular_saldo_grupo(session, "2.3", "Credora")
    
    # 2. Buscar o Resultado do Exercício (Lucro/Prejuízo) da DRE
    # Isso é ESSENCIAL para o balanço bater
    _, resultado_exercicio = gerar_relatorio_dre(session)
    
    # Adiciona o lucro ao PL
    total_pl = patrimonio_liquido + resultado_exercicio
    
    # 3. Totais Gerais
    total_ativo = ativo_circulante + ativo_nao_circulante
    total_passivo_pl = passivo_circulante + passivo_nao_circulante + total_pl
    
    # 4. Estruturar para exibição
    dados_ativo = [
        {"Grupo": "Ativo Circulante", "Valor": ativo_circulante},
        {"Grupo": "Ativo Não Circulante", "Valor": ativo_nao_circulante},
        {"Grupo": "TOTAL ATIVO", "Valor": total_ativo, "Destaque": True}
    ]
    
    dados_passivo = [
        {"Grupo": "Passivo Circulante", "Valor": passivo_circulante},
        {"Grupo": "Passivo Não Circulante", "Valor": passivo_nao_circulante},
        {"Grupo": "Patrimônio Líquido (Capital + Reservas)", "Valor": patrimonio_liquido},
        {"Grupo": "Lucro/Prejuízo Acumulado (da DRE)", "Valor": resultado_exercicio}, # Linha mágica
        {"Grupo": "TOTAL PASSIVO + PL", "Valor": total_passivo_pl, "Destaque": True}
    ]
    
    return dados_ativo, dados_passivo, total_ativo, total_passivo_pl