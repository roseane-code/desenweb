# Levantamento de Requisitos de Usuários

**Projeto:** PC do Treinador  
**Versão do documento:** 2.0  
**Última atualização:** Dezembro de 2026  
**Criadoras:** Roseane Vilela de Sousa e Vanessa Gabriela Araújo Câmara

---

## 1. Objetivo do documento

Este documento descreve os requisitos de usuário do **PC do Treinador** em linguagem de produto, ou seja, o que cada tipo de usuário precisa conseguir fazer na aplicação. Os requisitos técnicos e não funcionais estão detalhados em `escopo_projeto_kit_pokemon.md`, e a organização interna está em `arquitetura_kit_pokemon.md`.

---

## 2. Personas

| Persona | Descrição |
|---|---|
| **Visitante** | Pessoa que acessa a calculadora, o montador e o avaliador sem conta. |
| **Treinador cadastrado** | Usuário verificado que mantém um time pessoal de até 6 Pokémon. |
| **Administrador** | Usuário com acesso ao painel de relatórios e analytics. |
| **Avaliador acadêmico** | Pessoa que avalia usabilidade, documentação, arquitetura e requisitos. |

---

## 3. Requisitos de autenticação e conta

| Código | Requisito de usuário |
|---|---|
| **RU-AUTH-01** | O visitante deve poder criar uma conta informando nome de usuário, e-mail, senha e confirmação de senha. |
| **RU-AUTH-02** | O visitante deve receber uma mensagem clara quando o nome de usuário ou o e-mail já estiverem cadastrados. |
| **RU-AUTH-03** | O visitante deve ser impedido de cadastrar senha com menos de 6 caracteres ou confirmação diferente. |
| **RU-AUTH-04** | O visitante deve receber um código de 6 dígitos por e-mail para confirmar a conta. |
| **RU-AUTH-05** | O visitante deve poder solicitar o reenvio do código de verificação. |
| **RU-AUTH-06** | O usuário não verificado não deve conseguir entrar no sistema. |
| **RU-AUTH-07** | O usuário verificado deve poder entrar com nome de usuário e senha. |
| **RU-AUTH-08** | O usuário autenticado deve poder encerrar a sessão. |
| **RU-AUTH-09** | O administrador deve ser reconhecido pelo sistema e visualizar a opção de relatórios. |

---

## 4. Requisitos da Pokédex

| Código | Requisito de usuário |
|---|---|
| **RU-PK-01** | O usuário autenticado deve poder pesquisar um Pokémon pelo nome em inglês ou pelo número da Pokédex. |
| **RU-PK-02** | O usuário deve visualizar nome, número, tipos, altura, peso e sprite oficial do Pokémon pesquisado. |
| **RU-PK-03** | O usuário deve visualizar a versão shiny do sprite quando disponível. |
| **RU-PK-04** | O usuário deve ver barras de HP, Ataque, Defesa, Ataque Especial, Defesa Especial e Velocidade, além do total. |
| **RU-PK-05** | O usuário deve poder abrir e fechar a visualização dos dados completos em JSON. |
| **RU-PK-06** | O usuário deve receber uma mensagem amigável quando o Pokémon não for encontrado. |
| **RU-PK-07** | O usuário deve ter respostas rápidas em consultas repetidas, graças ao cache local. |

---

## 5. Requisitos da calculadora de tipos

| Código | Requisito de usuário |
|---|---|
| **RU-CALC-01** | O usuário deve poder selecionar um tipo atacante entre os 18 tipos. |
| **RU-CALC-02** | O usuário deve poder selecionar um ou mais tipos defensores. |
| **RU-CALC-03** | O usuário deve visualizar o multiplicador de dano calculado. |
| **RU-CALC-04** | O usuário deve visualizar uma descrição do resultado, como “Super efetivo”, “Dano normal” ou “Sem efeito”. |
| **RU-CALC-05** | O usuário deve receber um aviso ao tentar calcular sem selecionar tipo defensor. |
| **RU-CALC-06** | O usuário deve ver o resultado sem precisar recarregar a página. |

---

## 6. Requisitos do montador de times

| Código | Requisito de usuário |
|---|---|
| **RU-BUILD-01** | O usuário deve poder montar um time automaticamente com até 6 Pokémon. |
| **RU-BUILD-02** | O usuário deve poder travar uma ou mais posições com Pokémon específicos. |
| **RU-BUILD-03** | O usuário deve poder filtrar os candidatos por um ou mais tipos. |
| **RU-BUILD-04** | O usuário deve visualizar os Pokémon escolhidos com sprite, tipos e estatísticas. |
| **RU-BUILD-05** | O usuário deve visualizar a pontuação do time montado. |
| **RU-BUILD-06** | O usuário deve visualizar quantos tipos o time cobre ofensivamente. |
| **RU-BUILD-07** | O usuário deve visualizar fraquezas compartilhadas e resistências em comum. |
| **RU-BUILD-08** | O usuário deve visualizar o índice de tanque médio do time. |

---

## 7. Requisitos do avaliador de times

| Código | Requisito de usuário |
|---|---|
| **RU-EVAL-01** | O usuário deve poder informar exatamente 6 Pokémon para avaliação. |
| **RU-EVAL-02** | O usuário deve receber mensagem quando algum Pokémon não existir. |
| **RU-EVAL-03** | O usuário deve receber mensagem quando houver Pokémon duplicado. |
| **RU-EVAL-04** | O usuário deve visualizar os 6 Pokémon com sprites e tipos. |
| **RU-EVAL-05** | O usuário deve visualizar pontuação total, tipos cobertos, fraquezas compartilhadas e tanque médio. |
| **RU-EVAL-06** | O usuário deve visualizar fraquezas compartilhadas e resistências em comum em destaque. |

---

## 8. Requisitos do Meu Time

| Código | Requisito de usuário |
|---|---|
| **RU-TEAM-01** | O usuário autenticado deve poder visualizar seu time atual. |
| **RU-TEAM-02** | O usuário deve poder adicionar um Pokémon por nome ou número da Pokédex. |
| **RU-TEAM-03** | O usuário deve ser impedido de adicionar mais de 6 Pokémon. |
| **RU-TEAM-04** | O usuário deve poder remover um Pokémon individualmente. |
| **RU-TEAM-05** | O usuário deve poder limpar todo o time, com confirmação. |
| **RU-TEAM-06** | O usuário deve visualizar sprite, estatísticas e golpes de cada Pokémon do time. |
| **RU-TEAM-07** | O usuário deve poder pesquisar golpes compatíveis com o Pokémon. |
| **RU-TEAM-08** | O usuário deve poder salvar até 4 golpes por Pokémon. |
| **RU-TEAM-09** | O usuário deve ser impedido de salvar golpes duplicados. |
| **RU-TEAM-10** | O usuário deve ser impedido de acessar ou alterar o time de outro usuário. |

---

## 9. Requisitos do administrador

| Código | Requisito de usuário |
|---|---|
| **RU-ADMIN-01** | O administrador deve acessar uma área restrita de relatórios. |
| **RU-ADMIN-02** | O administrador deve visualizar o total de acessos ao site. |
| **RU-ADMIN-03** | O administrador deve visualizar o total de usuários cadastrados. |
| **RU-ADMIN-04** | O administrador deve visualizar o total de usuários com time. |
| **RU-ADMIN-05** | O administrador deve visualizar os 5 termos mais buscados. |
| **RU-ADMIN-06** | O administrador deve visualizar os 5 Pokémon mais adicionados. |
| **RU-ADMIN-07** | O administrador deve visualizar as 5 páginas mais acessadas. |
| **RU-ADMIN-08** | O usuário comum não deve conseguir acessar a área de relatórios. |

---

## 10. Requisitos de interface e acessibilidade

| Código | Requisito de usuário |
|---|---|
| **RU-UI-01** | O usuário deve poder alternar entre tema claro e tema escuro. |
| **RU-UI-02** | O usuário deve ter sua preferência de tema lembrada entre visitas. |
| **RU-UI-03** | O usuário deve poder alternar entre Português, Inglês e Espanhol. |
| **RU-UI-04** | O usuário deve conseguir navegar em telas de desktop e celular. |
| **RU-UI-05** | O usuário deve conseguir navegar por teclado e identificar o foco atual. |
| **RU-UI-06** | O usuário deve ter acesso a textos alternativos, rótulos e mensagens de erro claras. |
| **RU-UI-07** | O usuário deve visualizar a autoria do projeto e os contatos das desenvolvedoras no rodapé. |

---

## 11. Requisitos de conteúdo e dados

| Código | Requisito de usuário |
|---|---|
| **RU-DATA-01** | O usuário deve ver dados de Pokémon obtidos da PokéAPI. |
| **RU-DATA-02** | O usuário deve ver os dados persistirem após recarregar a página. |
| **RU-DATA-03** | O usuário deve poder continuar usando funcionalidades públicas mesmo sem conta. |
| **RU-DATA-04** | O usuário deve ter uma mensagem clara quando a PokéAPI estiver indisponível. |

---

## 12. Matriz de rastreabilidade

| Requisito de usuário | Requisito funcional relacionado |
|---|---|
| RU-AUTH-01 a RU-AUTH-09 | RF-01 a RF-09 |
| RU-PK-01 a RU-PK-07 | RF-10 a RF-15 |
| RU-CALC-01 a RU-CALC-06 | RF-16 a RF-20 |
| RU-BUILD-01 a RU-BUILD-08 | RF-21 a RF-25 |
| RU-EVAL-01 a RU-EVAL-06 | RF-26 a RF-29 |
| RU-TEAM-01 a RU-TEAM-10 | RF-30 a RF-36 |
| RU-ADMIN-01 a RU-ADMIN-08 | RF-37 a RF-41 |
| RU-UI-01 a RU-UI-07 | RF-42 a RF-46 |
| RU-DATA-01 a RU-DATA-04 | RNF-04, RNF-05, RNF-10 |

---

## 13. Origem dos requisitos

Estes requisitos derivam de:

- `doc/escopo_projeto_kit_pokemon.md`;
- `doc/arquitetura_kit_pokemon.md`;
- implementação atual em `back end/app.py` e `back end/core/`;
- templates em `front end/templates/`;
- scripts de interface em `front end/static/`.

> **Observação:** requisitos de usuário descrevem o “o quê” e para quem. Requisitos funcionais, não funcionais, restrições e critérios técnicos estão no documento de escopo. A documentação anterior sobre captura de leads não pertence a este projeto e foi removida desta versão.
