import sqlite3
import os

def criar_banco():
    # Cria a pasta 'data' se ela não existir
    if not os.path.exists('data'):
        os.makedirs('data')
    
    # Conecta ao banco de dados (se não existir, ele cria o arquivo)
    conn = sqlite3.connect('data/motorinsight.db')
    cursor = conn.cursor()

    print("Criando tabelas do MotorInsight...")

    # 1. Tabela de Anúncios
    cursor.execute('''
        CREATE TABLE veiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marca TEXT,
            modelo TEXT,
            titulo TEXT,
            preco REAL,
            cor TEXT,
            ano INTEGER,
            km TEXT,
            url TEXT UNIQUE,
            data_coleta DATETIME)
    ''')

    # 2. Tabela de Referência FIPE
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS referencia_fipe (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_fipe TEXT,
            mes_referencia TEXT,
            modelo_fipe TEXT,
            ano_modelo_fipe INTEGER,
            valor_fipe REAL
        )
    ''')

    conn.commit()
    conn.close()
    print("Banco de dados 'motorinsight.db' criado com sucesso na pasta /data!")

if __name__ == "__main__":
    criar_banco()