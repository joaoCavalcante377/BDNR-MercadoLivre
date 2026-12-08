# Exercício 4 - Mercado Livre (EX1) no Cassandra (DataStax Astra)
#   a. Insert em todas as coleções (Usuário, Vendedor, Produto, Compra)
#   b. Update em Usuário
#   c. Search em Produto
#   d. Delete em Compra
from datetime import datetime
from decimal import Decimal

from conexao import cassandra

cluster, session = cassandra()


def criar_tabelas():
    print("\n#### CREATE TABLE ####")
    session.execute("""
        CREATE TABLE IF NOT EXISTS usuario (
            cpf        text PRIMARY KEY,
            nome       text,
            email      text,
            enderecos  list<frozen<map<text, text>>>,
            favoritos  list<text>
        )""")
    session.execute("""
        CREATE TABLE IF NOT EXISTS vendedor (
            id_vendedor        text PRIMARY KEY,
            id_usuario         text,
            nome_loja          text,
            cnpj               text,
            vendas_concluidas  int,
            nota_geral         decimal
        )""")
    # Busca de produto por categoria: categoria é a partition key
    session.execute("""
        CREATE TABLE IF NOT EXISTS produto (
            categoria    text,
            id_produto   text,
            id_vendedor  text,
            titulo       text,
            descricao    text,
            preco        decimal,
            estoque      int,
            condicao     text,
            PRIMARY KEY ((categoria), id_produto)
        )""")
    # Compras de um comprador, da mais nova para a mais antiga
    session.execute("""
        CREATE TABLE IF NOT EXISTS compra (
            id_comprador      text,
            data_compra       timestamp,
            id_compra         text,
            id_vendedor       text,
            status            text,
            valor_total       decimal,
            frete             decimal,
            endereco_entrega  frozen<map<text, text>>,
            itens             list<frozen<map<text, text>>>,
            PRIMARY KEY ((id_comprador), data_compra, id_compra)
        ) WITH CLUSTERING ORDER BY (data_compra DESC, id_compra ASC)""")
    print("Tabelas criadas")


# ---------------- a. INSERT ----------------
def insert_usuario(cpf, nome, email, enderecos, favoritos):
    stmt = session.prepare("INSERT INTO usuario (cpf, nome, email, enderecos, favoritos) VALUES (?, ?, ?, ?, ?)")
    session.execute(stmt, (cpf, nome, email, enderecos, favoritos))
    print("Usuário inserido:", nome)


def insert_vendedor(id_vendedor, id_usuario, nome_loja, cnpj, vendas, nota):
    stmt = session.prepare("""INSERT INTO vendedor (id_vendedor, id_usuario, nome_loja, cnpj, vendas_concluidas, nota_geral)
                              VALUES (?, ?, ?, ?, ?, ?)""")
    session.execute(stmt, (id_vendedor, id_usuario, nome_loja, cnpj, vendas, nota))
    print("Vendedor inserido:", nome_loja)


def insert_produto(categoria, id_produto, id_vendedor, titulo, descricao, preco, estoque, condicao):
    stmt = session.prepare("""INSERT INTO produto (categoria, id_produto, id_vendedor, titulo, descricao, preco, estoque, condicao)
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?)""")
    session.execute(stmt, (categoria, id_produto, id_vendedor, titulo, descricao, preco, estoque, condicao))
    print("Produto inserido:", titulo)


def insert_compra(id_comprador, data_compra, id_compra, id_vendedor, status, valor_total, frete, endereco, itens):
    stmt = session.prepare("""INSERT INTO compra (id_comprador, data_compra, id_compra, id_vendedor, status,
                                                  valor_total, frete, endereco_entrega, itens)
                              VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""")
    session.execute(stmt, (id_comprador, data_compra, id_compra, id_vendedor, status, valor_total, frete, endereco, itens))
    print("Compra inserida:", id_compra)


# ---------------- b. UPDATE em Usuário ----------------
def update_usuario(cpf, nome=None, email=None):
    if nome:
        session.execute(session.prepare("UPDATE usuario SET nome = ? WHERE cpf = ?"), (nome, cpf))
    if email:
        session.execute(session.prepare("UPDATE usuario SET email = ? WHERE cpf = ?"), (email, cpf))
    print("Usuário atualizado:", cpf)


def find_usuario(cpf):
    for row in session.execute(session.prepare("SELECT * FROM usuario WHERE cpf = ?"), (cpf,)):
        print(row.cpf, "|", row.nome, "|", row.email, "|", [dict(e) for e in row.enderecos])


# ---------------- c. SEARCH em Produto ----------------
def search_produto(categoria, id_produto=None):
    if id_produto:
        rows = session.execute(session.prepare("SELECT * FROM produto WHERE categoria = ? AND id_produto = ?"),
                               (categoria, id_produto))
    else:
        rows = session.execute(session.prepare("SELECT * FROM produto WHERE categoria = ?"), (categoria,))
    for row in rows:
        print(row.id_produto, "|", row.titulo, "| R$", row.preco, "| estoque:", row.estoque, "|", row.condicao)


# ---------------- d. DELETE em Compra ----------------
def find_compras(id_comprador):
    for row in session.execute(session.prepare("SELECT * FROM compra WHERE id_comprador = ?"), (id_comprador,)):
        print(row.data_compra, "|", row.id_compra, "|", row.status, "| R$", row.valor_total, "|", [dict(i) for i in row.itens])


def delete_compra(id_comprador, data_compra, id_compra):
    stmt = session.prepare("DELETE FROM compra WHERE id_comprador = ? AND data_compra = ? AND id_compra = ?")
    session.execute(stmt, (id_comprador, data_compra, id_compra))
    print("Compra deletada:", id_compra)


############# main
criar_tabelas()

print("\n#### a. INSERT ####")
insert_usuario("111.222.333-44", "Carlos Silva", "carlos.silva@email.com",
               [{"cep": "01000-000", "rua": "Av. Paulista", "numero": "1000", "principal": "true"}],
               ["prod_12345"])
insert_vendedor("vend_555444333", "usr_999888777", "TecSus", "12.345.678/0001-99", 3540, Decimal("4.8"))
insert_produto("Celulares e Smartphones", "prod_12345", "vend_555444333", "Iphone 12 goat",
               "Aparelho novo, lacrado na caixa sem garantia.", Decimal("2500"), 15, "Novo")
insert_produto("Celulares e Smartphones", "prod_67890", "vend_555444333", "Galaxy S21",
               "Seminovo, com nota fiscal.", Decimal("1800"), 4, "Usado")
insert_compra("111.222.333-44", datetime(2026, 8, 26), "comp_0001", "vend_555444333", "Em trânsito",
              Decimal("2530"), Decimal("30"), {"cep": "01000-000", "rua": "Av. Paulista", "numero": "1000"},
              [{"idProduto": "prod_12345", "titulo": "Iphone 12 goat", "quantidade": "1", "precoUnitario": "2500"}])
insert_compra("111.222.333-44", datetime(2026, 9, 10), "comp_0002", "vend_555444333", "Cancelada",
              Decimal("1830"), Decimal("30"), {"cep": "01000-000", "rua": "Av. Paulista", "numero": "1000"},
              [{"idProduto": "prod_67890", "titulo": "Galaxy S21", "quantidade": "1", "precoUnitario": "1800"}])

print("\n#### b. UPDATE em Usuário ####")
print("Antes:")
find_usuario("111.222.333-44")
update_usuario("111.222.333-44", nome="Carlos Silva Souza", email="carlos.souza@email.com")
print("Depois:")
find_usuario("111.222.333-44")

print("\n#### c. SEARCH em Produto ####")
print("Todos da categoria 'Celulares e Smartphones':")
search_produto("Celulares e Smartphones")
print("Só o prod_12345:")
search_produto("Celulares e Smartphones", "prod_12345")

print("\n#### d. DELETE em Compra ####")
print("Antes:")
find_compras("111.222.333-44")
delete_compra("111.222.333-44", datetime(2026, 9, 10), "comp_0002")
print("Depois:")
find_compras("111.222.333-44")

cluster.shutdown()
