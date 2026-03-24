🚀 MotorInsight - Engenharia de Dados Automotivos (V2.5)
Este projeto é um protótipo de estudo focado na coleta, estruturação e análise de dados do mercado automobilístico brasileiro. A versão atual evoluiu para uma extração técnica de precisão com inteligência para normalização de dados, monitoramento temporal e gerenciamento dinâmico de filas por volume de anúncios.

📂 Arquitetura de Descoberta e Alimentação
O sistema de coleta é dividido em etapas modulares para garantir escalabilidade e organização:

1. discovery_provider.py (O Provedor de Fontes)
Atua como o "mapa" do projeto, centralizando as regras de busca (Estado, categoria e termos específicos).

2. gerar_lista.py (O Batedor de Metas)
Este script foi atualizado para uma lógica de acumulação por volume.

Controle por Quantidade: Em vez de navegar por páginas fixas, o robô agora obedece a uma meta de anúncios definida no front-end. Ele navega por quantas páginas forem necessárias até atingir o número exato de novos links solicitados.

Rastreamento Temporal: Cada link é salvo no arquivo lista_anuncios.txt acompanhado do carimbo de data e hora da descoberta (link,dd/mm/aaaa hh:mm), permitindo auditoria da "idade" da fila.

3. scraper_extractor.py (O Extrator de Precisão)
O coração técnico do projeto, responsável por acessar cada anúncio individualmente.

Extração por Âncoras: Utiliza lógica de "Pai" (parent::div) para capturar 16 metadados técnicos, garantindo resiliência contra mudanças de layout.

Zeladoria de Fila: Remove links do arquivo .txt após o processamento ou caso o anúncio seja detectado como expirado ("Ops!").

📊 Dashboard Inteligente (Streamlit)
A interface evoluiu para um sistema de Três Abas que separa a análise estratégica da operação técnica:

📈 Análise Visual: Gráficos dinâmicos de dispersão (Preço vs KM), Market Share por Marca e Tendência de Preço por Ano.

📋 Dados Brutos: Tabela completa dos veículos já estruturados no banco de dados SQLite.

🔗 Fila de Anúncios (Nova): Uma visão em tempo real da "cozinha" do projeto. Exibe os links capturados pelo batedor que ainda aguardam processamento, mostrando exatamente quando cada um foi descoberto.

🧠 Inteligência de Dados: Normalização por Subtração
Implementamos uma lógica de Triangulação e Subtração para limpar inconsistências:

Identificação: Localiza o modelo real através do Título do Anúncio.

Filtragem: Cruza informações com o dicionário de detalhes técnicos.

Subtração Dinâmica: Remove termos redundantes (Ano, Motor, Câmbio) para isolar a Versão exata do veículo.

🛠️ Tecnologias Utilizadas
Linguagem: Python 3.12

Dashboard: Streamlit (Interface em abas e controle por chaves únicas)

Automação: Selenium & Undetected-Chromedriver

Dados: SQLite3, Pandas & Expressões Regulares (Regex)

🎲 Resumo do Ciclo de Vida do Dado
Front-end: O usuário define a meta de anúncios (ex: 50 links).

gerar_lista: O robô busca até bater a meta e salva com o timestamp.

app.py: Exibe a fila na aba dedicada para validação.

scraper_extractor: Transforma links em dados no SQL e limpa a fila.

⚖️ Nota Ética e Jurídica
Este protótipo respeita boas práticas de automação, utilizando delays aleatórios que simulam a navegação humana e foca exclusivamente em dados públicos para fins de estudo técnico.