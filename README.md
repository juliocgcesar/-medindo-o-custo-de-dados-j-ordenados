# Medindo o custo de dados já ordenados: BST comum vs. árvore AVL

Código-fonte, resultados e gráficos do artigo **"Por que a Árvore Binária de Busca Fica Lenta: Medindo o Custo de Dados Já Ordenados"**, do curso de Ciência da Computação da Universidade Tiradentes (UNIT), Aracaju – SE.

Autor: Júlio César Conceição Gonzaga

Orientador: Prof. Sérgio Roberto Santos Santana

## Sobre o projeto

Muitos sistemas guardam registros com chaves que só aumentam, como códigos automáticos (1, 2, 3...) ou data e hora. Quando essas chaves entram em uma Árvore Binária de Busca (BST) comum, a árvore cresce só para um lado e vira uma lista encadeada. A busca, que deveria ser O(log n), passa a ser O(n).

Este projeto mede isso na prática. Ele compara uma **BST comum** com uma **árvore AVL** (que se equilibra sozinha), inserindo 1.000, 100.000 e 1.000.000 de chaves em três ordens:

| Ordem (valor no CSV) | Como a lista é criada |
|---|---|
| Aleatória (`aleatoria`) | Números de 1 até n embaralhados |
| Quase ordenada (`quase_ordenada`) | Lista crescente em que cada posição tem 5% de chance de trocar de lugar com um vizinho a até 10 posições de distância |
| Crescente (`crescente`) | Números de 1 até n, em ordem |

As duas árvores foram escritas do zero em Python, sem bibliotecas prontas de árvores.

## Estrutura do repositório

| Arquivo | Descrição |
|---|---|
| `experimento_arvores.py` | Implementa a BST e a AVL, gera as cargas de dados, roda o benchmark e grava o CSV |
| `gerar_graficos_sbc.py` | Lê o CSV e gera os dois gráficos em escala logarítmica, em preto e branco/tons de cinza |
| `resultados_experimento.csv` | Resultados do experimento (médias e desvios padrão) |
| `grafico_altura.png` | Altura final da árvore em função de n |
| `grafico_busca.png` | Tempo de 10.000 buscas em função de n |

## Como funciona o experimento

Em `experimento_arvores.py`:

- **`BST`**: inserção, busca e altura feitas com laços (sem recursão). Com 1.000.000 de chaves crescentes a árvore chega a 999.999 níveis, o que estouraria o limite de recursão do Python. A altura é calculada com uma busca em largura (`deque`).
- **`AVL`**: inserção recursiva, com atualização da altura e rotações simples e duplas na volta das chamadas. A busca usa laço, igual à da BST.
- **Nós**: `NoBST` e `NoAVL` usam `__slots__` para economizar memória.
- **Cargas**: `gerar_chaves(n, ordem, seed)` cria a lista de chaves, e `gerar_consultas(n)` cria as 10.000 buscas (metade por chaves que existem, metade por chaves entre n+1 e 2n, que não existem).
- **Métricas**: altura final, tempo total de inserção e tempo das 10.000 buscas, medidos com `time.perf_counter()`. O `gc.collect()` é chamado antes de cada medição.
- **Repetições**: 10 por cenário. Nos casos ruins da BST (crescente e quase ordenada) com n ≥ 100.000, são só 3, porque cada rodada leva muito tempo.
- **Caso especial (n = 1.000.000)**: nos dois casos ruins da BST, inserir normalmente levaria mais de 3 horas por rodada. Por isso o código monta a árvore diretamente com `construir_rapido_quase_ordenada`, que mantém a "espinha" direita da árvore. Nesses casos o tempo de inserção **não é medido** e fica vazio no CSV (o terminal mostra `N/A (>3h, O(n²))`). A altura e o tempo das buscas são medidos normalmente.
- **Reprodutibilidade**: as chaves de cada repetição usam a semente `42 + r` (r é o número da repetição), e as consultas usam a semente `99`.

## Como executar

Requisitos:

- Python 3 (o artigo relata testes em Python 3.15). O experimento usa só a biblioteca padrão.
- [`matplotlib`](https://matplotlib.org/), apenas para gerar os gráficos.

```bash
# 1. Rodar o experimento (grava resultados_experimento.csv na pasta atual)
python experimento_arvores.py

# 2. Gerar os gráficos (lê o CSV e grava grafico_altura.png e grafico_busca.png)
pip install matplotlib
python gerar_graficos_sbc.py
```

> **Atenção:** o experimento completo demora bastante, principalmente nos cenários em que a BST degenera (n = 100.000 e n = 1.000.000). Se você só quer ver os gráficos, pode pular o passo 1, porque o `resultados_experimento.csv` já está no repositório.

### Formato do CSV

O arquivo `resultados_experimento.csv` tem uma linha por combinação de estrutura, ordem e tamanho, com as colunas:

`estrutura`, `ordem`, `n`, `repeticoes`, `altura_media`, `altura_dp`, `insercao_media_ms`, `insercao_dp_ms`, `busca_media_ms`, `busca_dp_ms`

## Principais resultados

Médias dos testes com **n = 1.000.000** chaves (a tabela completa está no CSV e no artigo):

| Árvore | Ordem | Altura (arestas) | Inserção (ms) | 10.000 buscas (ms) |
|---|---|---:|---:|---:|
| BST | Aleatória | 48,10 | 3.079,26 | 17,69 |
| AVL | Aleatória | 23,00 | 9.253,34 | 16,26 |
| BST | Quase ordenada | 775.775,33 | — | 145.710,01 |
| AVL | Quase ordenada | 20,00 | 6.290,18 | 14,87 |
| BST | Crescente | 999.999,00 | — | 181.722,17 |
| AVL | Crescente | 19,00 | 6.100,77 | 15,02 |

O que isso mostra:

- Com dados **aleatórios**, a BST comum se sai bem: a busca é quase igual à da AVL e a inserção é cerca de 3 vezes mais rápida, porque não calcula alturas nem faz rotações.
- Com dados **crescentes**, a BST vira uma lista (altura 999.999) e leva mais de 3 minutos para 10.000 buscas. A AVL faz as mesmas buscas em 15,02 ms.
- Com dados **quase ordenados** (5% de trocas), a BST continua degenerando: a altura chega a cerca de 77,6% do número de elementos.
- Com dados ordenados, a AVL compensa já na inserção. Com 100.000 chaves crescentes, só inserir na AVL (492,42 ms) é cerca de 293 vezes mais rápido do que na BST (144.679,67 ms).

### Gráficos

![Altura final da árvore em função de n](grafico_altura.png)

![Tempo de 10.000 buscas em função de n](grafico_busca.png)

