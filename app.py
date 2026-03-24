import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import os
import time
import sys
import subprocess

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="MotorInsight V2 - Inteligência Automotiva",
    page_icon="🚗",
    layout="wide"
)

# --- 2. CAMINHOS E IMPORTAÇÃO ---
CAMINHO_DB = 'data/motorinsight_v2.db'

# Tentativa de importar a função do extrator
try:
    from scrapers.scraper_extractor import iniciar_extracao
except ImportError:
    st.error("⚠️ Erro: Não foi possível encontrar o arquivo 'scrapers/scraper_extractor.py'.")
    def iniciar_extracao(): 
        st.error("Função de extração não disponível.")
        return False

# --- 3. FUNÇÕES DE DADOS ---
def carregar_dados():
    """Conecta ao banco e carrega os dados para o Dashboard"""
    if not os.path.exists(CAMINHO_DB):
        return pd.DataFrame()

    try:
        conn = sqlite3.connect(CAMINHO_DB)
        df = pd.read_sql("SELECT * FROM veiculos ORDER BY data_coleta DESC", conn)
        conn.close()

        if not df.empty:
            # Garante que preços e KM sejam números para os cálculos
            df['preco'] = pd.to_numeric(df['preco'], errors='coerce')
            df['km_num'] = pd.to_numeric(df['km'], errors='coerce')
            return df
    except Exception as e:
        st.error(f"Erro ao carrerar banco: {e}")
    
    return pd.DataFrame()

# --- 4. INTERFACE LATERAL (CONTROLES) ---
st.sidebar.title("🛠️ Painel de Controle")

# SEÇÃO: COLETA DE LINKS (BATEDOR)
st.sidebar.subheader("🕷️ 1. Varredura de Links")
qtd_anuncios = st.sidebar.slider("Quantidade de anúncios para coletar:", 0,20)

if st.sidebar.button("🔍 Iniciar Varredura"):
    with st.spinner(f"O batedor está lendo {qtd_anuncios} anúncios..."):
        try:
            # Caminho para o script batedor
            caminho_gerador = os.path.join("scrapers", "gerar_lista.py")
            
            # Executa o processo via subprocess para segurança e isolamento
            resultado = subprocess.run(
                [sys.executable, caminho_gerador, str(qtd_anuncios)],
                capture_output=True,
                text=True
            )
            
            if resultado.returncode == 0:
                st.sidebar.success(f"Sucesso! Fila de links atualizada.")
                st.toast(f"Varredura de {qtd_anuncios} anúncios concluída!")
            else:
                st.sidebar.error("Erro no batedor. Verifique o terminal.")
        except Exception as e:
            st.sidebar.error(f"Falha ao iniciar script: {e}")

st.sidebar.markdown("---")

# SEÇÃO: PROCESSAMENTO (EXTRATOR V2)
st.sidebar.subheader("🚀 2. Processamento")
if st.sidebar.button("Iniciar Extrator (V2)"):
    with st.spinner("Extraindo dados e limpando lista..."):
        iniciar_extracao()
        st.success("Processamento finalizado!")
        time.sleep(1)
        st.rerun()

# --- 5. CORPO PRINCIPAL (DASHBOARD) ---
st.title("📊 MotorInsight V2")
st.markdown("Análise técnica e extração inteligente de dados automotivos.")

df = carregar_dados()

if df.empty:
    st.info("O banco de dados está vazio. Use a barra lateral para coletar novos anúncios.")
else:
    # Métricas Rápidas
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Veículos", len(df))
    col2.metric("Preço Médio", f"R$ {df['preco'].mean():,.2f}")
    col3.metric("KM Média", f"{int(df['km_num'].mean()):,} km")

    tab1, tab2, tab3 = st.tabs(["📈 Análise Visual", "📋 Dados Brutos", "🔗 Fila de Anúncios"])

    with tab1:
        st.subheader("Dispersão: Preço vs Quilometragem")
        fig = px.scatter(
            df, 
            x="km_num", 
            y="preco", 
            color="marca",
            hover_data=['modelo', 'versao', 'ano', 'cambio'],
            labels={"km_num": "Quilometragem (KM)", "preco": "Preço (R$)"},
            template="plotly_white",
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Volume por Marca")
            fig_pie = px.pie(df, names='marca', hole=0.4)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col_b:
            st.subheader("Média de Preço por Ano")
            df_ano = df.groupby('ano')['preco'].mean().reset_index()
            fig_bar = px.bar(df_ano, x='ano', y='preco', color_discrete_sequence=['#ff4b4b'])
            st.plotly_chart(fig_bar, use_container_width=True)

    with tab2:
        st.subheader("Tabela de Veículos Identificados")
        colunas_exibicao = [
            'titulo', 'preco', 'marca', 'modelo', 'versao', 
            'ano', 'km', 'cambio', 'combustivel', 'data_coleta'
        ]
        st.dataframe(df[colunas_exibicao], use_container_width=True)

    with tab3:
        st.subheader("🔗 Fila de Anúncios com Data de Descoberta")
        
        caminho_txt = os.path.join("scrapers", "lista_anuncios.txt")
        
        if os.path.exists(caminho_txt):
            with open(caminho_txt, "r") as f:
                linhas = f.readlines()
            
            if linhas:
                # Criando dados estruturados para a tabela
                dados_lista = []
                for linha in linhas:
                    if "," in linha:
                        url, data = linha.strip().split(",")
                        dados_lista.append({"URL": url, "Descoberto em": data})
                    else:
                        dados_lista.append({"URL": linha.strip(), "Descoberto em": "Data não registrada"})
                
                df_fila = pd.DataFrame(dados_lista)
                st.dataframe(df_fila, use_container_width=True)
                st.write(f"**Total na fila:** {len(linhas)}")
            else:
                st.success("🎉 Fila vazia.")

    st.sidebar.markdown("---")