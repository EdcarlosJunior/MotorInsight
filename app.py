import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import os

# --- 1. IMPORTS DOS SCRAPERS ---
try:
    # Ajustado para o nome exato da função no teu scraperOlxV2.py
    from scrapers.scraperOlxV2 import iniciar_extracao_v2
except ImportError as e:
    st.error(f"Erro ao importar o scraper: {e}")
    def iniciar_extracao_v2(): return False

# --- 2. CONFIGURAÇÃO DA PÁGINA ---
# Nota: usei apenas uma chamada para evitar avisos do Streamlit
st.set_page_config(page_title="MotorInsight V2 - Dashboard", layout="wide")

# --- 3. FUNÇÕES DE APOIO ---
def carregar_dados():
    """Lê o banco de dados e trata as colunas para evitar erros de exibição."""
    caminho_db = 'data/motorinsight_v2.db'
    
    if not os.path.exists(caminho_db):
        return pd.DataFrame()

    try:
        conn = sqlite3.connect(caminho_db)
        df = pd.read_sql("SELECT * FROM veiculos", conn)
        conn.close()

        # --- SOLUÇÃO PARA O ERRO PYARROW (N/A) ---
        # Convertemos colunas que podem ter 'N/A' em strings para o Streamlit não travar
        colunas_problema = ['ano', 'km', 'preco', 'modelo', 'marca']
        for col in colunas_problema:
            if col in df.columns:
                df[col] = df[col].astype(str)
        
        return df
    except Exception as e:
        st.error(f"Erro ao ler banco: {e}")
        return pd.DataFrame()

# --- 4. INTERFACE PRINCIPAL ---
st.title("🚗 MotorInsight V2")
st.markdown("Inteligência de Mercado Automotivo")

# --- 5. BARRA LATERAL (PAINEL DE CONTROLE) ---
st.sidebar.header("⚙️ Painel de Controle")

if st.sidebar.button("🚀 Iniciar Nova Captura V2"):
    with st.spinner("O robô está a navegar na OLX..."):
        # Chama a função correta do teu ficheiro scraperOlxV2.py
        sucesso = iniciar_extracao_v2()
        if sucesso:
            st.sidebar.success("Captura concluída!")
            st.rerun()
        else:
            st.sidebar.error("Erro na extração. Verifica o terminal.")

# --- 6. PROCESSAMENTO E FILTROS ---
df = carregar_dados()

if not df.empty:
    st.sidebar.markdown("---")
    st.sidebar.header("🔍 Filtros")
    
    marcas = sorted(df['marca'].unique())
    selecao = st.sidebar.multiselect("Marcas:", marcas, default=marcas)
    
    df_filtrado = df[df['marca'].isin(selecao)]

    # --- 7. MÉTRICAS (COM TRATAMENTO NUMÉRICO) ---
    # Convertemos para cálculo apenas no momento de exibir a métrica
    precos = pd.to_numeric(df_filtrado['preco'], errors='coerce').fillna(0)
    # Removemos pontos e o sufixo 'km' antes de converter
    kms = pd.to_numeric(df_filtrado['km'].str.replace('.', '').str.replace(' km', ''), errors='coerce').fillna(0)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total de Anúncios", len(df_filtrado))
    c2.metric("Preço Médio", f"R$ {precos.mean():,.2f}")
    c3.metric("Quilometragem Média", f"{kms.mean():,.0f} km")

    # --- 8. GRÁFICOS (AJUSTADO PARA 'STRETCH') ---
    st.subheader("📊 Análise de Preço vs. Quilometragem")
    
    # Criamos colunas numéricas temporárias para o gráfico não bugar
    df_grafico = df_filtrado.copy()
    df_grafico['preco_num'] = precos
    df_grafico['km_num'] = kms

    fig = px.scatter(
        df_grafico, x="km_num", y="preco_num", color="modelo",
        hover_data=['versao', 'ano', 'combustivel'],
        labels={"km_num": "Quilometragem", "preco_num": "Preço (R$)"}
    )
    # width='stretch' substitui o antigo use_container_width
    st.plotly_chart(fig, width='stretch')

    # --- 9. TABELA DE DADOS ---
    st.subheader("📋 Tabela de Dados Extraídos")
    st.dataframe(df_filtrado, width='stretch')

else:
    st.warning("⚠️ O banco de dados está vazio. Clica no botão acima para capturar dados.")