# LegisData Brasil: Monitoramento Inteligente e Análise de Redes no Poder Legislativo

**LegisData Brasil** é uma plataforma de código aberto projetada para o monitoramento contínuo, transparente e preditivo da atuação parlamentar no Congresso Nacional Brasileiro (Câmara dos Deputados e Senado Federal). Utilizando tecnologias de grafos e métricas estatísticas avançadas, a ferramenta transforma dados públicos abertos em insights acessíveis à sociedade, jornalistas, pesquisadores e órgãos de controle social.

O propósito central da ferramenta é fortalecer a cidadania e o acompanhamento democrático. Por meio da análise relacional de dados já públicos (despesas, fornecedores, frequência legislativa e produção de matérias), o LegisData propõe-se a mapear o ecossistema político sem emitir juízos de valor, garantindo total integridade, isenção e objetividade, pautando-se exclusivamente pelos portais de transparência oficiais do Estado.

---

## 1. Fundamentação Científica: Indicadores de Atenção e Análise em Grafos

No núcleo da inteligência de dados da plataforma, empregam-se algoritmos da Ciência de Redes e de Análise de Dados Exploratória para construir métricas de monitoramento (*Indicadores de Atenção*). Tais indicadores não configuram presunção de irregularidades, mas servem como vetores estatísticos de anomalia ou concentração, facilitando a identificação de padrões de comportamento.

### 1.1 Índices Implementados
*   **Índice de Concentração (Gini/Herfindahl-Hirschman Adaptado):** Analisa a diversidade de fornecedores (empresas e CNPJs) contratados por um parlamentar. Altos índices de concentração (ex. gastos focados em um ou dois CNPJs de forma atípica) acionam um indicador estatístico.
*   **Taxa de Assiduidade e Engajamento:** Mapeamento da proporção entre sessões realizadas e o comparecimento documentado.
*   **Detecção de Anomalias em Despesas (Z-Score):** O sistema isola categorias (como *Divulgação da Atividade Parlamentar* ou *Combustíveis*) e avalia transações individuais. Quando uma despesa apresenta um Desvio Padrão significativamente distante da média daquele parlamentar ou da casa legislativa, um *Alerta* é gerado automaticamente.

### 1.2 Ciência de Redes e Grafos (Neo4j)
A plataforma modela relacionamentos entre Parlamentares, Empresas, Partidos e Estados utilizando **Teoria dos Grafos**. 
*   **PageRank (Centralidade):** Identifica quais políticos ou empresas ocupam as posições mais influentes ou centrais na rede de despesas (ex.: fornecedores que atendem a múltiplos parlamentares de partidos distintos).
*   **Louvain Modularity (Detecção de Comunidades):** Mapeia a formação de grupos ou facções (clusters) com base na contratação compartilhada de fornecedores, revelando conexões indiretas entre agentes políticos além das fronteiras partidárias tradicionais.

---

## 2. Arquitetura Técnica e Modelagem de Dados

O projeto foi construído seguindo um padrão arquitetural robusto e escalável, utilizando separação clara entre as camadas de extração (ETL), persistência relacional, serviços de grafos e interface do usuário.

### 2.1 Stack Tecnológico
*   **Backend:** Python 3.9+, FastAPI, SQLAlchemy (Async), Uvicorn.
*   **Bancos de Dados:** PostgreSQL / SQLite (Persistência Transacional e Séries Temporais), Neo4j (Análise de Grafos), Redis (Cache de alta performance).
*   **Frontend:** React (Next.js 14, App Router), TailwindCSS, TanStack Query, Cytoscape.js (Visualização de Redes).
*   **Integrações:** API da Câmara dos Deputados, API do Senado Federal, BrasilAPI (Validação de CNPJs e QSA).

### 2.2 Modelagem Relacional e Sincronização Analítica
O ecossistema é alimentado de forma contínua e as entidades não operam em silos. A arquitetura de dados processa as seguintes entidades principais:
*   **Politician (Parlamentar):** Dados demográficos, mandato, partido, estado e patrimônio declarado.
*   **Expense (Despesas - CEAP):** Registro atômico de gastos, vinculando um Parlamentar a um fornecedor/CNPJ.
*   **Company (Empresa/Fornecedor):** Quando uma despesa é ingerida, o sistema intercepta o CNPJ, consulta a BrasilAPI, e constrói o perfil corporativo completo (Razão Social, CNAE, Capital Social, QSA, etc.).
*   **Attendance / Speech / Bill:** Assiduidade, discursos e produção legislativa.
*   **Vote:** Registro do comportamento de votação em Plenário.

**Motor de Sincronização:** Após a ingestão, o módulo `run_analytics_sync.py` processa métricas agregadas (ex.: *total_recebido* por cada empresa, quantidade de deputados atendidos) atualizando o banco relacional e viabilizando respostas rápidas para o frontend.

### 2.3 Modelagem em Grafos (Neo4j)
Paralelamente, o script `populate_neo4j.py` transpõe os dados estruturados para grafos, criando arestas essenciais como:
*   `(:POLITICIAN)-[:SPENT_AT {valor_total, quantidade_transacoes}]->(:COMPANY)`
*   `(:POLITICIAN)-[:USES_SAME_SUPPLIER_AS {empresas_compartilhadas, valor_em_comum}]->(:POLITICIAN)`

---

## 3. Guia de Expansão, Limitações e Riscos da API Pública

### 3.1 Limites Operacionais das APIs Governamentais
Os dados consumidos originam-se da API de Dados Abertos da Câmara e do Senado. Contudo, há limitações técnicas e estruturais que devem ser compreendidas:
*   **Latência e Rate Limits (Limites de Taxa):** As APIs públicas podem sofrer instabilidade ou bloqueios temporários caso recebam um alto volume de requisições simultâneas. O sistema possui *delays* implementados no cliente HTTP (`httpx`), mas ingestões massivas (ex.: importar o histórico de 10 anos de todos os 513 deputados de uma só vez) podem resultar em falhas de timeout.
*   **Inconsistência Semântica:** A tipologia das despesas pode mudar entre legislaturas.
*   **Atraso na Prestação de Contas:** Uma despesa pública pode demorar até 90 dias para ser homologada e disponibilizada pela API da Câmara. Logo, os dados são retratos do que já foi oficialmente processado.

### 3.2 Como Adicionar Mais Pessoas / Expandir o Escopo
Para ampliar o monitoramento (ex.: prefeitos, governadores, ou incluir ex-parlamentares), os seguintes passos são necessários:
1.  **Novos Módulos ETL:** Criar um cliente específico no diretório `etl/` (ex.: `tse_api_client.py` ou `assembleia_sp_client.py`).
2.  **Mapeamento de Modelos:** Adicionar novos `tipos_parlamentar` no modelo `Politician` (ex.: `STATE_DEPUTY`).
3.  **Configuração da Ingestão:** No arquivo `scripts/run_ingestion.py`, implementar a rotina de paginação, iterando sobre a nova API pública e alimentando a classe `Expense`. O motor de empresas e a construção do grafo herdarão a inteligência automaticamente desde que as novas entidades possuam `CNPJ`.

---

## Aviso Legal (Disclaimer)
Este software atua estritamente como um agregador e organizador visual de dados já disponíveis ao domínio público.
Nenhuma métrica, ranking ou indicador gerado pela ferramenta representa ou deve ser interpretado como acusação, inquérito, auditoria legal ou presunção de culpa de qualquer natureza. As análises (ex.: anomalias de gastos) refletem apenas distanciamentos estatísticos normais inerentes a dados em massa (Big Data). Dissonâncias em valores devem sempre ser confrontadas com os recibos oficiais disponíveis nos respectivos Portais da Transparência antes de qualquer conclusão cívica ou jornalística. O rigor analítico proposto visa exclusivamente o aprimoramento contínuo das instituições democráticas do Estado de Direito.
