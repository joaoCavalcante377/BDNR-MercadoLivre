# Exercício 3 - parte 2: autenticação nos menus com sessão temporária (expire do Redis)
# O usuário e a senha (sha256) estão no MongoDB; a sessão fica no Redis e some sozinha após TEMPO_SESSAO segundos.
import hashlib
import json

from conexao import mongo, redis_con

TEMPO_SESSAO = 30  # segundos

db = mongo()
con = redis_con()


def login():
    email = input("E-mail: ")
    senha = hashlib.sha256(input("Senha: ").encode()).hexdigest()
    usuario = db.usuario.find_one({"email": email, "senha": senha})
    if not usuario:
        print("E-mail ou senha inválidos\n")
        return None
    chave = f"sessao:{email}"
    con.set(chave, json.dumps({"nome": usuario["nome"], "idUsuario": usuario["idUsuario"]}))
    con.expire(chave, TEMPO_SESSAO)
    print(f"Bem-vindo, {usuario['nome']}! Sua sessão expira em {TEMPO_SESSAO}s\n")
    return chave


def sessao_ativa(chave):
    if chave and con.exists(chave):
        return True
    print("Sessão expirada ou inexistente. Faça login novamente.\n")
    return False


def menu_produtos():
    for p in db.produto.find({}, {"_id": 0, "titulo": 1, "preco": 1, "estoque": 1}):
        print("  ", p)


def menu_minhas_compras(chave):
    id_usuario = json.loads(con.get(chave))["idUsuario"]
    for c in db.compra.find({"idComprador": id_usuario}, {"_id": 0, "idCompra": 1, "status": 1, "valorTotal": 1}):
        print("  ", c)


chave = None
key = ""
while key != "S":
    print("1-Login")
    print("2-Ver produtos")
    print("3-Minhas compras")
    print("4-Tempo restante da sessão")
    print("5-Logout")
    key = input("Digite a opção desejada? (S para sair) ").upper()

    if key == "1":
        chave = login()
    elif key in ("2", "3", "4", "5"):
        if not sessao_ativa(chave):
            chave = None
            continue
        if key == "2":
            menu_produtos()
        elif key == "3":
            menu_minhas_compras(chave)
        elif key == "4":
            print(f"Sessão expira em {con.ttl(chave)}s")
        elif key == "5":
            con.delete(chave)
            chave = None
            print("Logout feito")
        print()

print("Tchau Prof...")
