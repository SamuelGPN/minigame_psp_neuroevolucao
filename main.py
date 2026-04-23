import os
# os.environ['OPENBLAS_NUM_THREADS'] = '18'

import multiprocessing
import pickle
import time
from functools import partial

import neat

from src.LiveGraphReporter import LiveGraphReporter
from src.config import CONFIG_INSTANCIAS
from src.main_multiprocessing import eval_single_genome

# if __name__ == '__main__':
#    #  # Carrega a configuração do arquivo de texto
#    #  config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
#    #                       neat.DefaultSpeciesSet, neat.DefaultStagnation,
#    #                       './configs/config-xor')
#    #
#    #  # 2. Carrega o DNA do campeão que você salvou
#    #  #with open('vencedor.pkl', 'rb') as f:
#    #  #   campeao_antigo = pickle.load(f)
#    #
#    #  # 3. Cria uma população NOVA
#    #  p = neat.Population(config)
#    #
#    #  # 4. O PULO DO GATO: Inserir o campeão na nova geração
#    #  # Vamos substituir o primeiro indivíduo da nova população pelo seu campeão
#    #  # Assim, os outros 19 vão "aprender" com ele através do cruzamento
#    # # p.population[1] = campeao_antigo
#    #  # Em vez de neat.Population(config), use:
#    #  #p = neat.Checkpointer.restore_checkpoint('testes_salvos/checkpoint/neat-checkpoint-8')
#    #  # 5. Adiciona os reporters (salvamento automático)
#    #  p.add_reporter(neat.StdOutReporter(True))
#    #  p.add_reporter(neat.Checkpointer(1))
#    #
#    #  input('Para comecar Press Enter...')
#    #  time.sleep(10)
#    #  # 6. Roda o treino para evoluir MAIS ainda
#    #  # Ele vai partir da nota que o campeão já tinha
#    #  winner = p.run(eval_genomes, 150) #n é o numero de geracoes
#    #
#    #  # 5. SALVA O CAMPEÃO FINAL (O arquivo .pkl que você queria)
#    #  with open('testes_salvos/vencedores/vencedor.pkl', 'wb') as f:
#    #      pickle.dump(winner, f)
#    #  print("\nCampeão salvo em vencedor.pkl!")
#
#
#     # Carrega a configuração do arquivo de texto
#     config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
#                       neat.DefaultSpeciesSet, neat.DefaultStagnation,
#                       './configs/config-xor')
#
#     p = neat.Population(config)
#     p.add_reporter(neat.StdOutReporter(True))
#
#     # O num_workers deve ser igual à quantidade de instâncias no CONFIG_INSTANCIAS
#     pe = neat.ParallelEvaluator(num_workers=len(CONFIG_INSTANCIAS),
#                                 eval_function=eval_single_genome)
#
#     input('Para comecar Press Enter...')
#     time.sleep(10)
#     # 6. Roda o treino para evoluir MAIS ainda
#     # Ele vai partir da nota que o campeão já tinha
#     winner = p.run(pe.evaluate, 150)
#
#     # 5. SALVA O CAMPEÃO FINAL (O arquivo .pkl que você queria)
#     with open('testes_salvos/vencedores/vencedor.pkl', 'wb') as f:
#      pickle.dump(winner, f)
#     print("\nCampeão salvo em vencedor.pkl!")


# main.py
import multiprocessing
import neat
import src.main_multiprocessing as mp_logic  # Importa o módulo todo
from src.config import CONFIG_INSTANCIAS


def run_neat():
    # 1. Cria o Manager e a Fila (Dentro do bloco with para segurança)
    with multiprocessing.Manager() as manager:
        fila = manager.Queue()
        for i in CONFIG_INSTANCIAS.keys():
            fila.put(i)

        # 2. O TRUQUE: Cria uma versão da função que JÁ TEM a fila embutida
        # Isso "engana" o NEAT, que acha que a função só recebe (genome, config)
        eval_com_fila = partial(eval_single_genome, fila)

        config = neat.Config(neat.DefaultGenome, neat.DefaultReproduction,
                             neat.DefaultSpeciesSet, neat.DefaultStagnation,
                             './configs/config-xor')  # ajuste o caminho

        p = neat.Population(config)
        # p = neat.Checkpointer.restore_checkpoint('testes_salvos/checkpoint/neat-checkpoint-171')
        # Adiciona os reporters padrão (texto no terminal)
        p.add_reporter(neat.StdOutReporter(True))
        stats = neat.StatisticsReporter()
        p.add_reporter(neat.Checkpointer(1))
        p.add_reporter(stats)


        # ADICIONE ESTA LINHA PARA O GRÁFICO AO VIVO
        p.add_reporter(LiveGraphReporter())

        # 3. Passa a função 'preparada' para o ParallelEvaluator
        pe = neat.ParallelEvaluator(num_workers=len(CONFIG_INSTANCIAS),
                                    eval_function=eval_com_fila)

        input('Para comecar Press Enter...')
        time.sleep(10)
        print('2s')
        time.sleep(2)
        p.run(pe.evaluate, 1000)


if __name__ == '__main__':
    run_neat()
