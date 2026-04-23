import time

import neat
import numpy as np
import pyautogui
from pywinauto.keyboard import send_keys

from src.mem_controller import alterar_valor_mem, ler_valor_mem, pegar_endereco_atualizado, enviar_f4_instancia


def verificar_img_vidas(caminho_imagem):
    try:
        pyautogui.locateOnScreen(caminho_imagem, confidence=0.8)
        return True
    except:
        return False

def apertar_botao(btn):
    send_keys(f'{{{btn} down}}')
    time.sleep(0.1)
    send_keys(f'{{{btn} up}}')

def eval_genomes(genomes, config):
    pid = 15472
    endereco_base_atual = 0x284cca90000

    vida_endereco = pegar_endereco_atualizado(endereco_base_atual, 'vida')
    combustivel_endereco = pegar_endereco_atualizado(endereco_base_atual, 'combustivel')
    pontuacao_endereco = pegar_endereco_atualizado(endereco_base_atual, 'pontuacao')
    recorde_endereco = pegar_endereco_atualizado(endereco_base_atual, 'recorde')
    direcao_car_endereco = pegar_endereco_atualizado(endereco_base_atual, 'direcao_car')
    coord_x_endereco = pegar_endereco_atualizado(endereco_base_atual, 'x')
    coord_y_endereco = pegar_endereco_atualizado(endereco_base_atual, 'y')
    coord_x_inimigo_endereco = pegar_endereco_atualizado(endereco_base_atual, 'x_ini')
    coord_y_inimigo_endereco = pegar_endereco_atualizado(endereco_base_atual, 'y_ini')
    aplicar_direcao_car_endereco = pegar_endereco_atualizado(endereco_base_atual, 'aplicar_direcao_car')

    recorde_global = ler_valor_mem(pid, recorde_endereco)
    for genome_id, genome in genomes:
        genome.fitness = 0.0  # Garante que nunca seja None

        #apertar_botao('RIGHT')
        #apertar_botao('p')
        enviar_f4_instancia(pid)  # Seu botão de reset/load state
        #while not verificar_img_vidas('./vidas2.png'):
        #    pass

        # Cria o cérebro da IA
        net = neat.nn.FeedForwardNetwork.create(genome, config)

        tempo_inicio_genoma = time.time()  # Registra o início da partida desse genoma
        vida_anterior = 3
        tempo_limite = 100  # 2 minutos em segundos
        pontuacao_anterior = 0
        largura_pista = 31
        altura_pista = 83

        genome.fitness = 0

        # --- LOOP AO VIVO ---
        while True:
            time.sleep(0.15)

            # Agora o valor vai de 0.0 (início) até 1.0 (fim do tempo)
            tempo_decorrido = time.time() - tempo_inicio_genoma


            pontuacao = ler_valor_mem(pid, pontuacao_endereco)
            # while True:
            #     pontuacao_anterior_agora = ler_valor_mem(pid, pontuacao_endereco)
            #     time.sleep(0.3)
            #     pontuacao = ler_valor_mem(pid, pontuacao_endereco)
            #     if pontuacao == pontuacao_anterior_agora:
            #         break

            # Atualiza o recorde global
            if pontuacao > recorde_global:
                recorde_global = pontuacao

            # --- AQUI ENTRA O INCENTIVO (RECOMPENSA) ---
            # Se ganhou pontos desde o último frame, dá um "prêmio" na fitness
            if pontuacao > pontuacao_anterior:
                diff = pontuacao - pontuacao_anterior
                # genome.fitness += diff * 0.5 # Multiplicador de incentivo
                genome.fitness += 200
                # Atualiza a referência para o próximo frame
                pontuacao_anterior = pontuacao

            # Bônus por estar vivo (estimula a IA a não se suicidar)
            genome.fitness += 0.05



            coord_x_car = ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1)
            coord_y_car = ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1)
            coord_x_inimigo = ler_valor_mem(pid, coord_x_inimigo_endereco, tipo_bytes=1)
            coord_y_inimigo = ler_valor_mem(pid, coord_y_inimigo_endereco, tipo_bytes=1)

            coord_car = (coord_x_car * coord_y_car) + 1
            coord_car_inimigo = (coord_x_inimigo * coord_y_inimigo) + 1

            time.sleep(0.15)
            coord_x_car_agora = ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1)
            coord_y_car_agora = ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1)
            coord_x_inimigo_agora = ler_valor_mem(pid, coord_x_inimigo_endereco, tipo_bytes=1)
            coord_y_inimigo_agora = ler_valor_mem(pid, coord_y_inimigo_endereco, tipo_bytes=1)

            coord_car_agora = (coord_x_car_agora * coord_y_car_agora) + 1
            coord_car_inimigo_agora = (coord_x_inimigo_agora * coord_y_inimigo_agora) + 1

            while coord_car_agora == coord_car and coord_car_inimigo_agora == coord_car_inimigo:
                # print(f'Carro parado!')
                coord_x_car_agora = ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1)
                coord_y_car_agora = ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1)
                coord_x_inimigo_agora = ler_valor_mem(pid, coord_x_inimigo_endereco, tipo_bytes=1)
                coord_y_inimigo_agora = ler_valor_mem(pid, coord_y_inimigo_endereco, tipo_bytes=1)

                coord_car_agora = (coord_x_car_agora * coord_y_car_agora) + 1
                coord_car_inimigo_agora = (coord_x_inimigo_agora * coord_y_inimigo_agora) + 1

            margem = 1
            # Verifica se a diferença no X e no Y está dentro da margem
            if abs(coord_x_car - coord_x_inimigo) <= margem and \
                    abs(coord_y_car - coord_y_inimigo) <= margem:
                genome.fitness -= 50
                # print("Colisão ou proximidade detectada!")


            vida = ler_valor_mem(pid, vida_endereco)
            # combustivel = ler_valor_mem(pid, combustivel_endereco)

            if vida < vida_anterior:
                genome.fitness -= 100
                vida_anterior = vida

            # 4. CRITÉRIO DE PARADA
            if vida <= 2:
                # A fitness final já foi acumulada durante o loop
                print(f'Fim do Genoma! Fitness Total: {genome.fitness}')
                break



            inputs = [
                pontuacao / max(1, recorde_global),
                tempo_decorrido / tempo_limite,
                coord_car / coord_car_inimigo,
                coord_x_car / largura_pista,
                coord_y_car / altura_pista,
                coord_x_inimigo / largura_pista,
                coord_y_inimigo / altura_pista
            ]

            # 3. A IA TOMA A DECISÃO
            output = net.activate(inputs)
            decisao = np.argmax(output)

            # 2. Mapeia a decisão para o valor que o jogo entende
            # (A ordem aqui depende de como você configurou os outputs no NEAT)
            if decisao == 0:  # Cima
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 0, 2)
            elif decisao == 1:  # Baixo
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 2, 2)
            elif decisao == 2:  # Esquerda
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 3, 2)
            elif decisao == 3:  # Direita
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 1, 2)

            if tempo_decorrido > tempo_limite:
                # PENALIDADE: Perde muitos pontos ou interrompe

                #genome.fitness -= 1000
                break





