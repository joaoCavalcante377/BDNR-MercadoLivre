# Exercício 3 - parte 1: 2 produtos do Mercado Livre saem do MongoDB, vão para o Redis e voltam
#   a) Retirar do MongoDB e colocar no Redis
#   b) Manipular os itens no Redis (CRUD)
#   c) Devolver os itens para o MongoDB
import json

from conexao import mongo, redis_con

db = mongo()
con = redis_con()


# ---------------- a) MongoDB -> Redis ----------------
def retirar_do_mongo(id_produto):
    # find_one_and_delete: lê e já tira do MongoDB
    doc = db.produto.find_one_and_delete({"idProduto": id_produto}, {"_id": 0})
    con.set(f"produto:{id_produto}", json.dumps(doc, ensure_ascii=False))   # Create no Redis
    print(f"Retirado do MongoDB e colocado no Redis: produto:{id_produto}")


# ---------------- b) CRUD no Redis ----------------
def ler_redis(id_produto):                                    # Read
    valor = con.get(f"produto:{id_produto}")
    return json.loads(valor) if valor else None


def atualizar_redis(id_produto, campo, valor):                 # Update
    doc = ler_redis(id_produto)
    doc[campo] = valor
    con.set(f"produto:{id_produto}", json.dumps(doc, ensure_ascii=False))
    print(f"Atualizado no Redis: produto:{id_produto} {campo} = {valor}")


def deletar_redis(id_produto):                                 # Delete
    con.delete(f"produto:{id_produto}")


# ---------------- c) Redis -> MongoDB ----------------
def devolver_ao_mongo(id_produto):
    doc = ler_redis(id_produto)
    db.produto.insert_one(doc)
    deletar_redis(id_produto)
    print(f"Devolvido ao MongoDB e apagado do Redis: produto:{id_produto}")


def mostrar_mongo():
    print("   MongoDB.produto:", [p.get("idProduto", p.get("titulo")) for p in db.produto.find()])


def mostrar_redis():
    print("   Redis:", sorted(con.keys("produto:*")))


############# main
ids = ["prod_12345", "prod_67890"]

print("#### Antes ####")
mostrar_mongo()
mostrar_redis()

print("\n#### a) Retirar do MongoDB e colocar no Redis ####")
for i in ids:
    retirar_do_mongo(i)
mostrar_mongo()
mostrar_redis()

print("\n#### b) CRUD no Redis ####")
for i in ids:
    print("Read:", ler_redis(i))
atualizar_redis("prod_12345", "preco", 2299)
atualizar_redis("prod_67890", "estoque", 3)
for i in ids:
    print("Read depois do update:", ler_redis(i))

print("\n#### c) Devolver para o MongoDB (e Delete no Redis) ####")
for i in ids:
    devolver_ao_mongo(i)
mostrar_mongo()
mostrar_redis()
for p in db.produto.find({"idProduto": {"$in": ids}}, {"_id": 0, "idProduto": 1, "titulo": 1, "preco": 1, "estoque": 1}):
    print("  ", p)
