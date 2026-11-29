import csv
import matplotlib.pyplot as plt


def carregar_dados(caminho_csv: str):
    with open(caminho_csv, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plotar_metrica(dados, coluna_media: str, ylabel: str, arquivo_saida: str):
    plt.figure(figsize=(7.5, 4.5))

    series = [
        ("BST", "crescente", "BST - Crescente", "black", "-", "o"),
        ("BST", "quase_ordenada", "BST - Quase Ordenada", "dimgray", "--", "s"),
        ("BST", "aleatoria", "BST - Aleatória", "gray", ":", "^"),
        ("AVL", "crescente", "AVL - Crescente", "black", "-.", "D"),
        ("AVL", "aleatoria", "AVL - Aleatória", "silver", "-", "v"),
    ]

    for est, ordem, rotulo, cor, estilo_linha, marcador in series:
        sub = [d for d in dados if d["estrutura"] == est and d["ordem"] == ordem]
        sub.sort(key=lambda x: int(x["n"]))
        xs = [int(d["n"]) for d in sub]
        ys = [float(d[coluna_media]) for d in sub]

        plt.plot(
            xs,
            ys,
            label=rotulo,
            color=cor,
            linestyle=estilo_linha,
            marker=marcador,
            linewidth=1.6,
            markersize=6,
        )

    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Número de chaves inseridas (n)", fontsize=10)
    plt.ylabel(ylabel, fontsize=10)
    plt.grid(True, which="major", linestyle="--", linewidth=0.5, color="lightgray")
    plt.legend(frameon=True, fontsize=8.5)
    plt.tight_layout()
    plt.savefig(arquivo_saida, dpi=300)
    plt.close()
    print(f"Gráfico salvo: {arquivo_saida}")


if __name__ == "__main__":
    dados = carregar_dados("resultados_experimento.csv")
    plotar_metrica(dados, "altura_media", "Altura final da árvore (arestas)", "grafico_altura.png")
    plotar_metrica(dados, "busca_media_ms", "Tempo para 10.000 buscas (ms)", "grafico_busca.png")