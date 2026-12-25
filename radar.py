import time
from datetime import datetime
import pygetwindow as gw

def obter_janela_ativa():
    janela = gw.getActiveWindow()
    if janela is not None and janela.title:
        return janela.title
    return "Tela Bloqueada / Área de Trabalho"

print("=== RADAR DE DISCIPLINA INICIADO ===")
janela_anterior = ""
inicio_atividade = datetime.now()

try:
    while True:
        janela_atual = obter_janela_ativa()
        
        if janela_atual != janela_anterior:
            agora = datetime.now()
            if janela_anterior != "":
                duracao = (agora - inicio_atividade).seconds
                print(f"[{inicio_atividade.strftime('%H:%M:%S')} -> {agora.strftime('%H:%M:%S')}] ({duracao}s) | {janela_anterior}")
            
            janela_anterior = janela_atual
            inicio_atividade = agora
            
        time.sleep(2)
except KeyboardInterrupt:
    print("\n=== MONITORAMENTO ENCERRADO ===")