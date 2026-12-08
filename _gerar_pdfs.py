# Gera um HTML por exercício (enunciado + código + saída); o Edge headless converte em PDF.
import html
from pathlib import Path

P = Path(__file__).parent
ALUNO = "João Cavalcante"

EXERCICIOS = {
    2: ("MongoDB Atlas", [
        "Implemente em Python as funções de manipulação da Base de Dados Não Relacional do Mercado Livre (EX1) criado no MongoDB",
        "a. Insert em todas as coleções", "b. Update em todas as coleções",
        "c. Search em todas as coleções", "d. Delete em todas as coleções"],
        [("ex2_mongo.py", "saida_ex2_mongo.txt")]),
    3: ("Redis (chave-valor)", [
        "1) Implemente em Python a retirada de 2 itens do Projeto Mercado Livre armazenado no MongoDB para o Redis",
        "a) Retirar do MongoDB e colocar no Redis", "b) Manipular os itens no Redis (CRUD)",
        "c) Devolver os itens para o MongoDB",
        "2) Implemente em Python um sistema de autenticação (nos menus da aplicação) com sessão temporária "
        "utilizando a função expire do Redis."],
        [("ex3_redis_produtos.py", "saida_ex3_redis_produtos.txt"),
         ("ex3_redis_login.py", "saida_ex3_login.txt")]),
    4: ("Cassandra (DataStax Astra)", [
        "Implemente em Python as funções de manipulação da Base de Dados Não Relacional do Mercado Livre (EX1) no Cassandra",
        "a. Insert em todas as coleções (Usuário, Vendedor, Produto, Compra)", "b. Update em Usuário",
        "c. Search em Produto", "d. Delete em Compra"],
        [("ex4_cassandra.py", "saida_ex4_cassandra.txt")]),
    5: ("Neo4j (AuraDB)", [
        "Implemente em Python as funções de manipulação da Base de Dados Não Relacional do Mercado Livre (EX1) no Neo4j",
        "a. Insert em todas as coleções (Usuário, Vendedor, Produto, Compra)", "b. Search em todas as coleções"],
        [("ex5_neo4j.py", "saida_ex5_neo4j.txt")]),
}

CSS = """
body{font-family:Calibri,Arial,sans-serif;margin:0;color:#111}
h1{text-align:center;font-size:20px;margin:0 0 4px} h2{text-align:center;font-weight:normal;font-size:18px;margin:0 0 14px}
.aluno{text-align:center;margin-bottom:16px} h3{font-size:15px;border-bottom:1px solid #999;padding-bottom:2px;margin:18px 0 6px}
ul{margin:4px 0 0;padding-left:20px} li{margin:2px 0}
pre{font-family:Consolas,monospace;font-size:9.5px;background:#f5f5f5;border:1px solid #ddd;padding:8px;white-space:pre-wrap;word-break:break-word}
pre.saida{background:#111;color:#e8e8e8}
"""


def bloco(titulo, arquivo, classe=""):
    texto = (P / arquivo).read_text(encoding="utf-8")
    return f"<h3>{titulo}</h3><pre class='{classe}'>{html.escape(texto)}</pre>"


for n, (banco, enunciado, partes) in EXERCICIOS.items():
    corpo = [f"<h1>Disciplina: Banco de Dados Não Relacional</h1><h2>Exercício {n} – {banco}</h2>",
             f"<div class='aluno'>Aluno: {ALUNO}</div>",
             "<h3>Enunciado</h3><ul>" + "".join(f"<li>{html.escape(e)}</li>" for e in enunciado) + "</ul>",
             bloco("conexao.py (conexão; credenciais no arquivo .env)", "conexao.py")]
    for codigo, saida in partes:
        corpo.append(bloco(codigo, codigo))
        corpo.append(bloco(f"Execução: python {codigo}", saida, "saida"))
    pagina = f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(corpo)}</body></html>"
    (P / f"_ex{n}.html").write_text(pagina, encoding="utf-8")
    print("ok", n)
