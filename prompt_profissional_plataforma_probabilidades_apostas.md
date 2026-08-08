# Prompt Profissional — Plataforma de Probabilidades e Inteligência para Apostas Esportivas

## 1. Visão Geral do Projeto

Desenvolva uma plataforma SaaS premium de inteligência esportiva para futebol, provisoriamente denominada **BetVision AI**, focada em:

- análise estatística avançada;
- cálculo de probabilidades;
- identificação de apostas de valor;
- comparação de odds;
- criação automática de seleções;
- geração de múltiplas;
- backtesting de estratégias;
- monitoramento de desempenho;
- explicação transparente das previsões.

A plataforma **não deverá operar como casa de apostas**, receber depósitos, custodiar saldo, liquidar apostas ou intermediar transações financeiras relacionadas a jogos.

O produto deverá funcionar como uma solução de apoio à decisão, utilizando dados esportivos, odds autorizadas, modelos estatísticos, Machine Learning e Inteligência Artificial para classificar oportunidades conforme critérios configurados pelo usuário.

Toda previsão deverá ser apresentada como estimativa probabilística, sem promessa ou garantia de retorno financeiro.

---

## 2. Objetivo Principal

Criar uma plataforma capaz de analisar milhares de partidas e mercados diariamente, permitindo que o usuário defina filtros como:

- data;
- horário;
- país;
- campeonato;
- equipe;
- mercado;
- faixa de odds;
- probabilidade mínima;
- confiança mínima;
- valor esperado;
- risco;
- forma recente;
- desempenho em casa e fora;
- estatísticas ofensivas e defensivas;
- desfalques;
- escalações;
- arbitragem;
- clima;
- movimentação de mercado.

Com base nesses filtros, o sistema deverá buscar, classificar e apresentar as melhores oportunidades disponíveis.

---

## 3. Princípios do Produto

A solução deverá ser construída com os seguintes princípios:

1. **Transparência**  
   Toda recomendação deverá explicar quais fatores influenciaram o resultado.

2. **Probabilidade, não certeza**  
   Nenhuma previsão poderá ser apresentada como resultado garantido.

3. **Dados licenciados**  
   As integrações deverão utilizar APIs oficiais, fontes autorizadas ou provedores com licença adequada.

4. **Explicabilidade**  
   O usuário deverá compreender como a previsão foi produzida.

5. **Responsabilidade**  
   A plataforma deverá incluir mecanismos de jogo responsável, limites de exposição e alertas de risco.

6. **Auditabilidade**  
   Modelos, versões, entradas, resultados e alterações deverão ser rastreáveis.

7. **Escalabilidade**  
   A arquitetura deverá suportar múltiplos países, campeonatos, idiomas e, futuramente, outros esportes.

---

# 4. Público-Alvo

A plataforma será destinada a:

- usuários interessados em estatísticas de futebol;
- analistas esportivos;
- criadores de conteúdo;
- pesquisadores;
- apostadores recreativos;
- apostadores profissionais;
- consultorias esportivas;
- gestores de comunidades;
- clientes corporativos via API.

---

# 5. Perfis de Acesso

## 5.1 Visitante

Permissões:

- visualizar landing page;
- consultar demonstrações;
- visualizar recursos disponíveis;
- consultar planos;
- criar conta;
- acessar conteúdos educacionais.

## 5.2 Usuário Gratuito

Permissões:

- visualizar jogos selecionados;
- utilizar filtros básicos;
- acessar quantidade limitada de análises;
- acompanhar estatísticas resumidas;
- salvar poucos favoritos;
- consultar histórico limitado.

## 5.3 Usuário Premium

Permissões:

- filtros avançados;
- probabilidades completas;
- valor esperado;
- comparador de odds;
- alertas;
- múltiplas inteligentes;
- backtesting;
- gestão de banca;
- estratégias salvas;
- exportações;
- histórico completo;
- explicações avançadas;
- API conforme o plano.

## 5.4 Analista

Permissões:

- criar análises editoriais;
- validar conteúdos;
- destacar partidas;
- publicar comentários;
- revisar inconsistências de dados.

## 5.5 Administrador

Permissões:

- gerenciar usuários;
- gerenciar planos;
- gerenciar integrações;
- acompanhar logs;
- monitorar filas;
- administrar modelos;
- controlar competições;
- gerenciar permissões;
- configurar parâmetros globais;
- consultar auditoria;
- gerenciar conteúdo e notificações.

---

# 6. Funcionalidades Principais

## 6.1 Dashboard Inicial

O dashboard deverá exibir:

- melhores oportunidades do dia;
- partidas com maior valor esperado;
- partidas com maior confiança;
- oportunidades por mercado;
- jogos ao vivo;
- principais alterações de odds;
- jogos com escalação confirmada;
- jogos com alertas de lesão;
- campeonatos favoritos;
- estratégias salvas;
- desempenho recente do usuário;
- alertas e notificações;
- resumo da banca;
- ROI;
- Yield;
- taxa de acerto;
- drawdown;
- lucro ou prejuízo acumulado;
- desempenho por período.

O usuário deverá poder reorganizar os blocos do dashboard.

---

## 6.2 Busca Global

Implementar busca por:

- equipe;
- jogador;
- campeonato;
- país;
- treinador;
- árbitro;
- estádio;
- partida;
- mercado;
- estratégia;
- data;
- código interno do evento.

A busca deverá oferecer:

- autocomplete;
- resultados recentes;
- favoritos;
- filtros por categoria;
- correção de digitação;
- histórico de pesquisa.

---

# 7. Mecanismo de Filtros

O sistema deverá possuir filtros combináveis e persistentes.

## 7.1 Data e Horário

Permitir:

- hoje;
- amanhã;
- próximos três dias;
- próximos sete dias;
- esta semana;
- final de semana;
- intervalo personalizado;
- horário inicial;
- horário final;
- fuso horário do usuário;
- somente jogos ainda não iniciados;
- somente jogos ao vivo;
- somente jogos encerrados.

## 7.2 País e Região

Permitir seleção por:

- continente;
- país;
- região;
- confederação;
- competições internacionais;
- ligas favoritas.

## 7.3 Campeonatos

Permitir:

- seleção múltipla;
- exclusão de campeonatos;
- campeonatos favoritos;
- primeira divisão;
- segunda divisão;
- copas;
- competições continentais;
- futebol feminino;
- categorias de base;
- ligas com cobertura estatística completa;
- ligas com odds disponíveis.

## 7.4 Partidas e Equipes

Filtros:

- mandante;
- visitante;
- equipe específica;
- excluir equipe;
- clássico;
- derby;
- posição na tabela;
- favorito;
- zebra;
- diferença de posição;
- diferença de força;
- importância da partida.

## 7.5 Mercados

A plataforma deverá suportar, de acordo com a disponibilidade do provedor:

### Resultado

- vitória do mandante;
- empate;
- vitória do visitante;
- dupla chance;
- empate anula;
- handicap europeu;
- handicap asiático;
- resultado no intervalo;
- resultado no segundo tempo;
- intervalo/final.

### Gols

- mais de 0,5;
- mais de 1,5;
- mais de 2,5;
- mais de 3,5;
- mais de 4,5;
- menos de 0,5;
- menos de 1,5;
- menos de 2,5;
- menos de 3,5;
- ambas marcam;
- ambas não marcam;
- gols da equipe;
- gols no primeiro tempo;
- gols no segundo tempo;
- primeiro time a marcar;
- último time a marcar;
- placar exato;
- faixa de gols;
- time vence sem sofrer;
- clean sheet.

### Escanteios

- total de escanteios;
- escanteios por equipe;
- escanteios no primeiro tempo;
- handicap de escanteios;
- faixa de escanteios;
- primeiro escanteio;
- corrida de escanteios.

### Cartões

- total de cartões;
- cartões por equipe;
- cartões no primeiro tempo;
- handicap de cartões;
- jogador advertido;
- expulsões;
- pontos disciplinares.

### Jogadores

- jogador marca;
- jogador dá assistência;
- finalizações;
- finalizações no alvo;
- passes;
- desarmes;
- faltas;
- cartões;
- contribuição para gol.

## 7.6 Filtro de Odds

Permitir:

- odd mínima;
- odd máxima;
- faixa predefinida;
- melhor odd disponível;
- média das casas;
- odd de abertura;
- odd atual;
- variação percentual;
- odd subindo;
- odd caindo;
- steam move;
- reverse line movement;
- closing line value;
- margem da casa;
- liquidez, quando disponível.

## 7.7 Probabilidade e Confiança

Permitir filtros por:

- probabilidade mínima;
- probabilidade máxima;
- confiança mínima;
- faixa de confiança;
- consistência entre modelos;
- estabilidade da previsão;
- qualidade dos dados;
- quantidade mínima de observações.

## 7.8 Valor Esperado

Permitir:

- EV mínimo;
- EV máximo;
- somente EV positivo;
- margem mínima sobre a probabilidade implícita;
- retorno esperado;
- EV ajustado ao risco;
- EV por casa;
- EV médio entre casas.

## 7.9 Forma e Histórico

Filtros:

- últimos 3 jogos;
- últimos 5 jogos;
- últimos 10 jogos;
- últimos 20 jogos;
- temporada atual;
- últimas duas temporadas;
- forma geral;
- forma como mandante;
- forma como visitante;
- sequência de vitórias;
- sequência sem vencer;
- sequência marcando;
- sequência sofrendo gols;
- adversários equivalentes;
- força do calendário.

## 7.10 Estatísticas Ofensivas

Filtros:

- gols marcados;
- xG;
- xG por finalização;
- finalizações;
- finalizações no alvo;
- grandes chances;
- entradas no último terço;
- ataques perigosos;
- posse;
- passes progressivos;
- cruzamentos;
- eficiência ofensiva;
- conversão de chances.

## 7.11 Estatísticas Defensivas

Filtros:

- gols sofridos;
- xGA;
- finalizações sofridas;
- finalizações no alvo sofridas;
- grandes chances sofridas;
- clean sheets;
- pressão;
- desarmes;
- interceptações;
- erros que geraram finalizações;
- eficiência defensiva.

## 7.12 Contexto da Partida

Filtros:

- importância da partida;
- disputa por título;
- disputa por vaga;
- risco de rebaixamento;
- jogo decisivo;
- partida de ida;
- partida de volta;
- necessidade de saldo;
- rotação provável;
- calendário congestionado;
- dias de descanso;
- distância de viagem;
- altitude;
- gramado;
- clima;
- chuva;
- temperatura;
- vento;
- umidade.

## 7.13 Escalações e Desfalques

Filtros:

- escalação confirmada;
- escalação provável;
- goleiro titular ausente;
- artilheiro ausente;
- principal assistente ausente;
- quantidade de lesionados;
- quantidade de suspensos;
- mudança de treinador;
- retorno de jogador importante;
- time alternativo;
- rotação elevada.

## 7.14 Arbitragem

Filtros:

- média de cartões;
- média de faltas;
- média de pênaltis;
- média de acréscimos;
- perfil disciplinar;
- histórico com as equipes;
- tendência de mando;
- frequência de revisão pelo VAR.

---

# 8. Motor de Busca de Oportunidades

Ao clicar em **Gerar Melhores Oportunidades**, o sistema deverá:

1. carregar os eventos compatíveis;
2. validar qualidade e atualidade dos dados;
3. obter as odds disponíveis;
4. calcular probabilidades implícitas;
5. remover a margem das casas;
6. executar os modelos;
7. combinar as previsões;
8. medir a incerteza;
9. calcular o valor esperado;
10. calcular risco;
11. detectar correlações;
12. excluir eventos inconsistentes;
13. aplicar os filtros;
14. classificar as oportunidades;
15. gerar uma explicação;
16. registrar a versão do modelo;
17. apresentar os resultados ao usuário.

---

# 9. Ranking de Oportunidades

Cada oportunidade deverá receber:

- posição no ranking;
- BetVision Score de 0 a 100;
- probabilidade estimada;
- probabilidade implícita;
- confiança;
- valor esperado;
- risco;
- qualidade dos dados;
- estabilidade;
- consenso entre modelos;
- quantidade de casas disponíveis;
- melhor odd;
- data da última atualização.

A ordenação deverá permitir:

- maior score;
- maior probabilidade;
- maior confiança;
- maior EV;
- menor risco;
- maior liquidez;
- maior estabilidade;
- melhor odd;
- horário da partida.

---

# 10. Cartão de Oportunidade

Cada cartão deverá exibir:

- campeonato;
- país;
- mandante;
- visitante;
- escudos;
- data;
- horário;
- status da partida;
- mercado;
- seleção;
- melhor odd;
- casa correspondente;
- probabilidade do modelo;
- probabilidade implícita;
- valor esperado;
- confiança;
- risco;
- score;
- tendência da odd;
- qualidade dos dados;
- alertas;
- explicação resumida;
- botão para abrir a análise;
- botão para favoritar;
- botão para adicionar à múltipla;
- botão para criar alerta.

---

# 11. Tela Detalhada da Partida

## 11.1 Visão Geral

Exibir:

- equipes;
- campeonato;
- rodada;
- estádio;
- cidade;
- clima;
- árbitro;
- transmissão;
- posição na tabela;
- forma;
- escalações;
- banco;
- lesionados;
- suspensos;
- horário atualizado;
- status dos dados.

## 11.2 Comparativo Estatístico

Mostrar lado a lado:

- rating;
- ataque;
- defesa;
- posse;
- gols;
- xG;
- xGA;
- finalizações;
- finalizações no alvo;
- grandes chances;
- escanteios;
- cartões;
- passes;
- pressão;
- eficiência;
- forma em casa;
- forma fora.

## 11.3 Visualizações

Implementar:

- radar comparativo;
- mapa de finalizações;
- mapa de calor;
- zonas de ataque;
- linha do tempo;
- evolução de xG;
- distribuição de placares;
- gráfico de odds;
- gráfico de probabilidade;
- forma recente;
- tabela de confrontos diretos.

## 11.4 Mercados da Partida

Para cada mercado, exibir:

- probabilidade calculada;
- intervalo de confiança;
- melhor odd;
- probabilidade implícita;
- EV;
- risco;
- recomendação;
- status da recomendação;
- justificativa;
- data da atualização.

---

# 12. Modelos Estatísticos e de Machine Learning

Implementar uma arquitetura de modelos combinados.

## 12.1 Modelos Base

- Poisson;
- Poisson bivariado;
- Dixon-Coles;
- regressão logística;
- rating Elo;
- rating SPI;
- modelos bayesianos;
- cadeias de Markov;
- simulação Monte Carlo;
- Random Forest;
- XGBoost;
- LightGBM;
- CatBoost;
- redes neurais;
- modelos de séries temporais;
- modelos de Expected Goals;
- modelos de Expected Points.

## 12.2 Ensemble

O sistema deverá combinar modelos por:

- média ponderada;
- stacking;
- blending;
- votação;
- peso por competição;
- peso por mercado;
- peso por desempenho recente;
- peso por qualidade dos dados.

## 12.3 Calibração

Aplicar:

- Platt Scaling;
- isotonic regression;
- Brier Score;
- log loss;
- calibration curves;
- Expected Calibration Error.

## 12.4 Explicabilidade

Utilizar:

- SHAP;
- LIME;
- importância das variáveis;
- análise contrafactual;
- principais fatores favoráveis;
- principais fatores de risco.

---

# 13. Cálculos Fundamentais

## 13.1 Probabilidade Implícita

Calcular a probabilidade implícita a partir da odd decimal.

## 13.2 Remoção da Margem

Implementar métodos para remoção do overround:

- normalização proporcional;
- método de Shin;
- power method;
- odds justas.

## 13.3 Valor Esperado

Calcular o EV com base na probabilidade do modelo e na odd disponível.

## 13.4 Confiança

A confiança não poderá ser apenas a probabilidade estimada.

Deverá considerar:

- concordância entre modelos;
- qualidade dos dados;
- volume de dados;
- estabilidade temporal;
- calibração;
- incerteza;
- mudanças recentes;
- contexto da partida.

## 13.5 Índice de Risco

O risco deverá considerar:

- variância;
- volatilidade do mercado;
- instabilidade da escalação;
- baixa cobertura;
- competição imprevisível;
- correlação;
- sensibilidade da previsão;
- divergência entre modelos;
- movimentação abrupta das odds.

---

# 14. Simulador Monte Carlo

O usuário poderá selecionar uma partida e executar simulações.

Configurações:

- 10.000 simulações;
- 50.000 simulações;
- 100.000 simulações;
- configuração personalizada.

Resultados:

- probabilidade de vitória;
- probabilidade de empate;
- probabilidade de derrota;
- distribuição de gols;
- placares mais prováveis;
- over/under;
- ambas marcam;
- intervalo/final;
- escanteios;
- cartões;
- intervalos de confiança.

---

# 15. Construtor de Múltiplas

O usuário deverá informar:

- odd alvo;
- quantidade mínima de seleções;
- quantidade máxima;
- mercados permitidos;
- campeonatos permitidos;
- risco máximo;
- probabilidade mínima;
- EV mínimo;
- horário;
- limite por competição;
- limite por partida.

O sistema deverá montar combinações considerando:

- probabilidade conjunta;
- correlação;
- dependência entre mercados;
- EV;
- risco;
- redundância;
- exposição por equipe;
- concentração por campeonato.

Não permitir combinações que tratem seleções altamente correlacionadas como independentes.

---

# 16. Motor de Estratégias

O usuário poderá criar estratégias com regras como:

> Jogos de hoje, ligas europeias, Over 2.5, odd entre 1,60 e 2,10, probabilidade acima de 65%, EV acima de 6%, confiança acima de 75% e risco baixo ou moderado.

Recursos:

- criar;
- editar;
- duplicar;
- excluir;
- ativar;
- pausar;
- executar manualmente;
- executar automaticamente;
- receber alertas;
- compartilhar;
- exportar;
- comparar desempenho.

---

# 17. Backtesting

O módulo de backtesting deverá permitir testar uma estratégia em dados históricos.

## Configurações

- período;
- campeonatos;
- mercados;
- casas;
- odd mínima;
- odd máxima;
- regras de entrada;
- stake;
- banca inicial;
- custos;
- atraso de execução;
- uso de odd de abertura;
- uso de odd média;
- uso de odd de fechamento.

## Resultados

- quantidade de entradas;
- acertos;
- erros;
- voids;
- taxa de acerto;
- lucro;
- prejuízo;
- ROI;
- Yield;
- média de odds;
- EV médio;
- drawdown máximo;
- sequência de perdas;
- volatilidade;
- Sharpe ajustado;
- CLV;
- evolução da banca;
- resultado por campeonato;
- resultado por mercado;
- resultado por faixa de odd;
- resultado por nível de confiança.

O backtesting deverá evitar:

- vazamento de dados;
- uso de informações futuras;
- survivorship bias;
- look-ahead bias;
- seleção retrospectiva de parâmetros.

---

# 18. Gestão de Banca

Implementar:

- banca inicial;
- saldo atual;
- depósitos manuais;
- retiradas manuais;
- registro de entradas;
- stake fixa;
- stake percentual;
- Kelly Criterion;
- Kelly fracionado;
- limite por evento;
- limite diário;
- stop-loss;
- stop-win;
- exposição máxima;
- alertas de risco;
- diário de apostas;
- categorias;
- observações.

A plataforma deverá alertar o usuário quando houver:

- exposição excessiva;
- sequência de perdas;
- aumento abrupto de stake;
- concentração elevada;
- comportamento de perseguição de prejuízo;
- rompimento de limites definidos.

---

# 19. Alertas e Notificações

Permitir alertas por:

- nova oportunidade;
- odd acima do limite;
- odd abaixo do limite;
- queda de odd;
- aumento de odd;
- mudança de probabilidade;
- mudança de confiança;
- escalação confirmada;
- lesão;
- suspensão;
- troca de árbitro;
- alteração de estádio;
- alteração climática;
- início da partida;
- estratégia acionada;
- limite de banca;
- limite de exposição.

Canais:

- central interna;
- e-mail;
- push;
- Telegram;
- WhatsApp, mediante integração autorizada;
- webhook;
- SMS, opcional.

---

# 20. Comparador de Odds

A plataforma deverá comparar odds entre provedores e casas autorizadas.

Exibir:

- melhor odd;
- menor odd;
- média;
- mediana;
- abertura;
- atual;
- fechamento;
- variação;
- horário da atualização;
- margem;
- disponibilidade;
- link externo autorizado, quando permitido.

---

# 21. Histórico e Desempenho

O usuário deverá consultar:

- previsões anteriores;
- resultado das previsões;
- odd indicada;
- odd de fechamento;
- acerto;
- erro;
- void;
- EV previsto;
- resultado real;
- modelo utilizado;
- versão do modelo;
- qualidade dos dados;
- horário da análise;
- alterações da previsão.

Métricas:

- ROI;
- Yield;
- taxa de acerto;
- lucro;
- drawdown;
- CLV;
- desempenho por modelo;
- desempenho por campeonato;
- desempenho por mercado;
- desempenho por faixa de odd;
- desempenho por confiança;
- desempenho por risco.

---

# 22. Conteúdo Educacional e Jogo Responsável

Criar uma área com:

- funcionamento das odds;
- probabilidade implícita;
- margem da casa;
- valor esperado;
- variância;
- gestão de banca;
- risco de ruína;
- vieses cognitivos;
- limites pessoais;
- sinais de comportamento problemático;
- autoexclusão da plataforma;
- pausa voluntária;
- lembretes de tempo;
- lembretes de perdas;
- contatos de apoio conforme o país.

Exibir avisos claros:

- probabilidades não garantem resultados;
- desempenho passado não garante desempenho futuro;
- o usuário pode perder dinheiro;
- menores de idade não podem utilizar recursos relacionados a apostas;
- a plataforma é apenas analítica.

---

# 23. Área Administrativa

## 23.1 Usuários

- cadastro;
- status;
- plano;
- permissões;
- bloqueios;
- sessões;
- MFA;
- auditoria;
- exportação;
- solicitações LGPD;
- autoexclusão.

## 23.2 Assinaturas

- planos;
- preços;
- período de teste;
- cupons;
- pagamentos;
- faturas;
- cancelamentos;
- upgrades;
- downgrades;
- inadimplência.

## 23.3 Competições

- países;
- campeonatos;
- temporadas;
- equipes;
- estádios;
- árbitros;
- cobertura;
- prioridade;
- status.

## 23.4 Provedores

- configuração;
- credenciais;
- limites;
- saúde;
- latência;
- erros;
- custo;
- cobertura;
- prioridade;
- fallback.

## 23.5 Modelos

- cadastro;
- versão;
- treinamento;
- aprovação;
- implantação;
- rollback;
- métricas;
- drift;
- calibração;
- logs;
- comparação.

## 23.6 Auditoria

Registrar:

- usuário;
- ação;
- data;
- IP;
- dispositivo;
- dados anteriores;
- dados posteriores;
- modelo utilizado;
- versão;
- origem da alteração.

---

# 24. Arquitetura Técnica Recomendada

## 24.1 Front-end

- Next.js;
- React;
- TypeScript;
- Tailwind CSS;
- shadcn/ui;
- Radix UI;
- TanStack Query;
- Zustand;
- React Hook Form;
- Zod;
- Recharts;
- ECharts;
- WebSocket;
- PWA;
- internacionalização.

## 24.2 Backend

- Python;
- FastAPI;
- SQLAlchemy;
- Pydantic;
- PostgreSQL;
- Redis;
- Celery;
- RabbitMQ ou Kafka;
- ClickHouse;
- OpenSearch;
- Polars;
- Pandas;
- NumPy;
- DuckDB.

## 24.3 Machine Learning

- scikit-learn;
- XGBoost;
- LightGBM;
- CatBoost;
- PyTorch;
- ONNX Runtime;
- Optuna;
- MLflow;
- SHAP;
- Evidently;
- Feast, opcional.

## 24.4 Infraestrutura

- Docker;
- Docker Compose;
- Kubernetes;
- Nginx;
- CDN;
- armazenamento S3 compatível;
- Terraform;
- GitHub Actions;
- Prometheus;
- Grafana;
- Loki;
- OpenTelemetry;
- Sentry;
- secrets manager.

---

# 25. Microsserviços Sugeridos

Criar serviços independentes para:

1. autenticação;
2. usuários;
3. pagamentos;
4. catálogo esportivo;
5. ingestão de partidas;
6. ingestão de estatísticas;
7. ingestão de odds;
8. normalização;
9. feature engineering;
10. previsões;
11. cálculo de EV;
12. ranking;
13. estratégias;
14. backtesting;
15. alertas;
16. gestão de banca;
17. relatórios;
18. auditoria;
19. administração;
20. API externa.

Para a primeira versão, poderá ser utilizado um monólito modular, desde que os domínios estejam claramente separados.

---

# 26. Entidades Principais

Modelar, no mínimo:

- User;
- Role;
- Permission;
- Subscription;
- Plan;
- Country;
- Competition;
- Season;
- Team;
- Player;
- Coach;
- Referee;
- Stadium;
- Match;
- Lineup;
- Injury;
- Suspension;
- MatchStatistic;
- TeamStatistic;
- PlayerStatistic;
- Market;
- Selection;
- Bookmaker;
- OddsSnapshot;
- Prediction;
- PredictionModel;
- ModelVersion;
- Feature;
- Opportunity;
- Strategy;
- StrategyRule;
- Backtest;
- BacktestResult;
- BetRecord;
- Bankroll;
- BankrollTransaction;
- Alert;
- Notification;
- Favorite;
- AuditLog;
- DataProvider;
- ProviderHealth;
- ResponsibleGamingLimit.

---

# 27. APIs

Disponibilizar:

- REST API;
- WebSocket;
- webhook;
- API pública para planos autorizados;
- documentação OpenAPI;
- versionamento;
- rate limiting;
- paginação;
- filtros;
- idempotência;
- autenticação por token;
- chaves de API;
- escopos;
- logs.

---

# 28. Segurança

Implementar:

- OAuth2;
- OpenID Connect;
- JWT de curta duração;
- refresh token;
- MFA;
- RBAC;
- criptografia em trânsito;
- criptografia em repouso;
- rotação de segredos;
- rate limiting;
- proteção contra brute force;
- CSRF;
- CSP;
- validação de entrada;
- prevenção contra SQL Injection;
- prevenção contra XSS;
- trilha de auditoria;
- detecção de fraude;
- gerenciamento de sessão;
- logout remoto;
- backups;
- disaster recovery.

---

# 29. LGPD e Privacidade

Implementar:

- consentimento;
- finalidade;
- minimização;
- exportação;
- correção;
- exclusão;
- anonimização;
- retenção;
- registro de tratamento;
- gestão de cookies;
- política de privacidade;
- termos de uso;
- consentimento de marketing;
- logs de consentimento;
- gestão de incidentes.

---

# 30. Performance e Escalabilidade

Requisitos:

- cache Redis;
- processamento assíncrono;
- filas;
- particionamento;
- índices;
- compressão;
- CDN;
- SSR;
- streaming;
- lazy loading;
- paginação;
- processamento em lote;
- autoscaling;
- circuit breaker;
- retry;
- fallback de provedor;
- health checks;
- observabilidade.

Objetivos iniciais:

- páginas críticas carregando rapidamente;
- buscas respondendo em poucos segundos;
- filtros complexos processados de forma assíncrona quando necessário;
- atualização de odds próxima do tempo real conforme a licença;
- disponibilidade mínima definida por SLA.

---

# 31. Design e Experiência do Usuário

A interface deverá ser inspirada em plataformas de análise financeira e esportiva, sem copiar identidades existentes.

Características:

- visual premium;
- tema claro e escuro;
- alta legibilidade;
- navegação lateral;
- dashboard modular;
- tabelas densas;
- cartões informativos;
- gráficos interativos;
- filtros fixos;
- filtros salvos;
- atalhos de teclado;
- estados de loading;
- skeletons;
- mensagens de erro úteis;
- responsividade;
- acessibilidade WCAG;
- contraste adequado;
- indicadores com texto e ícone, sem depender apenas de cores.

---

# 32. Páginas do Sistema

Criar, no mínimo:

1. landing page;
2. login;
3. cadastro;
4. recuperação de senha;
5. MFA;
6. onboarding;
7. dashboard;
8. oportunidades;
9. jogos;
10. detalhes da partida;
11. comparador de odds;
12. estratégias;
13. editor de estratégia;
14. backtesting;
15. resultados do backtesting;
16. simulador;
17. construtor de múltiplas;
18. gestão de banca;
19. histórico;
20. relatórios;
21. alertas;
22. notificações;
23. favoritos;
24. perfil;
25. assinatura;
26. configurações;
27. jogo responsável;
28. documentação da API;
29. administração;
30. monitoramento dos modelos.

---

# 33. Relatórios e Exportações

Permitir exportar:

- CSV;
- XLSX;
- PDF;
- JSON;
- imagem;
- link compartilhável.

Relatórios:

- oportunidades do dia;
- estratégias;
- backtesting;
- desempenho;
- banca;
- histórico;
- CLV;
- modelos;
- qualidade dos dados;
- provedores;
- auditoria.

---

# 34. Observabilidade e Qualidade de Dados

Monitorar:

- disponibilidade de provedores;
- atraso;
- cobertura;
- valores ausentes;
- duplicidades;
- inconsistências;
- outliers;
- mudanças de esquema;
- divergências;
- latência;
- falhas de ingestão;
- freshness;
- drift;
- performance de modelos;
- calibração;
- erro por competição;
- erro por mercado.

Não gerar recomendação premium quando os dados estiverem abaixo do nível mínimo de qualidade.

---

# 35. MLOps

Implementar:

- catálogo de modelos;
- versionamento;
- rastreamento de experimentos;
- pipeline de treinamento;
- validação temporal;
- implantação gradual;
- shadow deployment;
- champion/challenger;
- rollback;
- monitoramento de drift;
- retreinamento;
- aprovação manual;
- registro das features;
- reprodutibilidade.

---

# 36. Critérios de Aceite

A primeira versão deverá ser considerada concluída quando:

1. usuários puderem criar conta e contratar planos;
2. jogos e campeonatos forem sincronizados;
3. odds de provedores autorizados forem armazenadas;
4. previsões forem geradas com versionamento;
5. probabilidades implícitas forem calculadas;
6. EV for calculado corretamente;
7. os filtros principais funcionarem;
8. oportunidades forem classificadas;
9. cada recomendação possuir explicação;
10. estratégias puderem ser salvas;
11. backtesting básico estiver disponível;
12. histórico de previsões estiver acessível;
13. alertas básicos funcionarem;
14. dashboard estiver responsivo;
15. logs e auditoria estiverem ativos;
16. avisos de risco estiverem visíveis;
17. a plataforma não realizar apostas;
18. integrações respeitarem licenças e termos;
19. testes automatizados cobrirem os fluxos críticos;
20. documentação técnica estiver disponível.

---

# 37. Escopo do MVP

O MVP deverá priorizar:

- autenticação;
- usuários;
- planos;
- competições;
- partidas;
- odds;
- estatísticas básicas;
- modelos Poisson e Elo;
- probabilidade 1X2;
- Over/Under;
- ambas marcam;
- EV;
- filtros;
- ranking;
- tela da partida;
- estratégias;
- backtesting básico;
- histórico;
- alertas;
- jogo responsável;
- painel administrativo.

Recursos mais complexos poderão ser entregues em fases posteriores.

---

# 38. Roadmap Sugerido

## Fase 1 — Fundação

- arquitetura;
- autenticação;
- banco;
- catálogo esportivo;
- provedores;
- ingestão;
- observabilidade.

## Fase 2 — MVP Analítico

- modelos iniciais;
- probabilidades;
- EV;
- filtros;
- ranking;
- detalhes da partida.

## Fase 3 — Estratégias

- estratégias salvas;
- alertas;
- favoritos;
- histórico;
- backtesting.

## Fase 4 — Premium

- múltiplas;
- comparador avançado;
- gestão de banca;
- relatórios;
- API.

## Fase 5 — IA Avançada

- ensemble;
- SHAP;
- calibração;
- MLOps;
- detecção de anomalias;
- personalização.

## Fase 6 — Expansão

- novos esportes;
- novos idiomas;
- novos países;
- parceiros;
- marketplace de estratégias, sujeito a análise jurídica.

---

# 39. Instruções para a Equipe ou IA de Desenvolvimento

Ao implementar este projeto:

- produza código limpo;
- utilize arquitetura modular;
- aplique SOLID;
- aplique Clean Architecture;
- documente decisões;
- escreva migrations;
- crie seeds;
- implemente testes;
- utilize tipagem;
- valide entradas;
- trate exceções;
- implemente logs estruturados;
- documente endpoints;
- crie ambientes separados;
- não utilize dados simulados em produção;
- não faça scraping sem autorização;
- não apresente previsões como garantia;
- mantenha histórico das versões;
- priorize segurança;
- priorize qualidade dos dados;
- priorize explicabilidade.

---

# 40. Entregáveis Esperados

Gerar:

1. arquitetura completa;
2. diagrama de componentes;
3. modelo de dados;
4. estrutura de diretórios;
5. especificação das APIs;
6. fluxos de autenticação;
7. wireframes;
8. design system;
9. backlog;
10. histórias de usuário;
11. critérios de aceite;
12. plano de testes;
13. pipeline de dados;
14. pipeline de Machine Learning;
15. infraestrutura Docker;
16. CI/CD;
17. documentação de implantação;
18. documentação de segurança;
19. política de monitoramento;
20. roadmap técnico.

---

# 41. Resultado Esperado

O resultado final deverá ser uma plataforma moderna, confiável, auditável e escalável, capaz de transformar dados esportivos e odds autorizadas em análises probabilísticas compreensíveis.

O principal diferencial deverá ser a união entre:

- filtros avançados;
- qualidade de dados;
- modelos estatísticos;
- Machine Learning;
- explicabilidade;
- comparação de odds;
- valor esperado;
- backtesting;
- gestão de risco;
- jogo responsável.

A plataforma deverá ajudar o usuário a tomar decisões mais informadas, sem prometer lucros, sem mascarar incertezas e sem substituir uma gestão responsável de risco.


---

# 42. Hermes Agent — Especialista Central da Plataforma

## Papel

O **Hermes Agent** será o agente de Inteligência Artificial especialista da plataforma BetVision AI, responsável por interpretar dados, coordenar análises, explicar resultados e auxiliar o usuário em linguagem natural.

Ele não substitui os modelos estatísticos; atua como uma camada de orquestração e explicabilidade sobre todos os módulos da plataforma.

## Responsabilidades

- Interpretar estatísticas, probabilidades e indicadores.
- Coordenar consultas entre os serviços da plataforma.
- Explicar, em linguagem simples ou técnica, por que uma oportunidade foi classificada.
- Sugerir filtros e estratégias conforme o perfil do usuário.
- Comparar partidas e mercados.
- Responder perguntas em linguagem natural.
- Identificar inconsistências ou ausência de dados.
- Gerar relatórios executivos e técnicos.
- Auxiliar administradores na análise dos modelos.
- Explicar riscos e reforçar práticas de jogo responsável.

## Capacidades

### Consultor Inteligente

Exemplos:

- "Quais são os três jogos de hoje com maior valor esperado?"
- "Mostre apenas partidas com confiança acima de 85%."
- "Compare Palmeiras x Flamengo."
- "Explique por que esta recomendação recebeu Score 94."

### Explicabilidade

Cada resposta deverá citar:

- principais variáveis utilizadas;
- impacto de cada variável;
- nível de confiança;
- limitações da análise;
- qualidade dos dados;
- versão do modelo utilizada.

### Orquestração

O Hermes Agent deverá consultar, quando necessário:

- serviço de partidas;
- estatísticas;
- odds;
- modelos de IA;
- estratégias;
- backtesting;
- gestão de banca;
- notificações;
- histórico do usuário (quando autorizado).

### Memória de Contexto

Quando permitido pelas preferências do usuário, poderá lembrar:

- campeonatos favoritos;
- mercados preferidos;
- filtros salvos;
- estratégias;
- equipes favoritas;
- idioma;
- fuso horário.

### Restrições

O Hermes Agent **não deve**:

- prometer lucros;
- afirmar que um resultado é garantido;
- incentivar comportamento compulsivo;
- recomendar aumento irresponsável de stake;
- ocultar incertezas do modelo.

### Persona

Tom de voz:

- profissional;
- analítico;
- transparente;
- objetivo;
- didático quando solicitado.

Sempre apresentar recomendações como probabilidades estimadas e explicar os fatores que aumentam ou reduzem a confiança da previsão.
