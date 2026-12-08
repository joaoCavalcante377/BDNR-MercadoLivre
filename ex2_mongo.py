# Exercício 2 - Mercado Livre (EX1) no MongoDB Atlas
#   a. Insert   b. Update   c. Search   d. Delete   (em todas as coleções)
# Coleções: usuario, Vendedor, produto, compra
import hashlib

from conexao import mongo

db = mongo()


def senha_hash(senha):
    return hashlib.sha256(senha.encode()).hexdigest()


# ---------------- funções genéricas (servem para qualquer coleção) ----------------
def insert(colecao, documento):
    x = db[colecao].insert_one(documento)
    print(f"[{colecao}] inserido com _id {x.inserted_id}")


def update(colecao, filtro, novos_valores):
    x = db[colecao].update_one(filtro, {"$set": novos_valores})
    print(f"[{colecao}] {x.modified_count} documento atualizado: {filtro} -> {novos_valores}")


def search(colecao, filtro=None):
    print(f"[{colecao}] busca {filtro or 'todos'}:")
    for doc in db[colecao].find(filtro or {}, {"_id": 0}):
        print("   ", doc)


def delete(colecao, filtro):
    x = db[colecao].delete_one(filtro)
    print(f"[{colecao}] {x.deleted_count} documento deletado: {filtro}")


# ---------------- dados do EX1 ----------------
usuarios = [
    {"idUsuario": "usr_111222333", "nome": "Carlos Silva", "email": "carlos.silva@email.com",
     "cpf": "111.222.333-44", "senha": senha_hash("123456"),
     "enderecos": [{"cep": "01000-000", "rua": "Av. Paulista", "numero": "1000", "principal": True}],
     "favoritos": [{"idProduto": "prod_67890", "nomeProduto": "Galaxy S21", "preco": 1800}]},
    {"idUsuario": "usr_999888777", "nome": "Ana Souza", "email": "ana.souza@email.com",
     "cpf": "999.888.777-66", "senha": senha_hash("abcdef"),
     "enderecos": [{"cep": "12230-000", "rua": "Rua das Flores", "numero": "50", "principal": True}],
     "favoritos": []},
    {"idUsuario": "usr_000000001", "nome": "Usuário Teste", "email": "teste@email.com",
     "cpf": "000.000.000-01", "senha": senha_hash("teste"), "enderecos": [], "favoritos": []},
]
vendedores = [
    {"idVendedor": "vend_555444333", "idUsuario": "usr_999888777", "nomeLoja": "TecSus",
     "cnpj": "12.345.678/0001-99", "reputacao": {"vendasConcluidas": 3540, "notaGeral": 4.8}},
    {"idVendedor": "vend_000000001", "idUsuario": "usr_000000001", "nomeLoja": "Loja Teste",
     "cnpj": "00.000.000/0001-00", "reputacao": {"vendasConcluidas": 0, "notaGeral": 0}},
]
produtos = [
    {"idProduto": "prod_12345", "idVendedor": "vend_555444333", "titulo": "Iphone 12 goat",
     "descricao": "Aparelho novo, lacrado na caixa sem garantia.", "preco": 2500, "estoque": 15,
     "categoria": "Celulares e Smartphones", "condicao": "Novo"},
    {"idProduto": "prod_67890", "idVendedor": "vend_555444333", "titulo": "Galaxy S21",
     "descricao": "Seminovo, com nota fiscal.", "preco": 1800, "estoque": 4,
     "categoria": "Celulares e Smartphones", "condicao": "Usado"},
    {"idProduto": "prod_00001", "idVendedor": "vend_000000001", "titulo": "Produto Teste",
     "descricao": "Será deletado.", "preco": 1, "estoque": 1, "categoria": "Teste", "condicao": "Novo"},
]
compras = [
    {"idCompra": "comp_0001", "idComprador": "usr_111222333", "idVendedor": "vend_555444333",
     "dataCompra": "26/08/2026", "status": "Em trânsito", "valorTotal": 2530, "frete": 30,
     "enderecoEntrega": {"cep": "01000-000", "rua": "Av. Paulista", "numero": "1000"},
     "itens": [{"idProduto": "prod_12345", "titulo": "Iphone 12 goat", "quantidade": 1,
                "precoUnitarioPagamento": 2500}]},
    {"idCompra": "comp_0002", "idComprador": "usr_000000001", "idVendedor": "vend_000000001",
     "dataCompra": "01/09/2026", "status": "Cancelada", "valorTotal": 1, "frete": 0,
     "enderecoEntrega": {}, "itens": [{"idProduto": "prod_00001", "titulo": "Produto Teste",
                                       "quantidade": 1, "precoUnitarioPagamento": 1}]},
]


############# main
# remove só os documentos deste script (se já rodou antes), sem mexer nos dados do EX1
db.usuario.delete_many({"idUsuario": {"$in": [d["idUsuario"] for d in usuarios]}})
db.Vendedor.delete_many({"idVendedor": {"$in": [d["idVendedor"] for d in vendedores]}})
db.produto.delete_many({"idProduto": {"$in": [d["idProduto"] for d in produtos]}})
db.compra.delete_many({"idCompra": {"$in": [d["idCompra"] for d in compras]}})

print("#### a. INSERT ####")
for doc in usuarios:
    insert("usuario", doc)
for doc in vendedores:
    insert("Vendedor", doc)
for doc in produtos:
    insert("produto", doc)
for doc in compras:
    insert("compra", doc)

print("\n#### b. UPDATE ####")
update("usuario", {"idUsuario": "usr_111222333"}, {"email": "carlos.souza@email.com"})
update("Vendedor", {"idVendedor": "vend_555444333"}, {"reputacao.vendasConcluidas": 3541})
update("produto", {"idProduto": "prod_12345"}, {"preco": 2399, "estoque": 14})
update("compra", {"idCompra": "comp_0001"}, {"status": "Entregue"})

print("\n#### c. SEARCH ####")
search("usuario", {"idUsuario": "usr_111222333"})
search("Vendedor", {"nomeLoja": "TecSus"})
search("produto", {"categoria": "Celulares e Smartphones"})
search("compra", {"idComprador": "usr_111222333"})

print("\n#### d. DELETE ####")
delete("compra", {"idCompra": "comp_0002"})
delete("produto", {"idProduto": "prod_00001"})
delete("Vendedor", {"idVendedor": "vend_000000001"})
delete("usuario", {"idUsuario": "usr_000000001"})

print("\n#### Estado final ####")
for c in ["usuario", "Vendedor", "produto", "compra"]:
    search(c)
