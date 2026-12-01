# Documento de Escopo do Projeto: PC do Treinador

**Versão:** 2.0  
**Data:** Dezembro de 2026  
**Status:** Implementado e em evolução  
**Linguagem Principal:** Python 3.10+  
**Interface:** Web responsiva com Flask + Jinja2 + JavaScript vanilla  
**Persistência:** SQLite  
**Integrações:** PokéAPI e SMTP  
**Criadoras:** Roseane Vilela de Sousa e Vanessa Gabriela Araújo Câmara

---

## 1. Resumo executivo

O **PC do Treinador** é uma aplicação web acadêmica para consulta e organização de informações de Pokémon. O sistema reúne Pokédex, calculadora de efetividade de tipos, montador automático de times, avaliador de equipes, gerenciamento de time pessoal e um painel administrativo de analytics.

A versão atual substitui a proposta inicial baseada em Streamlit por uma aplicação **Flask** com templates Jinja2, CSS e JavaScript. O objetivo é oferecer uma interface web mais próxima de um produto real, com autenticação, persistência em SQLite, verificação de e-mail, temas claro/escuro, três idiomas e API interna em JSON.

O desenvolvimento foi organizado em módulos funcionais que podem evoluir de forma independente, mantendo as regras de negócio no backend.

---

## 2. Visão geral e objetivos

### 2.1 Objetivo geral

Desenvolver uma aplicação web integrada para treinadores Pokémon, permitindo consultar dados da PokéAPI, calcular interações de tipos, montar e avaliar equipes, salvar um time pessoal e acompanhar métricas de uso.

### 2.2 Objetivos específicos

- **Consumo de API externa:** integrar com a PokéAPI para obter dados atualizados de Pokémon e golpes.
- **Processamento local:** calcular efetividade, cobertura, sinergia e montagem de times sem depender de serviços externos de cálculo.
- **Interface amigável:** oferecer layout responsivo, temas claro/escuro, atalhos de acessibilidade e tradução PT/EN/ES.
- **Persistência:** permitir cadastro, autenticação e gerenciamento de time pessoal em SQLite.
- **Segurança básica:** armazenar senhas como hash, exigir verificação de e-mail e separar áreas autenticadas e administrativas.
- **Observabilidade:** registrar visualizações, buscas e ações relevantes para alimentar relatórios administrativos.
- **Desempenho:** usar cache local para reduzir latência e chamadas repetidas à PokéAPI.

---

## 3. Personas e públicos

| Persona | Necessidade principal |
|---|---|
| Treinador visitante | Consultar calculadora, montador e avaliador sem criar conta. |
| Treinador cadastrado | Salvar e gerenciar seu próprio time, incluindo golpes. |
| Administrador | Acompanhar acessos, buscas, Pokémon mais adicionados e páginas mais visitadas. |
| Avaliador acadêmico | Verificar arquitetura, requisitos, código, documentação e usabilidade. |

---

## 4. Módulos do sistema

### 4.1 Autenticação e conta

**Objetivo:** controlar acesso e permitir personalização por usuário.

**Funcionalidades:**

- Cadastro com username, e-mail, senha e confirmação.
- Validação de username e e-mail únicos.
- Senha com no mínimo 6 caracteres.
- Hash SHA-256 da senha.
- Código de verificação de 6 dígitos.
- Envio do código por SMTP.
- Reenvio do código.
- Verificação obrigatória antes do primeiro login.
- Login, sessão Flask e logout.
- Promoção de administrador via `ADMIN_USERNAME` ou `ADMIN_EMAIL`.

**Regras:**

- Usuário não verificado não pode entrar.
- Sessão inválida é redirecionada para `/login`.
- Administrador é validado no banco a cada acesso ao painel.

---

### 4.2 Pokédex

**Objetivo:** consultar dados individuais de Pokémon.

**Funcionalidades:**

- Busca por nome em inglês ou ID nacional.
- Exibição de nome, ID, tipos, altura e peso.
- Sprite normal e sprite shiny.
- Barras de HP, Ataque, Defesa, Ataque Especial, Defesa Especial e Velocidade.
- Total das estatísticas base.
- Visualização dos dados completos em JSON.
- Mensagem amigável para Pokémon não encontrado.

**Regras:**

- A busca exige usuário autenticado.
- Dados são normalizados pelo cliente da PokéAPI.
- Respostas bem-sucedidas são armazenadas em cache JSON.
- Cada busca com termo gera um evento `search`.

---

### 4.3 Calculadora de tipos

**Objetivo:** calcular a efetividade de um tipo atacante contra um ou mais tipos defensores.

**Funcionalidades:**

- Seleção de tipo atacante.
- Seleção de um ou mais tipos defensores.
- Cálculo de multiplicadores `0x`, `0,25x`, `0,5x`, `1x`, `2x` e `4x`.
- Resultado assíncrono sem recarregar a página.
- Fallback por POST tradicional.

**Regras:**

- É necessário informar ao menos um tipo defensor.
- A matriz local dos 18 tipos é a fonte de verdade.
- A rota é pública.

---

### 4.4 Montador de times

**Objetivo:** recomendar uma equipe de até 6 Pokémon com boa cobertura e sinergia.

**Funcionalidades:**

- Montagem 100% automática.
- Travamento de até 6 posições.
- Filtro por um ou mais tipos.
- Exibição dos sprites, tipos e estatísticas.
- Relatório com pontuação, tipos cobertos, fraquezas compartilhadas e tanque médio.

**Regras:**

- O algoritmo é guloso e escolhe um membro por vez.
- Pokémon travados são respeitados quando válidos.
- A lista de candidatos é curada em `POPULAR_POKEMON`.
- A rota é pública.

---

### 4.5 Avaliador de times

**Objetivo:** analisar uma equipe já definida pelo usuário.

**Funcionalidades:**

- Entrada de exatamente 6 Pokémon por nome ou ID.
- Exibição dos sprites e tipos.
- Pontuação de 0 a 100.
- Cobertura ofensiva contra os 18 tipos.
- Fraquezas compartilhadas.
- Resistências em comum.
- Índice médio de tanque.

**Regras:**

- Todos os 6 campos são obrigatórios.
- Pokémon duplicados são rejeitados.
- Pokémon inexistentes geram mensagem de erro.
- A rota é pública.

---

### 4.6 Meu Time

**Objetivo:** permitir que cada usuário cadastrado mantenha seu próprio time.

**Funcionalidades:**

- Visualização do time atual.
- Limite de 6 Pokémon.
- Adição por nome ou ID.
- Remoção individual.
- Limpeza completa.
- Persistência de sprite, tipos, estatísticas e golpes.
- Modal para pesquisar e selecionar golpes.
- Até 4 golpes por Pokémon.
- Slots vazios preservados.
- Revalidação de golpes quando o movepool muda.

**Regras:**

- A área exige login.
- O usuário só pode acessar o próprio time.
- Golpes precisam ser compatíveis com o Pokémon.
- Golpes duplicados são rejeitados.
- O limite de 6 é validado no backend.

---

### 4.7 Relatórios administrativos

**Objetivo:** oferecer visão geral anônima do uso do sistema.

**Funcionalidades:**

- Total de acessos (`page_view`).
- Total de usuários cadastrados.
- Total de usuários com time.
- Top 5 termos buscados.
- Top 5 Pokémon mais adicionados.
- Top 5 páginas mais acessadas.

**Regras:**

- A rota `/relatorios` exige login e privilégio de administrador.
- Visualizações são registradas automaticamente em requisições GET HTML 200.
- Arquivos estáticos e APIs não geram `page_view`.
- Adicionar/remover Pokémon geram eventos próprios (`team_add`/`team_remove`).

---

### 4.8 Interface, temas e idiomas

**Objetivo:** oferecer experiência consistente, acessível e responsiva.

**Funcionalidades:**

- Layout com barra lateral e cabeçalho.
- Tema claro e escuro.
- Preferência de tema salva no navegador.
- Detecção de preferência do sistema.
- Tradução PT/EN/ES.
- Ícones SVG inline.
- Rodapé com autoria e contatos.
- Skip link, foco visível e rótulos ARIA.
- Modal de golpes com navegação por teclado.

---

## 5. Fluxos principais

### 5.1 Cadastro e verificação

```text
Login > Criar conta > Preencher formulário
  -> valida dados
  -> grava usuário não verificado
  -> gera código de 6 dígitos
  -> envia por SMTP ou exibe no console em debug
  -> usuário informa código
  -> conta verificada
  -> login permitido
```

### 5.2 Consulta na Pokédex

```text
Login > Pokédex > Buscar nome/ID
  -> consulta cache ou PokéAPI
  -> normaliza dados
  -> exibe card e estatísticas
  -> registra evento de busca
```

### 5.3 Montagem de time

```text
Montador > (opcional) travar Pokémon e filtrar tipos
  -> algoritmo guloso escolhe candidatos
  -> avalia time
  -> exibe cards e relatório
```

### 5.4 Gerenciamento do time pessoal

```text
Meu Time > Adicionar Pokémon
  -> valida limite e existência
  -> salva no SQLite
  -> exibe cards

Meu Time > Selecionar golpe
  -> carrega movepool compatível
  -> salva até 4 golpes
  -> atualiza slots
```

### 5.5 Administração

```text
Admin > Relatórios
  -> consulta analytics_events, users e teams
  -> exibe totais e top 5
```

---

## 6. Requisitos funcionais

### 6.1 Autenticação

- **RF-01:** O sistema deve permitir cadastro com username, e-mail e senha.
- **RF-02:** O sistema deve impedir username e e-mail duplicados.
- **RF-03:** O sistema deve exigir senha com pelo menos 6 caracteres.
- **RF-04:** O sistema deve armazenar senhas como hash SHA-256.
- **RF-05:** O sistema deve gerar e enviar código de verificação de 6 dígitos.
- **RF-06:** O sistema deve permitir reenvio do código.
- **RF-07:** O sistema deve impedir login de usuário não verificado.
- **RF-08:** O sistema deve manter sessão e permitir logout.
- **RF-09:** O sistema deve permitir promoção de administrador por variável de ambiente.

### 6.2 Pokédex

- **RF-10:** O sistema deve buscar Pokémon por nome ou ID.
- **RF-11:** O sistema deve exibir nome, ID, tipos, altura, peso e sprites.
- **RF-12:** O sistema deve exibir estatísticas base e total.
- **RF-13:** O sistema deve exibir os dados completos em JSON.
- **RF-14:** O sistema deve usar cache local para evitar chamadas repetidas.
- **RF-15:** O sistema deve registrar termos buscados.

### 6.3 Calculadora

- **RF-16:** O sistema deve permitir selecionar um tipo atacante.
- **RF-17:** O sistema deve permitir selecionar um ou mais tipos defensores.
- **RF-18:** O sistema deve calcular o multiplicador de efetividade.
- **RF-19:** O sistema deve exibir o resultado sem recarregar a página.
- **RF-20:** O sistema deve validar ausência de tipos.

### 6.4 Montador

- **RF-21:** O sistema deve montar times de até 6 Pokémon.
- **RF-22:** O sistema deve permitir travar posições.
- **RF-23:** O sistema deve permitir filtrar por tipo.
- **RF-24:** O sistema deve exibir o time montado com sprites e estatísticas.
- **RF-25:** O sistema deve exibir relatório de cobertura, sinergia e tanque.

### 6.5 Avaliador

- **RF-26:** O sistema deve exigir exatamente 6 Pokémon.
- **RF-27:** O sistema deve rejeitar Pokémon inexistentes e duplicados.
- **RF-28:** O sistema deve calcular pontuação de 0 a 100.
- **RF-29:** O sistema deve exibir cobertura, fraquezas compartilhadas e resistências em comum.

### 6.6 Meu Time

- **RF-30:** O sistema deve permitir adicionar até 6 Pokémon ao time pessoal.
- **RF-31:** O sistema deve permitir remover Pokémon individualmente.
- **RF-32:** O sistema deve permitir limpar todo o time.
- **RF-33:** O sistema deve persistir o time no SQLite.
- **RF-34:** O sistema deve permitir selecionar até 4 golpes por Pokémon.
- **RF-35:** O sistema deve validar compatibilidade e duplicidade de golpes.
- **RF-36:** O sistema deve impedir acesso ao time de outro usuário.

### 6.7 Administração e analytics

- **RF-37:** O sistema deve registrar visualizações de páginas HTML.
- **RF-38:** O sistema deve ignorar assets estáticos e APIs no registro de páginas.
- **RF-39:** O sistema deve exibir total de acessos, usuários e times.
- **RF-40:** O sistema deve exibir top 5 buscas, Pokémon e páginas.
- **RF-41:** O sistema deve restringir `/relatorios` a administradores.

### 6.8 Interface

- **RF-42:** O sistema deve oferecer tema claro e escuro.
- **RF-43:** O sistema deve salvar a preferência de tema.
- **RF-44:** O sistema deve oferecer tradução PT/EN/ES.
- **RF-45:** O sistema deve ser responsivo.
- **RF-46:** O sistema deve incluir recursos básicos de acessibilidade.

---

## 7. Requisitos não funcionais

- **RNF-01:** A aplicação deve ser escrita em Python 3.10+.
- **RNF-02:** O backend deve usar Flask 3+.
- **RNF-03:** O frontend deve usar Jinja2, CSS e JavaScript vanilla.
- **RNF-04:** O banco deve ser SQLite e criado automaticamente na primeira execução.
- **RNF-05:** O acesso à PokéAPI deve usar cache local.
- **RNF-06:** O cálculo de efetividade deve ser local e instantâneo.
- **RNF-07:** A montagem gulosa deve responder em poucos segundos em condições normais.
- **RNF-08:** A interface deve funcionar em desktop e dispositivos móveis.
- **RNF-09:** Senhas não devem ser armazenadas em texto plano.
- **RNF-10:** O sistema deve tratar falhas de rede da PokéAPI sem quebrar a aplicação.
- **RNF-11:** O sistema deve manter contraste adequado nos temas claro e escuro.
- **RNF-12:** O sistema deve registrar analytics sem interromper a requisição principal.
- **RNF-13:** O arquivo `.env` não deve ser versionado.
- **RNF-14:** O sistema deve usar parâmetros SQL para evitar injeção.
- **RNF-15:** O sistema deve validar propriedade de recursos nas APIs autenticadas.

---

## 8. Conteúdo fora do escopo atual

Os itens abaixo não fazem parte da versão implementada:

- batalhas simuladas ou cálculo de dano completo;
- sugestão de golpes por STAB ou função competitiva;
- curadoria de habilidades passivas;
- exportação de times para Showdown;
- compartilhamento de times por link;
- histórico versionado de times;
- recuperação de senha;
- autenticação OAuth;
- aplicativo mobile nativo;
- painel administrativo para editar usuários;
- notificações em tempo real;
- integração com banco de dados de produção.

---

## 9. Backlog evolutivo

| Funcionalidade | Descrição | Complexidade |
|---|---|---|
| Hash com salt | Substituir SHA-256 por `bcrypt`, `scrypt` ou `argon2`. | Média |
| Proteção CSRF | Adicionar tokens nos formulários e APIs. | Média |
| Rate limiting | Limitar tentativas de login e buscas. | Média |
| Recuperação de senha | Fluxo de redefinição por e-mail. | Média |
| Exportação de time | Exportar em formato Showdown. | Baixa |
| Compartilhamento de time | Link ou código público. | Média |
| Histórico de times | Versionamento de alterações. | Média |
| Sugestão de golpes | Recomendação por STAB e cobertura. | Alta |
| Catálogo completo no montador | Avaliar todos os Pokémon com poda/paralelismo. | Alta |
| Testes automatizados | Testes unitários e de integração. | Média |
| Melhorias de analytics | Gráficos, filtros por período e exportação. | Média |
| i18n completa | Cobertura de todos os textos e mensagens do backend. | Média |

---

## 10. Estrutura do projeto

```text
desenweb-main/
├── back end/
│   ├── app.py
│   ├── app_cli.py
│   ├── requirements.txt
│   ├── core/
│   │   ├── database.py
│   │   ├── email_service.py
│   │   ├── evaluator.py
│   │   ├── move_service.py
│   │   ├── pokeapi_client.py
│   │   ├── stat_style.py
│   │   ├── team_builder.py
│   │   └── type_chart.py
│   └── data/
│       ├── type_matrix.json
│       └── cache/
├── front end/
│   ├── templates/
│   └── static/
├── doc/
│   ├── arquitetura_kit_pokemon.md
│   ├── escopo_projeto_kit_pokemon.md
│   └── requisitos_usuarios.md
└── README.md
```

---

## 11. Cronograma de referência

```text
Etapa 1 - Estrutura Flask, layout base e navegação
Etapa 2 - Cliente PokéAPI, cache e Pokédex
Etapa 3 - Matriz de tipos e calculadora
Etapa 4 - Avaliador e montador guloso
Etapa 5 - Autenticação, verificação de e-mail e SQLite
Etapa 6 - Meu Time, golpes e refinamentos de interface
Etapa 7 - Analytics, relatórios administrativos e documentação
```

O cronograma representa a ordem lógica de implementação, não datas rígidas.

---

## 12. Critérios de aceitação

- O usuário consegue criar conta, verificar e-mail e fazer login.
- O usuário autenticado consegue buscar Pokémon e visualizar estatísticas.
- A calculadora retorna o multiplicador correto para combinações simples e duplas.
- O montador gera times de até 6 membros respeitando travas e filtros.
- O avaliador exige 6 Pokémon e exibe pontuação e detalhes.
- O usuário consegue adicionar, remover e limpar o time pessoal.
- O usuário consegue salvar até 4 golpes compatíveis por Pokémon.
- O administrador acessa `/relatorios` e visualiza os rankings.
- O tema e o idioma podem ser alternados e persistem no navegador.
- A aplicação inicia sem erros e cria o banco automaticamente.

---

## 13. Riscos e mitigação

| Risco | Impacto | Mitigação |
|---|---|---|
| Indisponibilidade da PokéAPI | Busca e montagem falham | Cache local e mensagens de erro. |
| Lentidão no carregamento de golpes | Modal demora | Cache, paralelismo e fallback. |
| SMTP não configurado | Usuário não recebe código | Código no console em modo debug. |
| Crescimento do cache | Consumo de disco | Cache pode ser apagado com segurança. |
| Hash sem salt | Segurança insuficiente | Migrar para algoritmo com salt. |
| Ausência de testes automatizados | Regressões | Adicionar suíte de testes. |
| Lista curada no montador | Menos variedade | Evoluir para catálogo completo com poda. |

---

## 14. Referências

- Flask: <https://flask.palletsprojects.com/>
- Jinja2: <https://jinja.palletsprojects.com/>
- SQLite: <https://www.sqlite.org/docs.html>
- PokéAPI: <https://pokeapi.co/docs/v2>
- MDN Web Docs: <https://developer.mozilla.org/>

---

## 15. Créditos

Projeto acadêmico desenvolvido por **Roseane Vilela de Sousa** e **Vanessa Gabriela Araújo Câmara**.
