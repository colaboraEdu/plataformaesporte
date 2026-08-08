# BetVision AI — Frequently Asked Questions

## General

**Q: O que é BetVision AI?**
A: Plataforma de inteligência esportiva que usa modelos estatísticos e machine learning para análise de probabilidades, identificação de valor esperado e apoio à decisão em apostas esportivas.

**Q: A BetVision é uma casa de apostas?**
A: Não. Somos uma plataforma analítica. Não recebemos depósitos, não custodiamos saldo e não intermediaremos transações financeiras.

**Q: É grátis?**
A: Oferecemos plano Free com recursos limitados. Premium Mensal (R$49,90/mês) e Premium Anual (R$39,90/mês) para acesso completo.

## Funcionalidades

**Q: Como funciona o BetVision Score?**
A: Score composto de 0-100 que combina: Valor Esperado (35%), Confiança do modelo (25%), Qualidade dos dados (20%), Estabilidade (10%) e Consenso entre modelos (10%).

**Q: O que é Valor Esperado (EV)?**
A: Diferença entre a probabilidade estimada pelo modelo e a probabilidade implícita nas odds. EV positivo indica que a odd oferece valor segundo nossa análise.

**Q: Quantos mercados são suportados?**
A: 1X2, Dupla Chance, Over/Under (0.5 a 4.5), Ambas Marcam, Escanteios, Cartões. Mais mercados em breve.

**Q: Posso criar minhas próprias estratégias?**
A: Sim. Use o editor de estratégias para definir regras (mercado, odds, probabilidade, EV) e execute backtesting com dados históricos.

**Q: O Hermes Agent usa IA real?**
A: Na versão atual, o Hermes Agent usa processamento de linguagem natural baseado em regras para interpretar consultas sobre dados da plataforma. Versão futura usará LLM (GPT-4).

## Dados e Modelos

**Q: De onde vêm os dados?**
A: Dados de desenvolvimento são simulados. Produção integrará com APIs licenciadas (The Odds API, API-Football).

**Q: Quais modelos ML são usados?**
A: Poisson, Elo Rating, Dixon-Coles, XGBoost, LightGBM, CatBoost, Redes Neurais, Cadeias de Markov, Monte Carlo e modelos ensemble.

**Q: Com que frequência os modelos são atualizados?**
A: Treinamento diário com pipeline automatizado. Champion/Challenger para deployment seguro. Drift detection para retreinamento.

## API e Integração

**Q: Tem API pública?**
A: Sim. REST API documentada em `/docs`, GraphQL em `/graphql` e WebSocket em `/ws/live`. Python SDK disponível.

**Q: Como obtenho uma API Key?**
A: Acesse seu perfil → API Keys → Criar nova chave. Chaves são mostradas apenas no momento da criação.

**Q: Quais os rate limits?**
A: Free: 60 req/min. Premium: 300 req/min. Enterprise: 1000 req/min.

## Segurança e Privacidade

**Q: Meus dados estão seguros?**
A: TLS 1.3 em trânsito, criptografia em repouso, JWT com rotação, MFA disponível. Conforme LGPD.

**Q: Posso excluir minha conta?**
A: Sim. Acesse Perfil → Configurações → Excluir conta. Todos os dados são removidos em até 30 dias.

## Suporte

**Q: Como reporto um bug?**
A: Email para support@betvision.ai ou abra uma issue no GitHub.

**Q: Tem status page?**
A: Sim. http://localhost:3100/status
