🚀 MotorInsight - Engenharia de Dados Automotivos (V2)
Este projeto é um protótipo de estudo focado na coleta, estruturação e análise de dados do mercado automobilístico brasileiro. A versão atual (V2) evoluiu para uma extração técnica de precisão com inteligência para normalização de dados.
+3

🛠️ Evolução Tecnológica
Versão 1.0: Mapeamento de Links

Foco: Coleta massiva de URLs de anúncios para descoberta (discovery).


Saída: Geração de base primária de links.

Versão 2.0: Extração de Precisão e Inteligência (Atual)

Navegação Profunda: Acesso individual a cada anúncio para extração de metadados técnicos.


Persistência Estruturada: Implementação de banco de dados SQLite3 para histórico e consultas complexas.
+3


Resiliência de Interface: Rotinas automáticas para fechar banners, aceitar cookies e contornar bloqueios.

🧠 Inteligência de Dados: O Desafio da Normalização
O maior avanço da V2 foi o tratamento da inconsistência de dados inseridos manualmente por usuários. Implementamos uma lógica de Triangulação e Subtração para limpar o campo "Modelo".

Problemas Resolvidos:

Ruído de Preenchimento: Usuários costumam repetir a marca ou inserir termos genéricos (ex: "Completo", "Flex") no campo de modelo.
+4


Redundância Técnica: O campo modelo frequentemente continha o ano, potência e câmbio, dados que já possuíam colunas próprias no banco.

Solução Implementada:
Desenvolvemos uma função de Subtração Dinâmica que:

Identifica o modelo real através do Título do Anúncio (fonte mais confiável).

Cruza as informações com o dicionário de detalhes técnicos.
+1

Subtrai termos redundantes (Ano, Motor, Câmbio) para isolar a Versão exata do veículo.
+1

📂 Estrutura do Projeto

/scrapers: Scripts de automação (V1 e V2).


/data: Banco de dados motorinsight_v2.db.


lista_anuncios_identificados.txt: Base de links gerada pela V1.

🛠️ Tecnologias Utilizadas

Linguagem: Python 3.12+.
+2


Automação: Selenium & Undetected-Chromedriver.
+2


Dados: SQLite3 & Expressões Regulares (Regex).
+2

⚖️ Nota Ética e Jurídica
Este protótipo respeita boas práticas de automação, utilizando delays que simulam a navegação humana e foca exclusivamente em dados públicos para fins de estudo técnico.