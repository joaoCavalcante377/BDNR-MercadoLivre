# simula um usuário digitando no menu (mostra o que foi digitado) e espera a sessão expirar
import builtins, time, runpy
respostas = ["2",                                  # sem login
             "1", "carlos.silva@email.com", "errada",   # senha errada
             "1", "carlos.souza@email.com", "123456",   # login ok
             "4", "2", "3",
             ("espera", 31), "4",                  # sessão expirou
             "1", "ana.souza@email.com", "abcdef", "5", "2", "S"]
original = builtins.input
def fake(prompt=""):
    r = respostas.pop(0)
    if isinstance(r, tuple):
        print(f"\n... aguardando {r[1]}s sem fazer nada ...\n"); time.sleep(r[1]); r = respostas.pop(0)
    print(prompt + r)
    return r
builtins.input = fake
runpy.run_path("ex3_redis_login.py", run_name="__main__")
