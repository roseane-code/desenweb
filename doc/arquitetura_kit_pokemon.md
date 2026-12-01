# Arquitetura do Projeto: PC do Treinador

**Projeto:** PC do Treinador  
**Versão do documento:** 2.0  
**Última atualização:** Dezembro de 2026  
**Criadoras:** Roseane Vilela de Sousa e Vanessa Gabriela Araújo Câmara  
**Stack principal:** Python 3.10+, Flask 3+, Jinja2, JavaScript vanilla, SQLite e PokéAPI

---

## 1. Visão geral

O **PC do Treinador** é uma aplicação web monolítica modular. O servidor Flask concentra o roteamento, a autenticação, a renderização dos templates e as APIs internas em JSON. O frontend é entregue pelo próprio Flask por meio de templates Jinja2 e arquivos estáticos em CSS e JavaScript.

A aplicação não usa SPA nem framework JavaScript. As páginas são renderizadas no servidor e alguns fluxos são enriquecidos com `fetch`:

- cálculo de efetividade na calculadora;
- carregamento e salvamento de golpes no Meu Time;
- alternância de tema;
- tradução de interface no navegador.

O banco de dados é SQLite, acessado diretamente por `sqlite3`, sem ORM. Os dados de Pokémon vêm da PokéAPI e são armazenados em cache JSON local.

---

## 2. Diagrama de arquitetura

```text
+--------------------------------------------------------------------------+
|                              NAVEGADOR                                   |
|                                                                          |
|  HTML renderizado por Jinja2  +  CSS  +  JavaScript vanilla              |
|  - base.html, login.html, pokedex.html, calculator.html, builder.html    |
|  - evaluator.html, my_team.html, relatorios.html, verify.html            |
|  - style.css, app.js, i18n.js                                            |
+------------------------------------+-------------------------------------+
                                     |
                                     | HTTP/HTTPS
                                     v
+--------------------------------------------------------------------------+
|                         BACKEND FLASK (back end/app.py)                  |
|                                                                          |
|  Rotas de página            Rotas de API             Infraestrutura      |
|  - /login                   - /api/my-team           - sessão Flask      |
|  - /register                - /api/my-team/<id>/...  - flash messages    |
|  - /verify-email            - /api/pokemon/...       - login_required    |
|  - /pokedex                 - /api/types             - admin_required    |
|  - /calculator              - /api/calculate-...     - context processor |
|  - /builder                 - /api/evaluate-team     - after_request     |
|  - /evaluator                                        - tratamento de erro|
|  - /my-team                                                              |
|  - /relatorios                                                           |
+------------------------------------+-------------------------------------+
                                     |
          +--------------------------+--------------------------+
          |                          |                          |
          v                          v                          v
+-------------------+      +-------------------+      +-------------------+
|  DOMÍNIO / CORE   |      |   PERSISTÊNCIA    |      |   INTEGRAÇÕES     |
|                   |      |                   |      |                   |
| type_chart.py     |      | database.py       |      | pokeapi_client.py |
| evaluator.py      |      | SQLite            |      | PokéAPI REST      |
| team_builder.py   |      | pokemon_app.db    |      | cache JSON local  |
| stat_style.py     |      |                   |      |                   |
| move_service.py   |      |                   |      | email_service.py  |
|                   |      |                   |      | SMTP              |
+-------------------+      +-------------------+      +-------------------+
```

### Princípio central

A camada de apresentação não implementa regras de negócio. Ela captura entradas, exibe dados e chama rotas Flask. Cálculos de tipos, avaliação de times, montagem gulosa, autenticação, persistência e analytics ficam no backend.

---

## 3. Organização do repositório

```text
desenweb-main/
├── back end/
│   ├── app.py
│   ├── app_cli.py
│   ├── requirements.txt
│   ├── core/
│   │   ├── __init__.py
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
└── README.md
```

O `app.py` configura o Flask com caminhos absolutos para `front end/templates` e `front end/static`, permitindo executar o servidor a partir da raiz do repositório ou da pasta `back end`.

---

## 4. Componentes e responsabilidades

### 4.1 `back end/app.py`

Responsabilidades:

- criar a aplicação Flask;
- carregar o arquivo `.env` sem depender de `python-dotenv`;
- definir `SECRET_KEY` e modo debug;
- inicializar o banco com `init_database()`;
- definir decorators `login_required` e `admin_required`;
- injetar dados da sessão nos templates;
- registrar visualizações de páginas com `after_request`;
- expor rotas de página e rotas de API;
- centralizar mensagens com `flash`;
- renderizar templates Jinja2.

O módulo usa uma aplicação global `app`, sem application factory e sem blueprints.

### 4.2 `back end/core/database.py`

Responsabilidades:

- abrir conexões SQLite com `row_factory = sqlite3.Row`;
- criar e migrar as tabelas `users`, `teams` e `analytics_events`;
- cadastrar, autenticar e verificar usuários;
- gerar e reenviar códigos de verificação;
- promover administradores por variável de ambiente;
- persistir e consultar o time pessoal;
- atualizar golpes e metadados dos Pokémon do time;
- registrar eventos de analytics;
- calcular estatísticas do painel `/relatorios`.

As senhas são armazenadas como SHA-256. Não há ORM; as consultas são SQL direto com parâmetros.

### 4.3 `back end/core/pokeapi_client.py`

Responsabilidades:

- buscar Pokémon por nome ou ID;
- normalizar nome, ID, tipos, estatísticas, sprites, altura e peso;
- buscar detalhes de golpes;
- montar movepools compatíveis por grupo de versão;
- manter cache JSON em `back end/data/cache/`;
- paralelizar a busca de detalhes de golpes com `ThreadPoolExecutor`;
- priorizar grupos de versão do mais novo para o mais antigo.

O cache reduz chamadas repetidas à PokéAPI. Arquivos de cache podem ser apagados sem perda de dados persistidos no banco.

### 4.4 `back end/core/type_chart.py`

Responsabilidades:

- carregar `data/type_matrix.json`;
- listar os 18 tipos em `ALL_TYPES`;
- calcular o multiplicador de um tipo atacante contra um ou mais tipos defensores;
- derivar fraquezas, resistências e imunidades.

A matriz é carregada uma vez por processo e mantida em memória.

### 4.5 `back end/core/evaluator.py`

Responsabilidades:

- calcular cobertura ofensiva contra os 18 tipos;
- contar tipos cobertos;
- calcular sinergia defensiva, incluindo fraquezas, resistências e imunidades;
- contar fraquezas compartilhadas;
- calcular índice de tanque (`HP + Defesa + Defesa Especial`);
- produzir pontuação de 0 a 100 e detalhes para a interface.

A pontuação combina:

- até 40 pontos de cobertura ofensiva;
- até 30 pontos de sinergia defensiva;
- até 30 pontos de tanque médio.

### 4.6 `back end/core/team_builder.py`

Responsabilidades:

- implementar o algoritmo guloso de montagem;
- respeitar Pokémon travados pelo usuário;
- aplicar filtro por tipo;
- pontuar candidatos por ganho de cobertura, penalidade de sinergia e tanque;
- montar times de até 6 membros.

O algoritmo usa uma lista curada de Pokémon populares (`POPULAR_POKEMON`), não o catálogo completo da PokéAPI.

### 4.7 `back end/core/move_service.py`

Responsabilidades:

- obter o movepool compatível de um Pokémon do time;
- revalidar golpes salvos contra o pool atual;
- remover golpes que deixaram de ser compatíveis;
- preservar slots vazios (`null`) para manter a posição escolhida;
- salvar até 4 golpes por Pokémon;
- impedir golpes duplicados;
- montar o snapshot do time para a API.

### 4.8 `back end/core/stat_style.py`

Responsabilidades:

- definir cores de estatísticas por faixa;
- formatar rótulos de multiplicadores;
- calcular faixas mínimas e máximas de atributos;
- fornecer utilitários legados de renderização para Streamlit.

O template atual da Pokédex usa `get_stat_color` por meio do context processor. As funções `render_stat_row` e `inject_stat_css` são legadas.

### 4.9 `back end/core/email_service.py`

Responsabilidades:

- ler as configurações SMTP do `.env`;
- verificar se o SMTP está configurado;
- enviar o código de verificação em texto simples;
- usar SSL na porta 465 e STARTTLS nas demais portas.

### 4.10 `back end/app_cli.py`

Menu de terminal opcional para testar Pokédex, calculadora e montador. Não participa do fluxo web e não usa autenticação nem banco.

### 4.11 `front end/templates`

- `base.html`: layout principal, navegação lateral, cabeçalho, seletor de idioma, alternância de tema, mensagens flash, ícones SVG, rodapé e scripts globais.
- `login.html`: abas de login e cadastro, validação visual e alternância de visibilidade da senha.
- `verify.html`: entrada do código de 6 dígitos e reenvio.
- `pokedex.html`: busca, card do Pokémon, estatísticas, sprites e visualização JSON.
- `calculator.html`: formulário de tipos, chamada assíncrona e resultado.
- `builder.html`: posições travadas, filtro por tipo, time montado e relatório.
- `evaluator.html`: formulário de 6 Pokémon e relatório de avaliação.
- `my_team.html`: time atual, adição, remoção, limpeza e modal de golpes.
- `relatorios.html`: cards e rankings administrativos.

### 4.12 `front end/static`

- `style.css`: tokens de tema, layout responsivo, componentes, cores de tipos e estados de foco.
- `app.js`: modal de golpes, carregamento de movepool, salvamento e atualização dos slots.
- `i18n.js`: dicionário PT/EN/ES e substituição de textos no DOM.
- `vendor/chart.umd.min.js`: biblioteca vendorizada, atualmente não usada pelos gráficos HTML/CSS.

---

## 5. Rotas e fluxos

### 5.1 Rotas de página

| Método | Rota | Proteção | Responsabilidade |
|---|---|---|---|
| GET | `/` | Pública | Redireciona para login ou dashboard. |
| GET | `/dashboard` | Login | Redireciona para a Pokédex. |
| GET/POST | `/login` | Pública | Autenticação. |
| GET/POST | `/register` | Pública | Cadastro. |
| GET/POST | `/verify-email` | Pública | Verificação do e-mail. |
| POST | `/resend-verification` | Pública | Reenvio do código. |
| GET | `/pokedex` | Login | Busca de Pokémon. |
| GET/POST | `/calculator` | Pública | Calculadora de tipos. |
| GET/POST | `/my-team` | Login | Gerenciamento do time. |
| GET/POST | `/evaluator` | Pública | Avaliação de times. |
| GET/POST | `/builder` | Pública | Montagem de times. |
| GET | `/logout` | Login | Encerramento da sessão. |
| GET | `/relatorios` | Administrador | Analytics. |

### 5.2 Fluxo de uma página autenticada

```text
Navegador
  -> GET /pokedex
  -> Flask verifica a sessão com login_required
  -> app.py consulta core.pokeapi_client
  -> render_template("pokedex.html", ...)
  -> base.html injeta sessão, admin, ícones, tema e i18n
  -> resposta HTML 200
  -> after_request registra page_view em analytics_events
```

### 5.3 Fluxo de busca na Pokédex

```text
GET /pokedex?pokemon=pikachu
  -> log_event("search", search_term="pikachu")
  -> get_pokemon("pikachu")
      -> lê cache JSON, se existir
      -> caso contrário, consulta PokéAPI e grava cache
  -> renderiza card ou mensagem de erro
```

### 5.4 Fluxo da calculadora

```text
Navegador preenche tipos
  -> fetch /api/calculate-effectiveness?atk_type=...&def_types=...
  -> app.py valida parâmetros
  -> type_chart.calculate_effectiveness(...)
  -> resposta JSON { success, mult, mult_label }
  -> JavaScript atualiza o resultado sem recarregar a página
```

O formulário também aceita POST tradicional em `/calculator`, usado como fallback.

### 5.5 Fluxo de adição ao Meu Time

```text
POST /my-team (action=add)
  -> login_required
  -> verifica usuário no banco
  -> verifica limite de 6 Pokémon
  -> get_pokemon(nome_ou_id)
  -> save_team_pokemon(...)
  -> log_event("team_add", ...)
  -> redireciona para /my-team
```

A remoção gera `team_remove`; a limpeza total remove as linhas do usuário.

### 5.6 Fluxo de golpes

```text
Clique em "Pesquisar" ou "Selecionar"
  -> app.js abre o modal
  -> GET /api/my-team/<team_id>/moves
      -> valida sessão e propriedade do time
      -> move_service.get_move_pool_for_team_pokemon(...)
      -> pokeapi_client.get_pokemon_moves(...)
      -> revalida golpes salvos
  -> usuário escolhe um golpe
  -> POST /api/my-team/<team_id>/moves
      -> valida até 4 golpes, compatibilidade e duplicatas
      -> update_team_moves(...)
  -> JavaScript atualiza os slots
```

### 5.7 Fluxo de analytics

```text
Requisição GET concluída com 200 e text/html
  -> after_request track_page_view
  -> ignora static e endpoints api_*
  -> log_event("page_view", page_url=request.path)
```

O painel `/relatorios` consulta `get_analytics_stats()` e exibe totais e rankings.

---

## 6. Modelo de dados

### 6.1 `users`

```text
id                INTEGER PK
username          TEXT UNIQUE NOT NULL
email             TEXT UNIQUE NOT NULL
password_hash     TEXT NOT NULL
is_verified       INTEGER DEFAULT 0
verification_code TEXT
is_admin          INTEGER DEFAULT 0
```

### 6.2 `teams`

```text
id                  INTEGER PK
user_id             INTEGER FK -> users.id
pokemon_name        TEXT NOT NULL
sprite_url          TEXT
stats               TEXT (JSON)
pokemon_id          INTEGER
types               TEXT (JSON)
moves               TEXT (JSON)
moves_version_group TEXT
created_at          TIMESTAMP
```

### 6.3 `analytics_events`

```text
id           INTEGER PK
event_type   TEXT NOT NULL
page_url     TEXT
search_term  TEXT
pokemon_name TEXT
user_id      INTEGER
created_at   TIMESTAMP
```

### 6.4 Tipos de evento

| Evento | Origem | Uso |
|---|---|---|
| `page_view` | `after_request` | Total de acessos e top páginas. |
| `search` | Busca na Pokédex | Top termos buscados. |
| `team_add` | Adição ao time | Auditoria de ações. |
| `team_remove` | Remoção do time | Auditoria de ações. |

---

## 7. API interna

| Método | Rota | Autenticação | Retorno |
|---|---|---|---|
| GET | `/api/my-team` | Sessão | Snapshot do time. |
| GET | `/api/my-team/<team_id>/moves` | Sessão + propriedade | Pool e golpes salvos. |
| POST | `/api/my-team/<team_id>/moves` | Sessão + propriedade | Golpes salvos. |
| GET | `/api/pokemon/<name_or_id>/moves` | Pública | Pool de golpes. |
| GET | `/api/types` | Pública | Lista dos 18 tipos. |
| GET | `/api/calculate-effectiveness` | Pública | Multiplicador. |
| POST | `/api/evaluate-team` | Pública | Pontuação e detalhes. |

As APIs retornam JSON com a chave `success`. Erros usam códigos HTTP adequados, como `400`, `401`, `403`, `404` e `503`.

---

## 8. Autenticação e sessão

### 8.1 Cadastro

1. Usuário envia username, e-mail, senha e confirmação.
2. O backend valida campos, tamanho mínimo da senha e igualdade das senhas.
3. `register_user` gera um código de 6 dígitos e grava o usuário com `is_verified = 0`.
4. O código é enviado por SMTP ou impresso no console em modo debug.
5. O usuário é redirecionado para `/verify-email`.

### 8.2 Verificação

1. O usuário informa o código.
2. `verify_email_code` compara o código armazenado.
3. Em caso de sucesso, define `is_verified = 1` e limpa o código.
4. O login só é permitido para usuários verificados.

### 8.3 Sessão

- A sessão usa o cookie assinado do Flask.
- `session["username"]` indica autenticação.
- `session["is_admin"]` é sincronizado com o banco pelo context processor.
- `login_required` redireciona usuários não autenticados para `/login`.
- `admin_required` valida o usuário no banco e redireciona não administradores para a Pokédex.

### 8.4 Administração

`ADMIN_USERNAME` e `ADMIN_EMAIL` são lidos na inicialização. A função `_apply_admin_from_env()` promove o usuário correspondente, se ele já existir.

---

## 9. Cache e desempenho

### 9.1 Cache de Pokémon

- Arquivo: `back end/data/cache/<nome-ou-id>.json`.
- Conteúdo normalizado: ID, nome, tipos, estatísticas, sprites, altura e peso.
- Se o arquivo existir, a PokéAPI não é chamada.

### 9.2 Cache de golpes

- Detalhes individuais: `move_*.json`.
- Movepools: `movepool_*.json`.
- Versão de cache controlada por `MOVE_CACHE_VERSION`.

### 9.3 Cache da matriz de tipos

- A matriz é carregada uma vez e mantida em memória durante o processo.

### 9.4 Estratégias de desempenho

- `ThreadPoolExecutor` com até 8 workers para detalhes de golpes.
- Cache em disco para reduzir latência e chamadas externas.
- Lista curada de Pokémon no montador para limitar o custo do algoritmo guloso.

---

## 10. Interface, temas e internacionalização

### 10.1 Temas

- O tema é aplicado em `<html data-theme="light|dark">`.
- A preferência fica em `localStorage` na chave `kit-pokemon-theme`.
- Sem preferência salva, o tema segue `prefers-color-scheme`.
- O `<meta name="theme-color">` é atualizado conforme o tema.
- A paleta principal é azul: `#2563EB` no claro e `#93C5FD` no escuro.

### 10.2 Idiomas

- Idiomas suportados: Português, Inglês e Espanhol.
- O dicionário bidirecional fica em `front end/static/i18n.js`.
- A tradução percorre nós de texto e atributos configurados, substituindo termos conhecidos.
- A escolha do idioma é persistida no navegador.

### 10.3 Acessibilidade

- Skip link para o conteúdo principal.
- Navegação lateral com `aria-label`.
- Botões com rótulos e estados ARIA.
- Modal de golpes com foco, `aria-modal`, fechamento por `Esc` e retorno de foco.
- Formulários com `label`, `required`, `inputmode` e mensagens de erro.
- Contraste validado nos temas claro e escuro.

---

## 11. Tratamento de erros

- Entradas inválidas geram mensagens com `flash` e redirecionamento.
- APIs retornam JSON com `success: false` e mensagem descritiva.
- Falhas de rede na PokéAPI retornam `None` ou listas vazias, conforme o contexto.
- `log_event` captura exceções e nunca derruba a aplicação por falha de analytics.
- Erros inesperados no montador são convertidos em mensagem de erro na interface.

---

## 12. Segurança e limitações

### Implementado

- Hash SHA-256 das senhas.
- Sessão assinada com `SECRET_KEY`.
- Verificação de e-mail obrigatória.
- Rotas protegidas por `login_required`.
- Painel administrativo protegido por `admin_required`.
- Validação de propriedade do time nas APIs de golpes.
- Parâmetros SQL com placeholders.
- `.env`, bancos, caches e logs previstos no `.gitignore`.

### Limitações conhecidas

- SHA-256 sem salt não é adequado para produção.
- Não há CSRF, rate limiting, recuperação de senha ou bloqueio por tentativas.
- Não há trilha de auditoria completa para ações administrativas.
- A lista do montador é curada e limitada.
- A avaliação de times é heurística.
- O frontend não é uma SPA e recarrega a página em vários fluxos.
- A biblioteca de gráficos vendorizada não está em uso.

---

## 13. Arquivos auxiliares e legados

Os arquivos abaixo não fazem parte do fluxo principal e podem ser removidos em uma limpeza futura:

- `back end/app.py.bak` — backup antigo.
- `back end/database.py` — cópia legada, sem a estrutura atual de analytics.
- `back end/fix_auth.py`, `back end/fix_auth2.py`, `back end/fix_templates.py` — scripts de correção.
- `back end/init_db.py`, `back end/examine.py`, `back end/add_analytics_table.py` — scripts auxiliares de inspeção/criação.
- `back end/test_api.py` — teste manual.
- `back end/server.log`, `back end/server.err.log` — logs locais.
- `front end/static/vendor/chart.umd.min.js` — biblioteca vendorizada sem uso atual.

O fluxo oficial é: `back end/app.py` → `back end/core/*` → `back end/pokemon_app.db` e `back end/data/`.

---

## 14. Diretrizes de evolução

1. Manter regras de negócio em `core/`, nunca nos templates.
2. Criar novas rotas de API com validação de entrada e respostas JSON padronizadas.
3. Reutilizar `pokeapi_client` para qualquer acesso à PokéAPI.
4. Manter migrações idempotentes em `init_database`.
5. Preservar acessibilidade e contraste ao alterar o tema.
6. Atualizar o dicionário `i18n.js` ao adicionar textos visíveis.
7. Não versionar `.env`, banco, cache ou logs.
8. Para produção, substituir SHA-256 por hash com salt, adicionar CSRF, rate limiting e uma chave secreta forte.

---

## 15. Créditos

Projeto acadêmico desenvolvido por **Roseane Vilela de Sousa** e **Vanessa Gabriela Araújo Câmara**.

Dados de Pokémon fornecidos pela [PokéAPI](https://pokeapi.co/).
