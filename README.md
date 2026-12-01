# PC do Treinador

Aplicação web acadêmica para consulta de Pokémon, cálculo de efetividade de tipos, montagem e avaliação de equipes, gerenciamento de time pessoal e acompanhamento de estatísticas de acesso.

O frontend é renderizado no servidor com **Flask + Jinja2**, estilizado com **CSS puro** e enriquecido com **JavaScript vanilla**. Os dados são persistidos em **SQLite** e os dados de Pokémon vêm da **PokéAPI**.

> **Repositório:** [https://github.com/roseanes-hue/desenweb.git](https://github.com/roseanes-hue/desenweb.git)

---

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Tecnologias](#tecnologias)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Como executar](#como-executar)
- [Configuração do ambiente](#configuração-do-ambiente)
- [Banco de dados](#banco-de-dados)
- [Rotas da aplicação](#rotas-da-aplicação)
- [API interna](#api-interna)
- [Administração e analytics](#administração-e-analytics)
- [Temas, idiomas e acessibilidade](#temas-idiomas-e-acessibilidade)
- [Limitações e observações](#limitações-e-observações)
- [Créditos](#créditos)

---

## Visão geral

O **PC do Treinador** reúne, em uma única interface web, ferramentas para treinadores Pokémon:

- autenticação com verificação de e-mail em duas etapas;
- Pokédex com sprites, tipos e estatísticas base;
- calculadora de efetividade entre os 18 tipos;
- montador automático de times com algoritmo guloso;
- avaliador de cobertura ofensiva, sinergia defensiva e tanque;
- gerenciamento de time pessoal com até 6 Pokémon e até 4 golpes por Pokémon;
- painel administrativo de relatórios com métricas de acesso, buscas e páginas.

A aplicação é executada como um servidor Flask local. O banco SQLite é criado automaticamente na primeira execução.

---

## Funcionalidades

### Autenticação e conta

- Cadastro com nome de usuário, e-mail, senha e confirmação de senha.
- Validação de username/e-mail únicos e senha com no mínimo 6 caracteres.
- Verificação obrigatória de e-mail por código de 6 dígitos.
- Reenvio de código de verificação.
- Login com sessão Flask e logout.
- Senhas armazenadas como hash SHA-256.
- Promoção automática de administrador por variáveis de ambiente.

### Pokédex

- Busca por nome ou número da Pokédex.
- Exibição de sprite normal e shiny.
- Tipos, altura, peso e estatísticas base.
- Barras de estatísticas com cores por faixa de valor e total.
- Visualização dos dados completos em JSON.
- Cache local em JSON para reduzir chamadas à PokéAPI.

### Calculadora de tipos

- Seleção de um tipo atacante e de um ou mais tipos defensores.
- Cálculo de multiplicadores como `0x`, `0,25x`, `0,5x`, `1x`, `2x` e `4x`.
- Resultado calculado via API interna e exibido sem recarregar a página.

### Montador de times

- Montagem automática de até 6 Pokémon.
- Travamento de posições com Pokémon específicos.
- Filtro por um ou mais tipos.
- Algoritmo guloso baseado em ganho de cobertura, penalidade de fraquezas compartilhadas e índice de tanque.
- Relatório do time gerado com pontuação, tipos cobertos, fraquezas compartilhadas e tanque médio.

### Avaliador de times

- Avaliação de uma equipe com exatamente 6 Pokémon.
- Verificação de Pokémon inexistentes e duplicados.
- Pontuação de 0 a 100.
- Cobertura ofensiva contra os 18 tipos.
- Fraquezas e resistências em comum.
- Índice médio de tanque.

### Meu Time

- Área protegida por login.
- Time pessoal de até 6 Pokémon por usuário.
- Adição, remoção individual e limpeza completa do time.
- Persistência em SQLite com sprite, tipos, estatísticas e golpes.
- Gerenciamento de até 4 golpes por Pokémon.
- Modal de busca de golpes compatíveis com a versão/grupo de versão do Pokémon.
- Revalidação automática de golpes salvos quando o pool compatível muda.

### Relatórios administrativos

Disponível apenas para usuários administradores em `/relatorios`:

- total de visualizações de páginas;
- total de usuários cadastrados;
- total de usuários com time;
- top 5 termos buscados;
- top 5 Pokémon mais adicionados;
- top 5 páginas mais acessadas.

As visualizações de páginas HTML são registradas automaticamente por um hook `after_request`, excluindo arquivos estáticos e endpoints de API. Buscas na Pokédex geram eventos próprios do tipo `search`.

### Interface

- Layout responsivo com barra lateral.
- Tema claro e tema escuro, com preferência salva no navegador.
- Seletor de idioma Português, Inglês e Espanhol.
- Componentes acessíveis: skip link, rótulos, foco visível, ARIA e navegação por teclado.
- Rodapé com autoria e links de contato das desenvolvedoras.

---

## Tecnologias

### Backend

- **Python 3.10+**
- **Flask 3+** — rotas, sessões, templates e respostas JSON.
- **SQLite** — persistência local de usuários, times e eventos de analytics.
- **Requests** — consumo da PokéAPI.
- **smtplib / email.mime** — envio do código de verificação por e-mail.
- **hashlib** — hash SHA-256 das senhas.
- **secrets** — geração de códigos de verificação.
- **ThreadPoolExecutor** — carregamento paralelo dos detalhes de golpes.
- **JSON local** — cache de Pokémon, golpes e movepools.

### Frontend

- **Jinja2** — templates server-side.
- **HTML5 + CSS3** — layout, temas e responsividade.
- **JavaScript vanilla** — modal de golpes, calculadora assíncrona, alternância de tema, traduções e interações.
- **SVG sprite** — ícones inline.

### Integrações externas

- **PokéAPI** — `https://pokeapi.co/api/v2`
- **SMTP** — envio de e-mails de verificação.

---

## Estrutura do projeto

```text
desenweb-main/
├── back end/                          # Servidor Flask e regras de negócio
│   ├── app.py                         # Ponto de entrada e rotas Flask
│   ├── app_cli.py                     # Menu CLI opcional para testes rápidos
│   ├── requirements.txt               # Dependências Python
│   ├── .env                           # Variáveis locais (não versionar)
│   ├── pokemon_app.db                 # Banco SQLite (gerado em runtime)
│   ├── core/
│   │   ├── __init__.py                # Exporta funções do núcleo
│   │   ├── database.py                # SQLite, autenticação, times e analytics
│   │   ├── email_service.py           # Envio de e-mail via SMTP
│   │   ├── evaluator.py               # Cobertura, sinergia e tanque
│   │   ├── move_service.py            # Movepools e golpes do time
│   │   ├── pokeapi_client.py          # Cliente PokéAPI e cache JSON
│   │   ├── stat_style.py              # Cores e formatação de estatísticas
│   │   ├── team_builder.py            # Algoritmo guloso de montagem
│   │   └── type_chart.py              # Matriz de efetividade dos 18 tipos
│   ├── data/
│   │   ├── type_matrix.json           # Matriz local de tipos
│   │   └── cache/                     # Cache PokéAPI (gerado em runtime)
│   ├── init_db.py                     # Script auxiliar de inspeção do banco
│   ├── add_analytics_table.py         # Script legado de criação de analytics
│   ├── examine.py                     # Script auxiliar de inspeção
│   ├── test_api.py                    # Teste manual de API
│   ├── fix_auth.py / fix_auth2.py     # Scripts legados de correção
│   ├── fix_templates.py               # Script legado de correção
│   ├── database.py                    # Cópia legada (não usada por app.py)
│   ├── app.py.bak                     # Backup antigo
│   ├── server.log                     # Log local
│   └── server.err.log                 # Log de erros local
├── front end/
│   ├── templates/
│   │   ├── base.html                  # Layout, navegação, temas, i18n e rodapé
│   │   ├── login.html                 # Login e cadastro
│   │   ├── verify.html                # Verificação de e-mail
│   │   ├── pokedex.html               # Pokédex
│   │   ├── calculator.html            # Calculadora de tipos
│   │   ├── builder.html               # Montador de times
│   │   ├── evaluator.html             # Avaliador de times
│   │   ├── my_team.html               # Meu Time e modal de golpes
│   │   └── relatorios.html            # Painel administrativo
│   └── static/
│       ├── style.css                  # Estilos, temas e responsividade
│       ├── app.js                     # Modal e salvamento de golpes
│       ├── i18n.js                    # Traduções PT/EN/ES
│       └── vendor/
│           └── chart.umd.min.js       # Biblioteca vendorizada
├── doc/
│   ├── arquitetura_kit_pokemon.md
│   ├── escopo_projeto_kit_pokemon.md
│   └── requisitos_usuarios.md
└── README.md
```

> **Observação:** os scripts `fix_*`, `examine.py`, `init_db.py`, `add_analytics_table.py`, `back end/database.py` e `app.py.bak` são auxiliares/legados. O fluxo principal usa `back end/app.py` e os módulos de `back end/core/`.

---

## Como executar

### Pré-requisitos

- Python 3.10 ou superior.
- Conexão com a internet para consultar a PokéAPI.
- Conta SMTP configurada se quiser enviar códigos de verificação reais por e-mail.

### 1. Criar e ativar o ambiente virtual

No Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

No Linux/macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar as dependências

```powershell
pip install -r "back end/requirements.txt"
```

### 3. Configurar o `.env`

Crie o arquivo `back end/.env` com as variáveis descritas em [Configuração do ambiente](#configuração-do-ambiente).

Para desenvolvimento local sem SMTP, use:

```env
FLASK_DEBUG=1
SECRET_KEY=uma-chave-local-fixa
```

Com `FLASK_DEBUG=1`, o código de verificação é exibido no console do servidor quando o SMTP não estiver configurado ou falhar.

### 4. Iniciar a aplicação

A partir da raiz do projeto:

```powershell
.\venv\Scripts\python.exe "back end\app.py"
```

Ou, entrando na pasta do backend:

```powershell
cd "back end"
..\venv\Scripts\python.exe app.py
```

A aplicação fica disponível em:

```text
http://127.0.0.1:5000
```

### 5. Acessar

1. Abra o endereço no navegador.
2. Crie uma conta na aba **Criar conta**.
3. Informe o código de 6 dígitos recebido por e-mail ou exibido no console em modo debug.
4. Faça login e utilize os módulos.

### Menu CLI opcional

O projeto mantém um menu de terminal para testes rápidos de Pokédex, calculadora e montador:

```powershell
.\venv\Scripts\python.exe "back end\app_cli.py"
```

---

## Configuração do ambiente

O arquivo `back end/.env` é lido automaticamente por `back end/app.py` e por `back end/core/email_service.py`.

| Variável | Obrigatória | Descrição |
|---|---|---|
| `SMTP_SERVER` | Para envio de e-mail | Servidor SMTP, por exemplo `smtp.gmail.com`. |
| `SMTP_PORT` | Para envio de e-mail | Porta SMTP. A aplicação usa SSL na porta `465` e STARTTLS nas demais. |
| `SMTP_EMAIL` | Para envio de e-mail | Conta remetente. |
| `SMTP_PASSWORD` | Para envio de e-mail | Senha de aplicativo do provedor. |
| `ADMIN_USERNAME` | Opcional | Promove o usuário existente com esse username a administrador na inicialização. |
| `ADMIN_EMAIL` | Opcional | Promove o usuário existente com esse e-mail a administrador na inicialização. |
| `SECRET_KEY` | Recomendada | Chave de sessão do Flask. Se ausente, usa um valor de desenvolvimento. |
| `FLASK_DEBUG` | Opcional | `1` ativa debug e impressão de códigos de verificação no console. |

### Exemplo de `.env`

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=seu_email@gmail.com
SMTP_PASSWORD=sua_senha_de_app
ADMIN_USERNAME=seu_usuario_admin
ADMIN_EMAIL=seu_email_admin@exemplo.com
SECRET_KEY=troque-por-uma-chave-forte
FLASK_DEBUG=1
```

> **Gmail:** use uma senha de app, não a senha normal da conta. Ative a verificação em duas etapas e gere a senha em <https://myaccount.google.com/apppasswords>.

> **Segurança:** não versionar o `.env`. O `.gitignore` já prevê `.env`, bancos `*.db`, caches e logs.

---

## Banco de dados

O banco `back end/pokemon_app.db` é criado automaticamente por `init_database()` na inicialização do app. As migrações de colunas são feitas de forma idempotente com `ALTER TABLE`.

### `users`

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER PK | Identificador do usuário. |
| `username` | TEXT UNIQUE | Nome de usuário. |
| `email` | TEXT UNIQUE | E-mail do usuário. |
| `password_hash` | TEXT | Hash SHA-256 da senha. |
| `is_verified` | INTEGER | `1` quando o e-mail foi verificado. |
| `verification_code` | TEXT | Código temporário de 6 dígitos. |
| `is_admin` | INTEGER | `1` para administradores. |

### `teams`

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER PK | Identificador da linha do time. |
| `user_id` | INTEGER FK | Referência ao usuário. |
| `pokemon_name` | TEXT | Nome do Pokémon. |
| `sprite_url` | TEXT | URL do sprite. |
| `stats` | TEXT | JSON com as estatísticas base. |
| `pokemon_id` | INTEGER | ID nacional do Pokémon. |
| `types` | TEXT | JSON com os tipos. |
| `moves` | TEXT | JSON com até 4 golpes; `null` representa slot vazio. |
| `moves_version_group` | TEXT | Grupo de versão usado para o movepool. |
| `created_at` | TIMESTAMP | Data de criação. |

### `analytics_events`

| Coluna | Tipo | Descrição |
|---|---|---|
| `id` | INTEGER PK | Identificador do evento. |
| `event_type` | TEXT | `page_view`, `search`, `team_add` ou `team_remove`. |
| `page_url` | TEXT | Caminho acessado ou referência da ação. |
| `search_term` | TEXT | Termo buscado, quando aplicável. |
| `pokemon_name` | TEXT | Pokémon relacionado, quando aplicável. |
| `user_id` | INTEGER | Usuário relacionado, quando aplicável. |
| `created_at` | TIMESTAMP | Data do evento. |

---

## Rotas da aplicação

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| GET | `/` | Público | Redireciona para login ou dashboard. |
| GET | `/dashboard` | Autenticado | Redireciona para a Pokédex. |
| GET/POST | `/login` | Público | Tela e processamento de login. |
| GET/POST | `/register` | Público | Cadastro de usuário. |
| GET/POST | `/verify-email` | Público | Verificação do código de e-mail. |
| POST | `/resend-verification` | Público | Reenvio do código de verificação. |
| GET | `/pokedex` | Autenticado | Busca de Pokémon. |
| GET/POST | `/calculator` | Público | Calculadora de tipos. |
| GET/POST | `/my-team` | Autenticado | Gerenciamento do time pessoal. |
| GET/POST | `/evaluator` | Público | Avaliação de times. |
| GET/POST | `/builder` | Público | Montagem automática de times. |
| GET | `/logout` | Autenticado | Encerra a sessão. |
| GET | `/relatorios` | Administrador | Painel de relatórios e analytics. |

---

## API interna

As rotas de API retornam JSON e são usadas pelo frontend.

| Método | Rota | Acesso | Descrição |
|---|---|---|---|
| GET | `/api/my-team` | Autenticado | Retorna o snapshot do time do usuário. |
| GET | `/api/my-team/<team_id>/moves` | Autenticado | Retorna o movepool compatível e os golpes salvos do Pokémon. |
| POST | `/api/my-team/<team_id>/moves` | Autenticado | Salva até 4 golpes no Pokémon do time. |
| GET | `/api/pokemon/<name_or_id>/moves` | Público | Retorna o movepool de um Pokémon. |
| GET | `/api/types` | Público | Lista os 18 tipos disponíveis. |
| GET | `/api/calculate-effectiveness` | Público | Calcula o multiplicador de efetividade. |
| POST | `/api/evaluate-team` | Público | Avalia uma equipe com 6 Pokémon. |

### Exemplo de cálculo de efetividade

```http
GET /api/calculate-effectiveness?atk_type=water&def_types=fire,ground
```

Resposta:

```json
{
  "success": true,
  "mult": 4.0,
  "mult_label": "Super efetivo"
}
```

### Exemplo de salvamento de golpes

```http
POST /api/my-team/12/moves
Content-Type: application/json

{
  "moves": [85, null, 87, 92]
}
```

Cada posição representa um slot de 0 a 3. `null` mantém o slot vazio. O backend valida se o golpe pertence ao movepool compatível e impede duplicatas.

---

## Administração e analytics

Para tornar um usuário administrador:

1. Cadastre e verifique o usuário.
2. Defina `ADMIN_USERNAME` ou `ADMIN_EMAIL` no `back end/.env`.
3. Reinicie o servidor Flask.
4. Acesse `/relatorios` com esse usuário.

O painel exibe:

- **Total de Acessos:** quantidade de eventos `page_view`.
- **Total de Usuários:** quantidade de linhas em `users`.
- **Times Montados:** quantidade de usuários distintos com pelo menos um Pokémon em `teams`.
- **Top 5 Termos Mais Buscados:** eventos `search`.
- **Top 5 Pokémon Mais Adicionados:** contagem por `pokemon_name` em `teams`.
- **Top 5 Páginas Mais Acessadas:** eventos `page_view`.

O hook `track_page_view` registra requisições `GET` com status `200` e conteúdo `text/html`, ignorando `static` e endpoints que começam com `api_`. Adicionar e remover Pokémon geram eventos `team_add` e `team_remove`, que não entram na contagem de visualizações de páginas.

---

## Temas, idiomas e acessibilidade

- O tema é controlado pelo atributo `data-theme` em `<html>` e salvo em `localStorage` com a chave `kit-pokemon-theme`.
- Na primeira visita, o tema segue `prefers-color-scheme`.
- O seletor de idioma suporta **Português (pt)**, **Inglês (en)** e **Espanhol (es)**.
- As traduções são aplicadas por `front end/static/i18n.js` a partir de um dicionário central.
- O layout inclui skip link, navegação por teclado, rótulos ARIA, foco visível e contraste adequado nos temas claro e escuro.
- A paleta principal usa azul (`#2563EB` no tema claro e `#93C5FD` no tema escuro), com cores específicas para os tipos Pokémon.

---

## Limitações e observações

- Projeto acadêmico; não deve ser usado em produção sem revisão de segurança.
- As senhas usam SHA-256 sem salt. Para produção, usar `bcrypt`, `scrypt` ou `argon2`.
- A aplicação não implementa CSRF, rate limiting, recuperação de senha nem bloqueio por tentativas de login.
- O fallback de `SECRET_KEY` é apenas para desenvolvimento.
- O montador guloso considera uma lista fixa de Pokémon populares, não todos os Pokémon da PokéAPI.
- A cobertura e a sinergia são heurísticas simplificadas, não simulações completas de batalha.
- O cache local cresce em `back end/data/cache/` e pode ser apagado com segurança.
- Não há suíte automatizada de testes; a validação é manual pelos fluxos da interface.
- Arquivos como `app.py.bak`, `fix_auth.py`, `fix_auth2.py`, `fix_templates.py`, `examine.py`, `init_db.py`, `add_analytics_table.py`, `test_api.py` e `back end/database.py` são auxiliares/legados e não fazem parte do fluxo principal.
- A biblioteca `chart.umd.min.js` está vendorizada, mas os gráficos atuais são renderizados com HTML/CSS.

---

## Créditos

Projeto acadêmico desenvolvido por:

- **Roseane Vilela de Sousa**
- **Vanessa Gabriela Araújo Câmara**

Dados de Pokémon fornecidos pela [PokéAPI](https://pokeapi.co/).

Repositório: [https://github.com/roseanes-hue/desenweb.git](https://github.com/roseanes-hue/desenweb.git)
