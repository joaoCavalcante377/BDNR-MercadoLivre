# Banco de Dados Não Relacional – Mercado Livre (EX2 a EX5)

Fatec São José dos Campos · Disciplina: Banco de Dados Não Relacional · Aluno: João Cavalcante

O mesmo modelo do **Mercado Livre do EX1** (Usuário, Vendedor, Produto e Compra) implementado em Python em quatro bancos NoSQL diferentes, todos na nuvem:

| Exercício | Banco | Tipo de banco | Arquivo |
|---|---|---|---|
| EX2 | MongoDB Atlas | Documentos | `ex2_mongo.py` |
| EX3 | Redis Cloud (+ MongoDB) | Chave-valor | `ex3_redis_produtos.py`, `ex3_redis_login.py` |
| EX4 | Cassandra (DataStax Astra) | Colunas largas | `ex4_cassandra.py` |
| EX5 | Neo4j AuraDB | Grafo | `ex5_neo4j.py` |

Os PDFs de entrega estão em [`entregas/`](entregas/) e a saída de cada execução em `saida_*.txt`.

---

## Como rodar

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe ex2_mongo.py
```

As senhas **não estão no código**: ficam num arquivo `.env` (que não vai para o GitHub), com as variáveis
`MONGO_URI`, `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`, `ASTRA_DB_TOKEN`, `NEO4J_URI`, `NEO4J_USERNAME` e `NEO4J_PASSWORD`.
O Cassandra também precisa do arquivo `secure-connect-mercadolivre.zip` (baixado do painel do Astra) na pasta.

Ordem sugerida: **EX2 primeiro**, porque o EX3 usa os produtos e usuários que o EX2 grava no MongoDB.

---

## `conexao.py` – o arquivo comum

Todos os exercícios fazem `from conexao import ...`. Esse arquivo:

1. Lê o `.env` com `load_dotenv` (assim as senhas viram variáveis de ambiente, `os.environ[...]`).
2. Tem uma função por banco, que devolve a conexão pronta:
   - `mongo()` → conecta no Atlas e devolve o banco `mercadoLivre`;
   - `redis_con()` → conecta no Redis Cloud (`decode_responses=True` faz o Redis devolver texto em vez de bytes);
   - `cassandra()` → conecta no Astra usando o *secure connect bundle* + token e entra no keyspace `mercadolivre`;
   - `neo4j()` → cria o *driver* do Neo4j.

> Detalhe técnico: o Python do Windows não reconhece o certificado SSL do Neo4j Aura, então usamos a lista de
> certificados do pacote `certifi`. E o `cassandra-driver` precisa do `pyasyncore` no Python 3.12+ (o módulo
> `asyncore` foi removido do Python).

---

## EX2 – MongoDB (`ex2_mongo.py`)

**Ideia do MongoDB:** cada registro é um *documento* (parecido com um dicionário Python / JSON), guardado numa *coleção*.
Um documento pode ter listas e objetos dentro (ex.: o usuário tem uma lista de `enderecos`). Não há tabela nem schema fixo.

**Funções genéricas** – servem para qualquer coleção, recebem o nome dela:

| Função | O que faz | Comando do Mongo |
|---|---|---|
| `insert(colecao, documento)` | grava um documento | `insert_one` |
| `update(colecao, filtro, novos)` | altera só os campos informados | `update_one` com `$set` |
| `search(colecao, filtro)` | lista os documentos que batem com o filtro (sem filtro = todos) | `find` |
| `delete(colecao, filtro)` | apaga um documento | `delete_one` |

O **filtro** é um dicionário: `{"idProduto": "prod_12345"}` significa “onde idProduto = prod_12345”.
No update, `"reputacao.vendasConcluidas"` (com ponto) altera um campo *dentro* de um objeto.

**O que o `main` faz:**
1. Apaga só os documentos que este próprio script cria (pelos ids), para poder rodar várias vezes sem duplicar — os documentos do EX1 ficam intactos.
2. **Insert** de usuários, vendedores, produtos e compras (dados do EX1 + um registro “Teste” em cada coleção).
3. **Update** em cada coleção (e-mail do usuário, vendas do vendedor, preço do produto, status da compra).
4. **Search** em cada coleção.
5. **Delete** dos registros “Teste” de cada coleção, e mostra o estado final.

A senha do usuário é salva como **hash SHA-256** (`senha_hash`), nunca em texto puro — ela é usada no login do EX3.

---

## EX3 – Redis (chave-valor)

**Ideia do Redis:** é um dicionário gigante na memória: `chave → valor`. É muito rápido, mas não faz buscas
complexas. Por isso é usado como **cache** e para **sessões** — exatamente as duas partes do exercício.

### Parte 1 – `ex3_redis_produtos.py`: produtos saem do Mongo, vão ao Redis e voltam

| Passo | Função | O que acontece |
|---|---|---|
| a) Mongo → Redis | `retirar_do_mongo` | `find_one_and_delete` lê o produto **e já remove** do Mongo; o documento vira texto JSON (`json.dumps`) e é gravado no Redis com `set` na chave `produto:<id>` (**Create**). |
| b) CRUD no Redis | `ler_redis` | `get` + `json.loads` (**Read**) |
|  | `atualizar_redis` | lê, altera um campo e grava de novo com `set` (**Update**) |
|  | `deletar_redis` | `delete` da chave (**Delete**) |
| c) Redis → Mongo | `devolver_ao_mongo` | lê do Redis, `insert_one` no Mongo e apaga a chave do Redis. |

No `main`, os produtos `prod_12345` e `prod_67890` fazem a viagem completa; `mostrar_mongo` e `mostrar_redis`
imprimem onde cada um está a cada passo (no meio, eles somem do Mongo e aparecem no Redis; no fim, o contrário,
já com o preço/estoque alterados).

### Parte 2 – `ex3_redis_login.py`: login com sessão temporária

- **Login (`login`)**: pede e-mail e senha, calcula o SHA-256 da senha e procura no Mongo um usuário com esse
  e-mail e hash. Se achar, grava no Redis a chave `sessao:<email>` e chama
  **`con.expire(chave, 30)`** → o próprio Redis apaga essa chave depois de 30 segundos.
- **`sessao_ativa`**: antes de cada opção do menu, verifica com `exists` se a chave da sessão ainda existe.
  Se expirou, mostra “Sessão expirada” e pede login de novo.
- **Menu**: 1-Login · 2-Ver produtos · 3-Minhas compras · 4-Tempo restante (`ttl`, quantos segundos faltam) ·
  5-Logout (`delete` da sessão) · S-Sair.

Para testar: `carlos.souza@email.com` / `123456` ou `ana.souza@email.com` / `abcdef`. Faça login, espere 30 s e
tente uma opção: a sessão terá expirado. (A saída do PDF foi gerada com `_demo_login.py`, que simula as teclas
digitadas e espera os 30 s.)

---

## EX4 – Cassandra (`ex4_cassandra.py`)

**Ideia do Cassandra:** tem tabelas e uma linguagem parecida com SQL (a **CQL**), mas é um banco distribuído:
os dados são espalhados entre vários servidores pela **partition key**. A regra de ouro é
**modelar a tabela a partir da consulta**: você só consegue buscar (`WHERE`) pelas colunas da chave primária.

**Tabelas (`criar_tabelas`)**:

| Tabela | Chave primária | Por quê |
|---|---|---|
| `usuario` | `cpf` | busca/atualiza o usuário pelo CPF |
| `vendedor` | `id_vendedor` | busca pelo id |
| `produto` | `((categoria), id_produto)` | a busca pedida é “produtos de uma categoria”: `categoria` é a partition key, então todos os produtos dela ficam juntos |
| `compra` | `((id_comprador), data_compra, id_compra)` | “compras de um comprador”, já ordenadas da mais nova para a mais antiga (`CLUSTERING ORDER BY data_compra DESC`) |

Listas e objetos do EX1 viram tipos do Cassandra: `list<...>` e `map<text, text>` (ex.: `enderecos`, `itens`).

**Funções**:
- **a. Insert** – `insert_usuario`, `insert_vendedor`, `insert_produto`, `insert_compra`: `INSERT INTO ... VALUES (?, ?, ...)`.
  O `session.prepare` cria um *prepared statement* (os `?` são preenchidos depois, o que evita injeção, como no SQL).
- **b. Update em Usuário** – `update_usuario`: `UPDATE usuario SET nome = ? WHERE cpf = ?`.
- **c. Search em Produto** – `search_produto`: `SELECT ... WHERE categoria = ?` (opcionalmente também pelo `id_produto`).
- **d. Delete em Compra** – `delete_compra`: para apagar uma linha é preciso informar a chave primária inteira
  (comprador + data + id).

No `main`, cada operação mostra o “antes” e o “depois”.

---

## EX5 – Neo4j (`ex5_neo4j.py`)

**Ideia do Neo4j:** banco de **grafo**. Os dados são **nós** (com rótulo, ex.: `:Usuario`) e **relacionamentos**
entre eles (setas com nome). O que no Mongo era um campo de referência (`idVendedor`, `idComprador`) aqui vira uma seta:

```
(Usuario)-[:E_VENDEDOR]->(Vendedor)-[:VENDE]->(Produto)
(Usuario)-[:FEZ]->(Compra)-[:CONTEM {quantidade}]->(Produto)
(Usuario)-[:FAVORITOU]->(Produto)
```

A linguagem é a **Cypher**: `MATCH` = procurar um padrão, `MERGE` = criar se ainda não existir, `SET` = gravar
propriedades. A função `executar` manda um comando Cypher com parâmetros (`$nome`, `$id` ...).

**a. Insert**:
- `insert_usuario` – `MERGE (u:Usuario {idUsuario: $id}) SET u.nome = ...` (o `MERGE` evita duplicar se rodar de novo);
- `insert_vendedor` – cria o vendedor e a seta `E_VENDEDOR` vindo do usuário dono;
- `insert_produto` – cria o produto e a seta `VENDE` vinda do vendedor;
- `insert_favorito` – liga usuário → produto com `FAVORITOU`;
- `insert_compra` – cria a compra, a seta `FEZ` do comprador e, com `UNWIND` (percorre a lista de itens),
  uma seta `CONTEM` para cada produto, com a quantidade e o preço pago na própria seta.

**b. Search**: uma função por coleção, e as buscas já aproveitam as setas:
- `search_usuarios` – todos os usuários;
- `search_vendedores` – vendedor + nome do dono (`MATCH (u)-[:E_VENDEDOR]->(v)`);
- `search_produtos` – produto + loja que vende;
- `search_compras` – compra + comprador + itens (`collect` junta os itens numa lista);
- `search_favoritos` – produtos favoritos de um usuário.

---

## Comparando os quatro

| | MongoDB | Redis | Cassandra | Neo4j |
|---|---|---|---|---|
| Guarda | documentos JSON | chave → valor | linhas em tabelas particionadas | nós e relacionamentos |
| Busca por qualquer campo | sim | não (só pela chave) | não (só pela chave primária) | sim, e por caminhos no grafo |
| Bom para | dados flexíveis/aninhados | cache, sessão, contadores | muito volume de escrita, consultas previsíveis | dados muito relacionados (recomendação, redes) |
