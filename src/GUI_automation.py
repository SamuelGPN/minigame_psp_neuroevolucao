import time

from pywinauto import Application


def acionar_f4_por_pid(pid_alvo):
    for _ in range(30):
        time.sleep(1)
        try:
            # Conecta à instância específica do PPSSPP pelo PID
            app = Application().connect(process=pid_alvo)

            # Seleciona a janela principal do PPSSPP
            # O 'top_window()' pega a janela ativa desse PID específico
            janela = app.top_window()

            # Traz a janela para frente (opcional, mas aumenta a chance de sucesso)
            janela.set_focus()

            # Envia a tecla F4
            # '{F4 down}' e '{F4 up}' simula o pressionamento real
            janela.type_keys('{F4}')

            #print(f"F4 enviado para o processo {pid_alvo}")
            return
        except Exception as e:
            print(f"Erro ao enviar comando para o PID {pid_alvo}: {e}")