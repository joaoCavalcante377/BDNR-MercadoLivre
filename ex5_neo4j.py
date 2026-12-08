# Exercício 5 - Mercado Livre (EX1) no Neo4j (AuraDB)
#   a. Insert em todas as coleções (Usuário, Vendedor, Produto, Compra)
#   b. Search em todas as coleções
# No grafo, cada coleção vira um nó e as referências (idVendedor, idComprador...) viram relacionamentos:
#   (Usuario)-[:E_VENDEDOR]->(Vendedor)-[:VENDE]->(Produto)
#   (Usuario)-[:FEZ]->(Compra)-[:CONTEM {quantidade}]->(Produto)
#   (Usuario)-[:FAVORITOU]->(Produto)
from conexao import neo4j

driver = neo4j()


def executar(cypher, **params):
    records, _, _ = driver.execute_query(cypher, params, database_="neo4j")
    return records


# ---------------- a. INSERT ----------------
def insert_usuario(id_usuario, nome, email, cpf, rua, numero, cep):
    # MERGE = insere se não existir (rodar de novo não duplica)
    executar("""MERGE (u:Usuario {idUsuario: $id})
                SET u.nome = $nome, u.email = $email, u.cpf = $cpf, u.rua = $rua, u.numero = $numero, u.cep = $cep""",
             id=id_usuario, nome=nome, email=email, cpf=cpf, rua=rua, numero=numero, cep=cep)
    print("Usuário inserido:", nome)


def insert_vendedor(id_vendedor, id_usuario, nome_loja, cnpj, vendas, nota):
    executar("""MERGE (v:Vendedor {idVendedor: $id})
                SET v.nomeLoja = $loja, v.cnpj = $cnpj, v.vendasConcluidas = $vendas, v.notaGeral = $nota
                WITH v
                MATCH (u:Usuario {idUsuario: $usuario})
                MERGE (u)-[:E_VENDEDOR]->(v)""",
             id=id_vendedor, usuario=id_usuario, loja=nome_loja, cnpj=cnpj, vendas=vendas, nota=nota)
    print("Vendedor inserido:", nome_loja)


def insert_produto(id_produto, id_vendedor, titulo, descricao, preco, estoque, categoria, condicao):
    executar("""MERGE (p:Produto {idProduto: $id})
                SET p.titulo = $titulo, p.descricao = $descricao, p.preco = $preco,
                    p.estoque = $estoque, p.categoria = $categoria, p.condicao = $condicao
                WITH p
                MATCH (v:Vendedor {idVendedor: $vendedor})
                MERGE (v)-[:VENDE]->(p)""",
             id=id_produto, vendedor=id_vendedor, titulo=titulo, descricao=descricao, preco=preco,
             estoque=estoque, categoria=categoria, condicao=condicao)
    print("Produto inserido:", titulo)


def insert_favorito(id_usuario, id_produto):
    executar("""MATCH (u:Usuario {idUsuario: $u}), (p:Produto {idProduto: $p})
                MERGE (u)-[:FAVORITOU]->(p)""", u=id_usuario, p=id_produto)
    print("Favorito inserido:", id_usuario, "->", id_produto)


def insert_compra(id_compra, id_comprador, id_vendedor, data, status, valor_total, frete, itens):
    executar("""MERGE (c:Compra {idCompra: $id})
                SET c.dataCompra = date($data), c.status = $status, c.valorTotal = $total,
                    c.frete = $frete, c.idVendedor = $vendedor
                WITH c
                MATCH (u:Usuario {idUsuario: $comprador})
                MERGE (u)-[:FEZ]->(c)
                WITH c
                UNWIND $itens AS item
                MATCH (p:Produto {idProduto: item.idProduto})
                MERGE (c)-[r:CONTEM]->(p)
                SET r.quantidade = item.quantidade, r.precoUnitarioPagamento = item.preco""",
             id=id_compra, comprador=id_comprador, vendedor=id_vendedor, data=data, status=status,
             total=valor_total, frete=frete, itens=itens)
    print("Compra inserida:", id_compra)


# ---------------- b. SEARCH ----------------
def search_usuarios():
    print("\n-- Usuários")
    for r in executar("MATCH (u:Usuario) RETURN u ORDER BY u.nome"):
        print(dict(r["u"]))


def search_vendedores():
    print("\n-- Vendedores (com o usuário dono da loja)")
    for r in executar("MATCH (u:Usuario)-[:E_VENDEDOR]->(v:Vendedor) RETURN v, u.nome AS dono"):
        print(dict(r["v"]), "| dono:", r["dono"])


def search_produtos():
    print("\n-- Produtos (com a loja que vende)")
    for r in executar("MATCH (v:Vendedor)-[:VENDE]->(p:Produto) RETURN p, v.nomeLoja AS loja ORDER BY p.titulo"):
        print(dict(r["p"]), "| loja:", r["loja"])


def search_compras():
    print("\n-- Compras (comprador e itens)")
    for r in executar("""MATCH (u:Usuario)-[:FEZ]->(c:Compra)-[i:CONTEM]->(p:Produto)
                         RETURN c.idCompra AS id, u.nome AS comprador, c.dataCompra AS data, c.status AS status,
                                c.valorTotal AS total, collect(p.titulo + ' x' + i.quantidade) AS itens"""):
        print(r["id"], "|", r["comprador"], "|", r["data"], "|", r["status"], "| R$", r["total"], "|", r["itens"])


def search_favoritos(nome):
    print("\n-- Favoritos de", nome)
    for r in executar("MATCH (u:Usuario {nome: $nome})-[:FAVORITOU]->(p:Produto) RETURN p.titulo AS titulo, p.preco AS preco",
                      nome=nome):
        print(r["titulo"], "| R$", r["preco"])


############# main
print("#### a. INSERT ####")
insert_usuario("usr_111222333", "Carlos Silva", "carlos.silva@email.com", "111.222.333-44",
               "Av. Paulista", "1000", "01000-000")
insert_usuario("usr_999888777", "Ana Souza", "ana.souza@email.com", "999.888.777-66",
               "Rua das Flores", "50", "12230-000")
insert_vendedor("vend_555444333", "usr_999888777", "TecSus", "12.345.678/0001-99", 3540, 4.8)
insert_produto("prod_12345", "vend_555444333", "Iphone 12 goat", "Aparelho novo, lacrado na caixa sem garantia.",
               2500.0, 15, "Celulares e Smartphones", "Novo")
insert_produto("prod_67890", "vend_555444333", "Galaxy S21", "Seminovo, com nota fiscal.",
               1800.0, 4, "Celulares e Smartphones", "Usado")
insert_favorito("usr_111222333", "prod_67890")
insert_compra("comp_0001", "usr_111222333", "vend_555444333", "2026-08-26", "Em trânsito", 2530.0, 30.0,
              [{"idProduto": "prod_12345", "quantidade": 1, "preco": 2500.0}])

print("\n#### b. SEARCH ####")
search_usuarios()
search_vendedores()
search_produtos()
search_compras()
search_favoritos("Carlos Silva")

driver.close()
