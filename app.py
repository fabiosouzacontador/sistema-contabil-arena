import streamlit as st
import pandas as pd
from datetime import date
from sqlmodel import select, desc
from src.database import create_db_and_tables, populate_initial_data, get_session, salvar_lancamento, limpar_todos_lancamentos
from src.models.account_model import ContaContabil
from src.models.lancamento_model import Lancamento
from src.controllers.balancete_controller import gerar_balancete
from src.controllers.dre_controller import gerar_relatorio_dre
from src.controllers.balanco_controller import gerar_dados_balanco
from src.controllers.razonete_controller import obter_dados_razonetes

# --- Configuração Inicial ---
st.set_page_config(page_title="Sistema Contábil", layout="wide")
create_db_and_tables()
populate_initial_data()

# CSS Visual (Apenas para os Razonetes na tela)
st.markdown("""
<style>
    .razonete-container {
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 10px;
        background-color: #f9f9f9;
        margin-bottom: 20px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .razonete-header {
        text-align: center;
        font-weight: bold;
        border-bottom: 2px solid #333;
        padding-bottom: 5px;
        margin-bottom: 5px;
        color: #333;
        font-size: 1.1em;
    }
    .razonete-body {
        display: flex;
        min-height: 100px;
    }
    .col-debito {
        width: 50%;
        border-right: 2px solid #333;
        text-align: right;
        padding-right: 10px;
        color: #d63031;
    }
    .col-credito {
        width: 50%;
        text-align: left;
        padding-left: 10px;
        color: #0984e3;
    }
    .razonete-footer {
        border-top: 1px solid #aaa;
        margin-top: 5px;
        padding-top: 5px;
        display: flex;
        font-weight: bold;
        font-size: 0.9em;
    }
    .saldo-row {
        display: flex; 
        margin-top: 5px; 
        border-top: 2px solid #333; 
        padding-top: 2px;
    }
    .saldo-final {
        background-color: #e17055;
        color: white;
        padding: 2px 6px;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# TÍTULO PRINCIPAL
st.title("📊 Sistema de Gestão Contábil 🚀")

# --- Menu Lateral ---
menu = st.sidebar.radio(
    "Navegação", 
    ["Plano de Contas", "Novo Lançamento", "Diário (Extrato)", "Razonetes (T)", "Balancete", "DRE (Resultado)", "Balanço Patrimonial", "Configurações"]
)

session = get_session()

# --- Funções Auxiliares ---
def carregar_contas_analiticas():
    statement = select(ContaContabil).where(ContaContabil.tipo == "Analítica")
    results = session.exec(statement).all()
    return [f"{c.codigo} - {c.nome}" for c in results]

# --- LÓGICA DAS TELAS ---

if menu == "Plano de Contas":
    st.header("Plano de Contas")
    statement = select(ContaContabil).order_by(ContaContabil.codigo)
    resultados = session.exec(statement).all()
    if resultados:
        df = pd.DataFrame([c.model_dump() for c in resultados])
        st.dataframe(df, hide_index=True, use_container_width=True)

elif menu == "Novo Lançamento":
    st.header("📝 Escrituração Contábil")
    
    col1, col2 = st.columns(2)
    with col1:
        data_op = st.date_input("Data", value=date.today())
        valor = st.number_input("Valor (R$)", min_value=0.01, step=10.00)
    with col2:
        historico = st.text_input("Histórico (Descrição)", placeholder="Ex: Provisão de férias")
    
    st.divider()
    lista_contas = carregar_contas_analiticas()
    col_deb, col_cred = st.columns(2)
    with col_deb:
        st.subheader("🔴 Débito (Aplicação)")
        conta_debito = st.selectbox("Conta devedora", lista_contas, index=None, placeholder="Selecione...")
    with col_cred:
        st.subheader("🟢 Crédito (Origem)")
        conta_credito = st.selectbox("Conta credora", lista_contas, index=None, placeholder="Selecione...")
        
    if st.button("💾 Salvar Lançamento", type="primary"):
        if not conta_debito or not conta_credito:
            st.error("Selecione as contas de débito e crédito.")
        elif conta_debito == conta_credito:
            st.error("As contas não podem ser iguais.")
        elif valor <= 0:
            st.error("O valor deve ser maior que zero.")
        else:
            cod_deb = conta_debito.split(" - ")[0]
            cod_cred = conta_credito.split(" - ")[0]
            novo_lancamento = Lancamento(
                data_lancamento=data_op, historico=historico, valor=valor,
                conta_debito=cod_deb, conta_credito=cod_cred
            )
            salvar_lancamento(novo_lancamento)
            st.success("Lançamento registrado com sucesso!")

elif menu == "Diário (Extrato)":
    st.header("📖 Livro Diário")
    statement = select(Lancamento).order_by(desc(Lancamento.data_lancamento), desc(Lancamento.id))
    resultados = session.exec(statement).all()
    if results := [l.model_dump() for l in resultados]:
        df = pd.DataFrame(results)
        st.dataframe(df, hide_index=True, use_container_width=True,
            column_config={"valor": st.column_config.NumberColumn("Valor", format="R$ %.2f")}
        )
    else:
        st.info("Nenhum lançamento registrado ainda.")

elif menu == "Razonetes (T)":
    st.header("🗂️ Razonetes em T")
    st.markdown("Visualização gráfica dos débitos e créditos por conta.")
    dados_razonetes = obter_dados_razonetes(session)
    if not dados_razonetes:
        st.info("Não há lançamentos para exibir nos razonetes.")
    else:
        cols = st.columns(3)
        for i, conta in enumerate(dados_razonetes):
            with cols[i % 3]:
                html_debitos = "".join([f"<div>{v:,.2f}</div>" for v in conta['mov_debitos']])
                html_creditos = "".join([f"<div>{v:,.2f}</div>" for v in conta['mov_creditos']])
                saldo_deb_html = f"R$ {conta['saldo_final']:,.2f}" if conta['tipo_saldo'] == "D" else ""
                saldo_cred_html = f"R$ {conta['saldo_final']:,.2f}" if conta['tipo_saldo'] == "C" else ""
                tot_d_str = f"Total: {conta['total_d']:,.2f}" if conta['total_d'] > 0 else ""
                tot_c_str = f"Total: {conta['total_c']:,.2f}" if conta['total_c'] > 0 else ""

                html_card = f"""
<div class="razonete-container">
    <div class="razonete-header">{conta['nome']}</div>
    <div class="razonete-body">
        <div class="col-debito">{html_debitos}</div>
        <div class="col-credito">{html_creditos}</div>
    </div>
    <div class="razonete-footer">
        <div style="width:50%; text-align:right; padding-right:10px; color:#d63031;">{tot_d_str}</div>
        <div style="width:50%; text-align:left; padding-left:10px; color:#0984e3;">{tot_c_str}</div>
    </div>
    <div class="saldo-row">
        <div style="width:50%; text-align:right; padding-right:10px; font-weight:bold;">{saldo_deb_html}</div>
        <div style="width:50%; text-align:left; padding-left:10px; font-weight:bold;">{saldo_cred_html}</div>
    </div>
</div>
"""
                st.markdown(html_card, unsafe_allow_html=True)

elif menu == "Balancete":
    st.header("⚖️ Balancete de Verificação")
    df_balancete, tot_deb, tot_cred = gerar_balancete(session)
    if not df_balancete.empty:
        st.dataframe(df_balancete, hide_index=True, use_container_width=True,
            column_config={
                "Total Débitos": st.column_config.NumberColumn(format="R$ %.2f"),
                "Total Créditos": st.column_config.NumberColumn(format="R$ %.2f"),
                "Saldo Atual": st.column_config.NumberColumn(format="R$ %.2f"),
            }
        )
        st.divider()
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Débitos", f"R$ {tot_deb:,.2f}")
        col2.metric("Total Créditos", f"R$ {tot_cred:,.2f}")
        diferenca = round(tot_deb - tot_cred, 2)
        if diferenca == 0:
            col3.success("✅ Contabilidade Batendo (D=C)")
        else:
            col3.error(f"⚠️ Diferença: R$ {diferenca}")
    else:
        st.info("Sem dados.")

elif menu == "DRE (Resultado)":
    st.header("📉 Demonstração do Resultado (DRE)")
    dados_dre, lucro_liquido = gerar_relatorio_dre(session)
    cor_resultado = "normal" if lucro_liquido >= 0 else "off"
    st.metric(label="Resultado Líquido do Período", value=f"R$ {lucro_liquido:,.2f}", delta_color=cor_resultado)
    st.divider()
    for linha in dados_dre:
        col_desc, col_valor = st.columns([3, 1])
        if linha["Destaque"]:
            col_desc.markdown(f"**{linha['Descrição']}**")
            col_valor.markdown(f"**R$ {linha['Valor']:,.2f}**")
        else:
            col_desc.write(linha['Descrição'])
            col_valor.write(f"R$ {linha['Valor']:,.2f}")
        st.markdown("---")

elif menu == "Balanço Patrimonial":
    st.header("🏛️ Balanço Patrimonial")
    lista_ativo, lista_passivo, tot_ativo, tot_passivo = gerar_dados_balanco(session)
    col_esq, col_dir = st.columns(2)
    with col_esq:
        st.subheader("ATIVO (Bens e Direitos)")
        for item in lista_ativo:
            c1, c2 = st.columns([2,1])
            if item.get("Destaque"):
                c1.markdown(f"**{item['Grupo']}**")
                c2.markdown(f"**R$ {item['Valor']:,.2f}**")
            else:
                c1.write(f"{item['Grupo']}")
                c2.write(f"R$ {item['Valor']:,.2f}")
            st.divider()
    with col_dir:
        st.subheader("PASSIVO + PL (Obrigações)")
        for item in lista_passivo:
            c1, c2 = st.columns([2,1])
            if item.get("Destaque"):
                c1.markdown(f"**{item['Grupo']}**")
                c2.markdown(f"**R$ {item['Valor']:,.2f}**")
            else:
                c1.write(f"{item['Grupo']}")
                c2.write(f"R$ {item['Valor']:,.2f}")
            st.divider()
    st.subheader("Conferência")
    diferenca = round(tot_ativo - tot_passivo, 2)
    if diferenca == 0:
        st.success(f"✅ O Balanço fechou! Ativo ({tot_ativo:,.2f}) = Passivo ({tot_passivo:,.2f})")
    else:
        st.error(f"⚠️ O Balanço não fechou. Diferença: R$ {diferenca:,.2f}")

elif menu == "Configurações":
    st.header("⚙️ Configurações do Sistema")
    st.warning("⚠️ Zona de Perigo")
    st.markdown("Aqui você pode apagar todos os lançamentos para reiniciar a contabilidade do zero.")
    confirmacao = st.checkbox("Eu entendo que esta ação é irreversível e apagará todos os lançamentos.")
    if st.button("🗑️ Apagar Todos os Lançamentos", type="secondary", disabled=not confirmacao):
        limpar_todos_lancamentos()
        st.success("Todos os lançamentos foram apagados com sucesso! O sistema está limpo.")
        st.balloons()