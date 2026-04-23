import time

import neat
import numpy as np
import pyautogui
from pywinauto.keyboard import send_keys

from src.GUI_automation import acionar_f4_por_pid
from src.config import CONFIG_INSTANCIAS
from src.mem_controller import alterar_valor_mem, ler_valor_mem, pegar_endereco_atualizado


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


def eval_single_genome(fila, genome, config): # <--- Recebe 'fila' aqui
    idx = fila.get() # Agora 'fila' é o objeto real vindo do main
    time.sleep(idx * 0.2)

    try:
        # 2. Pega os dados da instância correspondente
        dados = CONFIG_INSTANCIAS[idx]
        pid = dados['pid']
        base = dados['base']

        # salvar_estado_inicial(pid, base)
        # time.sleep(1000)
        net = neat.nn.FeedForwardNetwork.create(genome, config)

        vida_endereco = pegar_endereco_atualizado(base, 'vida')
        combustivel_endereco = pegar_endereco_atualizado(base, 'combustivel')
        pontuacao_endereco = pegar_endereco_atualizado(base, 'pontuacao')
        recorde_endereco = pegar_endereco_atualizado(base, 'recorde')
        direcao_car_endereco = pegar_endereco_atualizado(base, 'direcao_car')
        coord_x_endereco = pegar_endereco_atualizado(base, 'x')
        coord_y_endereco = pegar_endereco_atualizado(base, 'y')
        coord_x_inimigo_endereco = pegar_endereco_atualizado(base, 'x_ini')
        coord_y_inimigo_endereco = pegar_endereco_atualizado(base, 'y_ini')
        aplicar_direcao_car_endereco = pegar_endereco_atualizado(base, 'aplicar_direcao_car')
        pausar_endereco = pegar_endereco_atualizado(base, 'pausar')
        contador_band_geral_endereco = pegar_endereco_atualizado(base, 'contador_band_geral')
        bloco_base_mapa_1_endereco = pegar_endereco_atualizado(base, 'bloco_base_mapa_1')

        endereco_base_mapa_1 = bloco_base_mapa_1_endereco
        tempo_limite = 180  # minutos em segundos
        pontuacao_anterior = 0
        largura_pista = 32
        altura_pista = 56
        fitness = 0
        lista_coord = []
        contador_coord_repetida = 0
        contador_band_geral_anterior = 0
        coord_x_car_anterior = 15
        coord_y_car_anterior = 51
        coord_x_inimigo_anterior = None
        coord_y_inimigo_anterior = None
        lista_valores_blocos_cima_anterior = []
        lista_valores_blocos_baixo_anterior = []
        lista_valores_blocos_dir_anterior = []
        lista_valores_blocos_esq_anterior = []
        vida = 3
        ponto_fuel = False
        bonus_inicial = True
        coord_x_y_list = []
        proximidade_band_dir = -1
        proximidade_band_esq = -1
        proximidade_band_cima = -1
        proximidade_band_baixo = -1
        proximidade_band_dir_anterior = proximidade_band_dir
        proximidade_band_esq_anterior = proximidade_band_esq
        proximidade_band_cima_anterior = proximidade_band_cima
        proximidade_band_baixo_anterior = proximidade_band_baixo
        lista_coord_band = []

        acionar_f4_por_pid(pid)
        time.sleep(1)
        while (pontuacao_anterior != ler_valor_mem(pid, pontuacao_endereco) or
               ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1) != coord_x_car_anterior or
               ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1) != coord_y_car_anterior or
               ler_valor_mem(pid, contador_band_geral_endereco) != 0 or
               vida != ler_valor_mem(pid, vida_endereco)):

            acionar_f4_por_pid(pid)
            time.sleep(1)


            # pontuacao = ler_valor_mem(pid, pontuacao_endereco)
            # coord_x_car = ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1)
            # coord_y_car = ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1)

        while ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1) == coord_y_car_anterior:
            pass

        tempo_inicio_genoma = time.time()  # Registra o início da partida desse genoma
        while True:
            pontuacao = ler_valor_mem(pid, pontuacao_endereco)
            # time.sleep(0.016)
            time.sleep(0.08)
            # Agora o valor vai de 0.0 (início) até 1.0 (fim do tempo)

            tempo_decorrido = time.time() - tempo_inicio_genoma


            #recorde_global = ler_valor_mem(pid, recorde_endereco)

            # Bônus por estar vivo (estimula a IA a não se suicidar)
            #fitness += 0.05

            coord_x_car = ler_valor_mem(pid, coord_x_endereco, tipo_bytes=1) + 1
            coord_y_car = ler_valor_mem(pid, coord_y_endereco, tipo_bytes=1) + 1
            coord_x_inimigo = ler_valor_mem(pid, coord_x_inimigo_endereco, tipo_bytes=1) + 1
            coord_y_inimigo = ler_valor_mem(pid, coord_y_inimigo_endereco, tipo_bytes=1) + 1



            qtd_bloco_posicao_car = (coord_x_car + ((coord_y_car - 1) * 32))
            qtd_bloco_posicao_car_inimigo = (coord_x_inimigo + (coord_y_inimigo - 1) * 32)

            endereco_posicao_car_mapa_1 = int(endereco_base_mapa_1, 16) + qtd_bloco_posicao_car
            endereco_posicao_car_ini_mapa_1 = int(endereco_base_mapa_1, 16) + qtd_bloco_posicao_car_inimigo

            lista_enderecos_blocos_x_positivo = [
                hex(endereco_posicao_car_mapa_1 + n) for n in
                range(32 - coord_x_car + 1 if (32 - coord_x_car) <= 25 else 25)
            ]
            lista_enderecos_blocos_x_negativo = [
                hex(endereco_posicao_car_mapa_1 - n) for n in
                range(coord_x_car if coord_x_car <= 25 else 25)
            ]

            lista_enderecos_blocos_y_positivo = [
                hex(endereco_posicao_car_mapa_1 + (32 * n)) for n in
                range(56 - coord_y_car + 1 if 56 - coord_y_car <= 45 else 45)
            ]

            lista_enderecos_blocos_y_negativo = [
                hex(endereco_posicao_car_mapa_1 - (32 * n)) for n in
                range(coord_y_car if coord_y_car <= 45 else 45)
            ]


            lista_valores_blocos_dir = [int(ler_valor_mem(pid, n, tipo_bytes=1)) for n in
                                        lista_enderecos_blocos_x_positivo]
            if 17 in lista_valores_blocos_dir:
                proximidade_cascalho = lista_valores_blocos_dir.index(17) + 1
                if proximidade_cascalho < 2:
                    # print('foooi1')
                    # fitness -= 15
                    vida -= 1


            lista_valores_blocos_esq = [int(ler_valor_mem(pid, n, tipo_bytes=1)) for n in
                                        lista_enderecos_blocos_x_negativo]
            if 17 in lista_valores_blocos_esq :
                proximidade_cascalho = lista_valores_blocos_esq.index(17) + 1
                if proximidade_cascalho < 2:
                    # print('foooi2')
                    # fitness -= 15
                    vida -= 1


            lista_valores_blocos_baixo = [int(ler_valor_mem(pid, n, tipo_bytes=1)) for n in
                                         lista_enderecos_blocos_y_positivo]
            if 17 in lista_valores_blocos_baixo:
                proximidade_cascalho = lista_valores_blocos_baixo.index(17) + 1
                if proximidade_cascalho < 2:
                    #print('foooi3')
                    # fitness -= 15
                    vida -= 1


            lista_valores_blocos_cima = [int(ler_valor_mem(pid, n, tipo_bytes=1)) for n in
                                        lista_enderecos_blocos_y_negativo]
            if 17 in lista_valores_blocos_cima:
                proximidade_cascalho = lista_valores_blocos_cima.index(17) + 1
                if proximidade_cascalho < 2:
                    # print('foooi4')
                    # fitness -= 15
                    vida -= 1

            # def ganhar_pontos_prox_bandeira():
            #     ftnss = 0

            if 20 in lista_valores_blocos_dir:
                proximidade_band_dir = lista_valores_blocos_dir.index(20)

                # print(f"prox_dir: {proximidade_band_dir}")
                #ftnss = (0.1 * (contador_band_geral_anterior + 1)) / proximidade_band
            elif pontuacao_anterior != ler_valor_mem(pid, pontuacao_endereco): #proximidade_band_dir_anterior == 1 and :
                proximidade_band_dir = 0
                if (coord_x_car, coord_y_car) not in lista_coord_band:
                    lista_coord_band.append((coord_x_car, coord_y_car))
                    fitness += 20

            if 20 in lista_valores_blocos_esq:
                proximidade_band_esq = lista_valores_blocos_esq.index(20)
                # print(f"prox_esq: {proximidade_band_esq}")
                #ftnss = (0.1 * (contador_band_geral_anterior + 1)) / proximidade_band
            elif pontuacao_anterior != ler_valor_mem(pid, pontuacao_endereco):#proximidade_band_esq_anterior == 1 and
                proximidade_band_baixo = 0
                if (coord_x_car, coord_y_car) not in lista_coord_band:
                    lista_coord_band.append((coord_x_car, coord_y_car))
                    fitness += 20


            if 20 in lista_valores_blocos_baixo:
                proximidade_band_baixo = lista_valores_blocos_baixo.index(20)
                # print(f"prox_baixo: {proximidade_band_baixo}")
                #ftnss = (0.1 * (contador_band_geral_anterior + 1)) / proximidade_band
            elif pontuacao_anterior != ler_valor_mem(pid, pontuacao_endereco):#proximidade_band_baixo_anterior == 1 and
                proximidade_band_baixo = 0
                if (coord_x_car, coord_y_car) not in lista_coord_band:
                    lista_coord_band.append((coord_x_car, coord_y_car))
                    fitness += 20

            if 20 in lista_valores_blocos_cima:
                proximidade_band_cima = lista_valores_blocos_cima.index(20)

                # print(f"prox_cima: {proximidade_band_cima}")
                #ftnss = (0.1 * (contador_band_geral_anterior + 1)) / proximidade_band
            elif pontuacao_anterior != ler_valor_mem(pid, pontuacao_endereco):#proximidade_band_cima_anterior == 1 and
                proximidade_band_cima = 0
                if (coord_x_car, coord_y_car) not in lista_coord_band:
                    lista_coord_band.append((coord_x_car, coord_y_car))
                    fitness += 20

                # return ftnss

            if [coord_x_car, coord_y_car] not in coord_x_y_list:
                coord_x_y_list.append([coord_x_car, coord_y_car])
                if (proximidade_band_baixo != -1 or
                    proximidade_band_cima != -1 or
                    proximidade_band_esq != -1 or
                    proximidade_band_dir != -1):
                    fitness += 1 * (contador_band_geral_anterior + 1)
                else:
                    fitness += 0.3 * (contador_band_geral_anterior + 1)

            posicao_carro_mapa = ler_valor_mem(pid, hex(endereco_posicao_car_mapa_1), tipo_bytes=1)
            posicao_carro_ini_mapa = ler_valor_mem(pid, hex(endereco_posicao_car_ini_mapa_1), tipo_bytes=1)


            contador_band_geral = ler_valor_mem(pid, contador_band_geral_endereco)
            if contador_band_geral > contador_band_geral_anterior:
                # fitness += contador_band_geral * 25
                contador_band_geral_anterior = contador_band_geral


            # lista_coord.append((coord_x_car, coord_y_car))
            # if len(lista_coord) > 300:
            #     lista_coord.pop(0)
            # total_coord_proximas = sum(1 for x, y in lista_coord
            #                            if abs(x - coord_x_car) <= 2 and abs(y - coord_y_car) <= 2)

            # if total_coord_proximas > 100 and pontuacao_anterior == ler_valor_mem(pid, pontuacao_endereco):
            #     #fitness -= 0.001 #/ (((tempo_limite - (tempo_decorrido + 1)) / 500)+((11 - (contador_band_geral+1))*100))
            #     contador_coord_repetida +=1
            #     if contador_coord_repetida >= 20:
            #         # if (20 in lista_valores_blocos_baixo or
            #         #     20 in lista_valores_blocos_cima or
            #         #     20 in lista_valores_blocos_esq or
            #         #     20 in lista_valores_blocos_dir):
            #         #     #fitness -= 35
            #         # else:
            #         #     #fitness -= 50
            #         # alterar_valor_mem(pid, pausar_endereco, 4)
            #         # #print('Ficou na mesma pos varias vezes')
            #         # break
            #         #fitness -= 0.001
            #         # if contador_coord_repetida >= 1000:
            #         print(f'Fim do Genoma! Fitness Total: {fitness}')
            #         alterar_valor_mem(pid, pausar_endereco, 4)
            #         break
            #
            # # elif total_coord_proximas > 15 and pontuacao_anterior != pontuacao:
            # #     ponto_fuel = True
            # #     #fitness += 0.1 * ((tempo_decorrido / 10) * (contador_band_geral+1))
            # #     #time.sleep(0.1)
            # #     pontuacao_anterior = ler_valor_mem(pid, pontuacao_endereco)
            # #     # time.sleep(0.1)
            # #     #fitness += ganhar_pontos_prox_bandeira(fitness)
            # #     continue
            # # elif pontuacao_anterior == pontuacao and ponto_fuel == True:
            # #         lista_coord.pop(0)
            # #         contador_coord_repetida = 0
            # #         #fitness += 0.1 * ((tempo_decorrido / 10) * (contador_band_geral + 1))
            # #         ponto_fuel = False
            # else:
            #     #print('Entrou if 3')
            #     contador_coord_repetida = 0
            #     #fitness += 0.01
            #     #fitness += ganhar_pontos_prox_bandeira()


            # Para a esquerda
            while len(lista_valores_blocos_esq) <= 24:
                lista_valores_blocos_esq.append(-1)

            # Para a direita
            while len(lista_valores_blocos_dir) <= 24:
                lista_valores_blocos_dir.append(-1)

            # Para a baixo
            while len(lista_valores_blocos_baixo) <= 44:
                lista_valores_blocos_baixo.append(-1)

            # Para a cima
            while len(lista_valores_blocos_cima) <= 44:
                lista_valores_blocos_cima.append(-1)



            if (
                lista_valores_blocos_cima[0] == 128 or
                lista_valores_blocos_baixo[0] == 128 or
                lista_valores_blocos_esq[0] == 128 or
                lista_valores_blocos_dir[0] == 128 or
                lista_valores_blocos_cima[1] == 128 or
                lista_valores_blocos_baixo[1] == 128 or
                lista_valores_blocos_esq[1] == 128 or
                lista_valores_blocos_dir[1] == 128 or
                lista_valores_blocos_cima[2] == 128 or
                lista_valores_blocos_baixo[2] == 128 or
                lista_valores_blocos_esq[2] == 128 or
                lista_valores_blocos_dir[2] == 128
            ):
                fitness -= 1

            vida = ler_valor_mem(pid, vida_endereco)
            if vida != 3:
                fitness -= 35
                alterar_valor_mem(pid, pausar_endereco, 4)
                print(f'Fim do Genoma! Fitness Total: {fitness}')
                break

            if tempo_decorrido > tempo_limite:
                fitness -= 35
                alterar_valor_mem(pid, pausar_endereco, 4)
                print(f'Fim do Genoma! Fitness Total: {fitness}')
                break

            # if (
            #     # contador_block_loop <= 1 and
            #     # vida == 3 and
            #     coord_x_car == coord_x_car_anterior and
            #     coord_y_car == coord_y_car_anterior and
            #     # coord_x_inimigo == coord_x_inimigo_anterior and
            #     # coord_y_inimigo == coord_y_inimigo_anterior and
            #     lista_valores_blocos_cima == lista_valores_blocos_cima_anterior and
            #     lista_valores_blocos_baixo == lista_valores_blocos_baixo_anterior and
            #     lista_valores_blocos_dir == lista_valores_blocos_dir_anterior and
            #     lista_valores_blocos_esq == lista_valores_blocos_esq_anterior):
            #     #fitness = fitness_anterior
            #     # contador_block_loop += 1
            #     continue
            # contador_block_loop = 0


            inputs = [
                #fitness / 10000,
                contador_band_geral / 10,
                -1.0 if proximidade_band_dir == -1 else proximidade_band_dir / 24,
                -1.0 if proximidade_band_esq == -1 else proximidade_band_esq / 24,
                -1.0 if proximidade_band_cima == -1 else proximidade_band_cima / 44,
                -1.0 if proximidade_band_baixo == -1 else proximidade_band_baixo / 44,
                #pontuacao / max(1, recorde_global),
                #tempo_decorrido / tempo_limite,
                #(0 if total_coord_proximas == 0 else ((total_coord_proximas + 9) // 10) * 10) / 160,
                #total_coord_proximas / 320,
                #qtd_bloco_posicao_car / qtd_bloco_posicao_car_inimigo,
                coord_x_car / coord_x_inimigo,
                coord_y_car / coord_y_inimigo,
                coord_x_car / largura_pista,
                coord_y_car / altura_pista,
                coord_x_inimigo / largura_pista,
                coord_y_inimigo / altura_pista,
                # (0 if coord_x_car == 0 else ((coord_x_car + 1) // 2) * 2) / largura_pista,
                # (0 if coord_y_car == 0 else ((coord_y_car + 1) // 2) * 2) / altura_pista,
                # (0 if coord_x_inimigo == 0 else ((coord_x_inimigo + 1) // 2) * 2) / largura_pista,
                # (0 if coord_y_inimigo == 0 else ((coord_y_inimigo + 1) // 2) * 2) / altura_pista,
                lista_valores_blocos_esq[0]/ 128, #Era pppra ser 128 porém acresento +1 devido a ter 0 na lista
                lista_valores_blocos_esq[1] / 128,
                lista_valores_blocos_esq[2] / 128,
                #lista_valores_blocos_esq[3] / 128,
                lista_valores_blocos_dir[0] / 128,
                lista_valores_blocos_dir[1] / 128,
                lista_valores_blocos_dir[2] / 128,
                #lista_valores_blocos_dir[3] / 128,
                lista_valores_blocos_baixo[0] / 128,
                lista_valores_blocos_baixo[1] / 128,
                lista_valores_blocos_baixo[2] / 128,
                #lista_valores_blocos_baixo[3] / 128,
                lista_valores_blocos_cima[0] / 128,
                lista_valores_blocos_cima[1] / 128,
                lista_valores_blocos_cima[2] / 128,
                #lista_valores_blocos_cima[3] / 128
            ]

            # 3. A IA TOMA A DECISÃO
            output = net.activate(inputs)
            decisao = np.argmax(output)

            # 2. Mapeia a decisão para o valor que o jogo entende
            # (A ordem aqui depende de como você configurou os outputs no NEAT)
            if decisao == 0:  # Cima
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 0, 2)
                #alterar_valor_mem(pid, aplicar_direcao_car_endereco, 0, 2)
                # if total_coord_proximas < 5:
                #     fitness += 0.5

            elif decisao == 1:  # Baixo
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 2, 2)
                #alterar_valor_mem(pid, aplicar_direcao_car_endereco, 2, 2)
                # if total_coord_proximas < 5:
                #
                #     fitness += 0.5

            elif decisao == 2:  # Esquerda
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 3, 2)
                #alterar_valor_mem(pid, aplicar_direcao_car_endereco, 3, 2)
                # if total_coord_proximas < 5:
                #
                #     fitness += 0.5

            elif decisao == 3:  # Direita
                alterar_valor_mem(pid, aplicar_direcao_car_endereco, 1, 2)
                #alterar_valor_mem(pid, aplicar_direcao_car_endereco, 1, 2)
                # #if total_coord_proximas < 5:
                #
                # fitness += 0.5

            #

            if bonus_inicial and coord_x_car != coord_x_car_anterior and coord_y_car != coord_y_car_anterior:
                # print(coord_x_car_anterior)
                # print(coord_x_car_anterior)
                # print(coord_x_car)
                # print(coord_y_car)
                fitness += 6
                bonus_inicial = False

            coord_x_car_anterior = coord_x_car
            coord_y_car_anterior = coord_y_car
            coord_x_inimigo_anterior = coord_x_inimigo
            coord_y_inimigo_anterior = coord_y_inimigo
            lista_valores_blocos_cima_anterior = lista_valores_blocos_cima
            lista_valores_blocos_baixo_anterior = lista_valores_blocos_baixo
            lista_valores_blocos_dir_anterior = lista_valores_blocos_dir
            lista_valores_blocos_esq_anterior = lista_valores_blocos_esq
            #fitness_anterior = fitness
            pontuacao_anterior = pontuacao
            proximidade_band_dir_anterior = proximidade_band_dir
            proximidade_band_esq_anterior = proximidade_band_esq
            proximidade_band_cima_anterior = proximidade_band_cima
            proximidade_band_baixo_anterior = proximidade_band_baixo
            proximidade_band_dir = -1
            proximidade_band_esq = -1
            proximidade_band_cima = -1
            proximidade_band_baixo = -1

        return fitness
    finally:
        # 6. MUITO IMPORTANTE: Devolve o índice para a fila!
        fila.put(idx)





