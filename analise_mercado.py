import sqlite3
import pandas as pd

def gerar_relatorio_gol():
    # 1. Conecta ao banco
    conn = sqlite3.connect('data/motorinsight.db')
    
    # 2. Carrega os dados para o Pandas (o 'Excel' do Python)
    query = "SELECT * FROM anuncios_veiculos WHERE modelo = 'Gol'"
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("❌ Nenhum dado encontrado no banco. Rode o scraper primeiro!")
        return

    # 3. Cálculos de Inteligência
    preco_medio = df['preco_anuncio'].mean()
    preco_min = df['preco_anuncio'].min()
    preco_max = df['preco_anuncio'].max()
    total_anuncios = len(df)

    # 4. Exibição do Relatório MotorInsight
    print("-" * 30)
    print("📊 RELATÓRIO MOTORINSIGHT: VW GOL")
    print("-" * 30)
    print(f"Total de anúncios analisados: {total_anuncios}")
    print(f"Preço Médio: R$ {preco_medio:,.2f}")
    print(f"Oportunidade (Mais barato): R$ {preco_min:,.2f}")
    print(f"Topo de Mercado (Mais caro): R$ {preco_max:,.2f}")
    print("-" * 30)

    conn.close()

if __name__ == "__main__":
    gerar_relatorio_gol()