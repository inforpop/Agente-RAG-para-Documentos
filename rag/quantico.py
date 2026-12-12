"""Recuperação QUÂNTICA (simulada em statevector com NumPy).

Pipeline:
 1. Codificação por amplitude: cada trecho vira um estado quântico |ψ⟩ de n qubits
    (TF-IDF -> SVD com 2^n componentes -> normalização ‖ψ‖ = 1).
 2. Swap Test: estima a fidelidade F = |⟨q|ψ⟩|² entre a pergunta e cada trecho.
    O qubit ancilla é medido em |0⟩ com P(0) = 1/2 + F/2; amostramos `shots`
    medições (ruído de amostragem real), então F ≈ 2·P(0) − 1.
 3. Algoritmo de Grover: o oráculo marca os k trechos mais fiéis; a difusão
    amplifica suas amplitudes em ~π/4·√(N/k) iterações (ganho quadrático).
 4. Medição final: os estados mais observados formam o contexto do agente.

Roda em qualquer servidor (Heroku incluso) sem hardware quântico. Os mesmos
circuitos podem ser levados para Qiskit / IBM Quantum (veja o README).
"""
import math
import time

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

from .gerador import gerar_resposta, stopwords_sem_acento

RNG = np.random.default_rng(42)


class RecuperadorQuantico:
    def __init__(self, n_qubits=4, shots=2048):
        self.n_qubits = n_qubits
        self.dim = 2 ** n_qubits
        self.shots = shots
        self.trechos = []
        self.estados = None

    # ---------- 1. Codificação por amplitude ----------
    def _normalizar(self, m):
        normas = np.linalg.norm(m, axis=1, keepdims=True)
        normas[normas == 0] = 1.0
        return m / normas

    def _codificar(self, matriz_tfidf):
        x = matriz_tfidf.toarray() if hasattr(matriz_tfidf, "toarray") else matriz_tfidf
        if self.svd is not None:
            x = self.svd.transform(matriz_tfidf)
        if x.shape[1] < self.dim:  # completa com zeros até 2^n amplitudes
            x = np.hstack([x, np.zeros((x.shape[0], self.dim - x.shape[1]))])
        return self._normalizar(x[:, : self.dim])

    def indexar(self, trechos):
        self.trechos = trechos
        self.svd = None
        if not trechos:
            self.estados = None
            return
        self.vetorizador = TfidfVectorizer(
            stop_words=stopwords_sem_acento(), ngram_range=(1, 2), sublinear_tf=True, strip_accents="unicode"
        )
        tfidf = self.vetorizador.fit_transform([t.texto for t in trechos])
        componentes = min(self.dim, tfidf.shape[1] - 1, max(len(trechos) - 1, 1))
        if componentes >= 2:
            self.svd = TruncatedSVD(n_components=componentes, random_state=42).fit(tfidf)
        self.estados = self._codificar(tfidf)

    # ---------- 2. Swap Test ----------
    def swap_test(self, q, estados):
        fidelidade_exata = np.clip((estados @ q) ** 2, 0, 1)
        p0 = 0.5 + 0.5 * fidelidade_exata
        contagens_0 = RNG.binomial(self.shots, p0)
        fidelidade_estimada = np.clip(2 * contagens_0 / self.shots - 1, 0, 1)
        return fidelidade_estimada, fidelidade_exata

    # ---------- 3. Grover ----------
    def grover(self, n_itens, marcados):
        m = max(1, math.ceil(math.log2(max(n_itens, 2))))
        n = 2 ** m
        psi = np.full(n, 1 / math.sqrt(n))  # H^{⊗m}|0⟩: superposição uniforme
        k = max(len(marcados), 1)
        iteracoes = max(1, int(math.floor(math.pi / 4 * math.sqrt(n / k))))
        prob_inicial = k / n
        for _ in range(iteracoes):
            psi[marcados] *= -1                 # oráculo: inverte a fase dos marcados
            psi = 2 * psi.mean() - psi          # difusor: inversão em torno da média
        probs = psi ** 2
        medidas = RNG.multinomial(self.shots, probs / probs.sum())
        return {
            "qubits_indice": m,
            "espaco_busca": n,
            "iteracoes": iteracoes,
            "prob_sucesso_inicial": round(prob_inicial, 4),
            "prob_sucesso_final": round(float(probs[marcados].sum()), 4),
            "medidas": medidas,
            "chamadas_classicas_esperadas": round(n / (2 * k), 1),
        }

    def responder(self, pergunta, k=4):
        inicio = time.perf_counter()
        if self.estados is None:
            resposta, gerador = gerar_resposta(pergunta, [], "quântica")
            return {"modo": "quantico", "resposta": resposta, "gerador": gerador, "fontes": [],
                    "metricas": {}, "grafico": {"rotulos": [], "valores": []}}

        q = self._codificar(self.vetorizador.transform([pergunta]))[0]
        f_est, f_exata = self.swap_test(q, self.estados)
        k = min(k, len(self.trechos))
        marcados = list(np.argsort(f_est)[::-1][:k])
        g = self.grover(len(self.trechos), marcados)

        # Grover entrega os marcados com alta probabilidade; ficam só os que foram
        # efetivamente medidos, ordenados pela fidelidade estimada no Swap Test
        ordem = sorted([i for i in marcados if g["medidas"][i] > 0], key=lambda i: f_est[i], reverse=True)
        recuperados = [
            {"id": self.trechos[i].id, "documento": self.trechos[i].documento, "texto": self.trechos[i].texto,
             "score": float(f_est[i]), "fidelidade_exata": float(f_exata[i]),
             "medicoes": int(g["medidas"][i])}
            for i in ordem if f_est[i] > 0.05  # limiar mínimo de fidelidade
        ]
        t_busca = (time.perf_counter() - inicio) * 1000
        resposta, gerador = gerar_resposta(pergunta, recuperados, "quântica (amplitude + Swap Test + Grover)")

        top_estados = np.argsort(g["medidas"])[::-1][:8]
        return {
            "modo": "quantico",
            "resposta": resposta,
            "gerador": gerador,
            "fontes": recuperados,
            "metricas": {
                "qubits_embedding": self.n_qubits,
                "qubits_indice": g["qubits_indice"],
                "qubits_total_swap_test": 2 * self.n_qubits + 1,
                "shots": self.shots,
                "espaco_busca": g["espaco_busca"],
                "iteracoes_grover": g["iteracoes"],
                "prob_sucesso_inicial": g["prob_sucesso_inicial"],
                "prob_sucesso_final": g["prob_sucesso_final"],
                "consultas_classicas_esperadas": g["chamadas_classicas_esperadas"],
                "tempo_busca_ms": round(t_busca, 2),
                "tempo_total_ms": round((time.perf_counter() - inicio) * 1000, 2),
            },
            "grafico": {
                "rotulos": [f"|{format(int(i), '0' + str(g['qubits_indice']) + 'b')}⟩" for i in top_estados],
                "valores": [int(g["medidas"][i]) for i in top_estados],
            },
            "amplitudes_pergunta": [round(float(a), 4) for a in q],
        }
