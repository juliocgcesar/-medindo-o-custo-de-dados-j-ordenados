import csv
import gc
import random
import statistics
import time
from collections import deque
from typing import List, Optional


# ==============================================================================
# 1. ÁRVORE BINÁRIA DE BUSCA (BST) - IMPLEMENTAÇÃO ITERATIVA
# ==============================================================================
class NoBST:
    __slots__ = ("chave", "esquerda", "direita")

    def __init__(self, chave: int):
        self.chave: int = chave
        self.esquerda: Optional["NoBST"] = None
        self.direita: Optional["NoBST"] = None


class BST:
    def __init__(self):
        self.raiz: Optional[NoBST] = None

    def inserir(self, chave: int) -> None:
        novo = NoBST(chave)
        if self.raiz is None:
            self.raiz = novo
            return

        atual = self.raiz
        while True:
            if chave < atual.chave:
                if atual.esquerda is None:
                    atual.esquerda = novo
                    return
                atual = atual.esquerda
            elif chave > atual.chave:
                if atual.direita is None:
                    atual.direita = novo
                    return
                atual = atual.direita
            else:
                return

    def construir_rapido_quase_ordenada(self, chaves: List[int]) -> None:
        """
        Constrói exatamente a mesma topologia da inserção padrão em O(n) amortizado
        para cargas crescentes/quase ordenadas, mantendo a espinha direita.
        """
        espinha: List[NoBST] = []
        for chave in chaves:
            novo = NoBST(chave)
            if self.raiz is None:
                self.raiz = novo
                espinha.append(novo)
                continue

            if chave > espinha[-1].chave:
                espinha[-1].direita = novo
                espinha.append(novo)
                continue

            # Localiza na espinha direita o nó onde a inserção desvia para a esquerda
            idx = len(espinha) - 1
            while idx > 0 and espinha[idx - 1].chave >= chave:
                idx -= 1

            atual = espinha[idx]
            while True:
                if chave < atual.chave:
                    if atual.esquerda is None:
                        atual.esquerda = novo
                        break
                    atual = atual.esquerda
                elif chave > atual.chave:
                    if atual.direita is None:
                        atual.direita = novo
                        break
                    atual = atual.direita
                else:
                    break

    def buscar(self, chave: int) -> bool:
        atual = self.raiz
        while atual is not None:
            if chave == atual.chave:
                return True
            elif chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita
        return False

    def altura(self) -> int:
        if self.raiz is None:
            return -1
        fila = deque([(self.raiz, 0)])
        altura_max = 0
        while fila:
            no, prof = fila.popleft()
            if prof > altura_max:
                altura_max = prof
            if no.esquerda is not None:
                fila.append((no.esquerda, prof + 1))
            if no.direita is not None:
                fila.append((no.direita, prof + 1))
        return altura_max


# ==============================================================================
# 2. ÁRVORE AVL - AUTOBALANCEADA
# ==============================================================================
class NoAVL:
    __slots__ = ("chave", "esquerda", "direita", "altura")

    def __init__(self, chave: int):
        self.chave: int = chave
        self.esquerda: Optional["NoAVL"] = None
        self.direita: Optional["NoAVL"] = None
        self.altura: int = 0


class AVL:
    def __init__(self):
        self.raiz: Optional[NoAVL] = None

    @staticmethod
    def _altura_no(no: Optional[NoAVL]) -> int:
        return no.altura if no is not None else -1

    def _fator_balanceamento(self, no: NoAVL) -> int:
        return self._altura_no(no.esquerda) - self._altura_no(no.direita)

    def _rotacionar_direita(self, y: NoAVL) -> NoAVL:
        x = y.esquerda
        t2 = x.direita
        x.direita = y
        y.esquerda = t2
        y.altura = 1 + max(self._altura_no(y.esquerda), self._altura_no(y.direita))
        x.altura = 1 + max(self._altura_no(x.esquerda), self._altura_no(x.direita))
        return x

    def _rotacionar_esquerda(self, x: NoAVL) -> NoAVL:
        y = x.direita
        t2 = y.esquerda
        y.esquerda = x
        x.direita = t2
        x.altura = 1 + max(self._altura_no(x.esquerda), self._altura_no(x.direita))
        y.altura = 1 + max(self._altura_no(y.esquerda), self._altura_no(y.direita))
        return y

    def inserir(self, chave: int) -> None:
        self.raiz = self._inserir_rec(self.raiz, chave)

    def _inserir_rec(self, no: Optional[NoAVL], chave: int) -> NoAVL:
        if no is None:
            return NoAVL(chave)

        if chave < no.chave:
            no.esquerda = self._inserir_rec(no.esquerda, chave)
        elif chave > no.chave:
            no.direita = self._inserir_rec(no.direita, chave)
        else:
            return no

        no.altura = 1 + max(self._altura_no(no.esquerda), self._altura_no(no.direita))
        fb = self._fator_balanceamento(no)

        if fb > 1 and chave < no.esquerda.chave:
            return self._rotacionar_direita(no)
        if fb < -1 and chave > no.direita.chave:
            return self._rotacionar_esquerda(no)
        if fb > 1 and chave > no.esquerda.chave:
            no.esquerda = self._rotacionar_esquerda(no.esquerda)
            return self._rotacionar_direita(no)
        if fb < -1 and chave < no.direita.chave:
            no.direita = self._rotacionar_direita(no.direita)
            return self._rotacionar_esquerda(no)

        return no

    def buscar(self, chave: int) -> bool:
        atual = self.raiz
        while atual is not None:
            if chave == atual.chave:
                return True
            elif chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita
        return False

    def altura(self) -> int:
        return self._altura_no(self.raiz)


# ==============================================================================
# 3. GERADOR DE CARGAS DE DADOS SINTÉTICAS
# ==============================================================================
def gerar_chaves(n: int, ordem: str, seed: int = 42) -> List[int]:
    rng = random.Random(seed)
    chaves = list(range(1, n + 1))

    if ordem == "crescente":
        return chaves

    if ordem == "aleatoria":
        rng.shuffle(chaves)
        return chaves

    if ordem == "quase_ordenada":
        janela = 10
        for i in range(n):
            if rng.random() < 0.05:
                j = min(n - 1, max(0, i + rng.randint(-janela, janela)))
                chaves[i], chaves[j] = chaves[j], chaves[i]
        return chaves

    raise ValueError(f"Ordem desconhecida: {ordem}")


def gerar_consultas(n: int, qtd_buscas: int = 10_000, seed: int = 99) -> List[int]:
    rng = random.Random(seed)
    existentes = [rng.randint(1, n) for _ in range(qtd_buscas // 2)]
    inexistentes = [rng.randint(n + 1, n * 2) for _ in range(qtd_buscas // 2)]
    consultas = existentes + inexistentes
    rng.shuffle(consultas)
    return consultas


# ==============================================================================
# 4. EXECUÇÃO DO BENCHMARK
# ==============================================================================
def executar_experimentos():
    tamanhos = [1_000, 100_000, 1_000_000]
    ordens = ["aleatoria", "quase_ordenada", "crescente"]
    estruturas = [("BST", BST), ("AVL", AVL)]
    qtd_buscas = 10_000

    resultados = []

    print(
        f"{'Estrutura':<9} | {'Ordem':<14} | {'n':>9} | {'Altura':>10} | "
        f"{'Inserção (ms)':>22} | {'Busca 10k (ms)':>22}",
        flush=True,
    )
    print("-" * 100, flush=True)

    for n in tamanhos:
        consultas = gerar_consultas(n, qtd_buscas=qtd_buscas)

        for ordem in ordens:
            for nome_est, classe_arvore in estruturas:
                degenerado_bst = nome_est == "BST" and ordem in ("quase_ordenada", "crescente")

                if degenerado_bst and n >= 100_000:
                    reps = 3
                else:
                    reps = 10

                pular_insercao_quadratica = degenerado_bst and n == 1_000_000

                alturas = []
                tempos_insercao_ms = []
                tempos_busca_ms = []

                for r in range(reps):
                    print(
                        f"  [Executando {nome_est} | {ordem} | n={n} | rep {r + 1}/{reps}...]",
                        end="\r",
                        flush=True,
                    )
                    chaves = gerar_chaves(n, ordem, seed=42 + r)
                    arvore = classe_arvore()

                    gc.collect()
                    if pular_insercao_quadratica:
                        arvore.construir_rapido_quase_ordenada(chaves)
                    else:
                        t0 = time.perf_counter()
                        for c in chaves:
                            arvore.inserir(c)
                        t1 = time.perf_counter()
                        tempos_insercao_ms.append((t1 - t0) * 1000.0)

                    alt = arvore.altura()

                    gc.collect()
                    t2 = time.perf_counter()
                    for q in consultas:
                        arvore.buscar(q)
                    t3 = time.perf_counter()

                    alturas.append(alt)
                    tempos_busca_ms.append((t3 - t2) * 1000.0)

                    del arvore

                media_alt = statistics.mean(alturas)
                dp_alt = statistics.stdev(alturas) if reps > 1 else 0.0

                if pular_insercao_quadratica:
                    str_ins = "N/A (>3h, O(n²))"
                    ins_media_val = ""
                    ins_dp_val = ""
                else:
                    media_ins = statistics.mean(tempos_insercao_ms)
                    dp_ins = statistics.stdev(tempos_insercao_ms) if reps > 1 else 0.0
                    str_ins = f"{media_ins:>10.2f} ± {dp_ins:<8.2f}"
                    ins_media_val = round(media_ins, 4)
                    ins_dp_val = round(dp_ins, 4)

                media_bus = statistics.mean(tempos_busca_ms)
                dp_bus = statistics.stdev(tempos_busca_ms) if reps > 1 else 0.0

                print(" " * 75, end="\r")
                print(
                    f"{nome_est:<9} | {ordem:<14} | {n:>9} | "
                    f"{media_alt:>10.1f} | "
                    f"{str_ins:>22} | "
                    f"{media_bus:>10.2f} ± {dp_bus:<8.2f}",
                    flush=True,
                )

                resultados.append({
                    "estrutura": nome_est,
                    "ordem": ordem,
                    "n": n,
                    "repeticoes": reps,
                    "altura_media": round(media_alt, 2),
                    "altura_dp": round(dp_alt, 2),
                    "insercao_media_ms": ins_media_val,
                    "insercao_dp_ms": ins_dp_val,
                    "busca_media_ms": round(media_bus, 4),
                    "busca_dp_ms": round(dp_bus, 4),
                })

    with open("resultados_experimento.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=resultados[0].keys())
        writer.writeheader()
        writer.writerows(resultados)

    print("\nArquivo 'resultados_experimento.csv' salvo com sucesso.", flush=True)


if __name__ == "__main__":
    executar_experimentos()