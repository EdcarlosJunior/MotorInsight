import sqlite3
import os

def generalizar_banco():
    # Caminho absoluto para evitar arquivos na raiz
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(base_dir, 'data', 'motorinsight.db')
    
    if not os.path.exists(db_path):
        print(f"❌ Erro: Banco de dados não encontrado em {db_path}")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"🛠️  Generalizando tabelas em: {db_path}")

    # 1. Mapeamento de Generalização (De -> Para)
    migracoes = {
        'referencia_fipe': 'fipe',
        'logs_scraping': 'origem',
        'anuncios_veiculos': 'veiculos'
    }

    for antiga, nova in migracoes.items():
        try:
            # Tenta renomear a tabela diretamente
            cursor.execute(f"ALTER TABLE {antiga} RENAME TO {nova}")
            print(f"✅ Tabela '{antiga}' -> '{nova}' (Renomeada)")
        except sqlite3.OperationalError:
            try:
                # Se a 'nova' já existir, movemos apenas os dados que não forem duplicados
                cursor.execute(f"INSERT OR IGNORE INTO {nova} SELECT * FROM {antiga}")
                cursor.execute(f"DROP TABLE {antiga}")
                print(f"✅ Dados de '{antiga}' movidos para '{nova}' e tabela antiga removida.")
            except:
                print(f"ℹ️  '{antiga}' já foi processada ou não existe.")

    # 2. Remoção de tabelas redundantes ou desnecessárias
    tabelas_para_remover = ['leads_usuarios', 'catalogo', 'logs_scraping']
    for tabela in tabelas_para_remover:
        try:
            cursor.execute(f"DROP TABLE {tabela}")
            print(f"🗑️  Tabela '{tabela}' removida.")
        except:
            pass

    conn.commit()
    conn.close()
    print("✨ Banco de dados padronizado: veiculos, fipe e origem.")

if __name__ == "__main__":
    generalizar_banco()