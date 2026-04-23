import matplotlib.pyplot as plt
import neat


class LiveGraphReporter(neat.reporting.BaseReporter):
    def __init__(self):
        self.generations = []
        self.max_fitness = []
        self.avg_fitness = []
        plt.ion()  # Liga o modo interativo do Matplotlib
        self.fig, self.ax = plt.subplots()

    def post_evaluate(self, config, population, species, best_genome):
        # Coleta os dados da geração que acabou de rodar
        gen = len(self.generations)
        self.generations.append(gen)

        fitnesses = [c.fitness for c in population.values() if c.fitness is not None]
        self.max_fitness.append(max(fitnesses))
        self.avg_fitness.append(sum(fitnesses) / len(fitnesses))

        # Atualiza o gráfico
        self.ax.clear()
        self.ax.plot(self.generations, self.max_fitness, label="Máximo")
        self.ax.plot(self.generations, self.avg_fitness, label="Média")
        self.ax.set_title(f"Geração {gen} - Treino ao Vivo")
        self.ax.legend()
        plt.pause(0.1)  # Pausa curta para o gráfico renderizar
