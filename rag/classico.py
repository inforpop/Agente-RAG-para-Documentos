"""Recuperação CLÁSSICA: TF-IDF + similaridade do cosseno."""
import time

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .gerador import gerar_resposta, stopwords_sem_acento


class RecuperadorClassico:
    def __init__(self):
        self.vetorizador = None
        self.matriz = None
        self.trechos = []

    def indexar(self, trechos):
        self.trechos = trechos
        if not trechos:
            self.vetorizador, self.matriz = None, None
            return
        self.vetorizador = TfidfVectorizer(
            stop_words=stopwords_sem_acento(), ngram_range=(1, 2), sublinear_tf=True, strip_accents="unicode"
        )
        self.matriz = self.vetorizador.fit_transform([t.texto for t in trechos])

    def buscar(self, pergunta, k=4):
        if self.matriz is None:
            return [], np.array([])
        q = self.vetorizador.transform([pergunta])
        scores = cosine_similarity(q, self.matriz).ravel()
        ordem = np.argsort(scores)[::-1][:k]
        resultado = [
            {"id": self.trechos[i].id, "documento": self.trechos[i].documento,
             "texto": self.trechos[i].texto, "score": float(scores[i])}
            for i in ordem if scores[i] > 0
        ]
        return resultado, scores

    def responder(self, pergunta, k=4):
        inicio = time.perf_counter()
        recuperados, scores = self.buscar(pergunta, k)
        t_busca = (time.perf_counter() - inicio) * 1000
        resposta, gerador = gerar_resposta(pergunta, recuperados, "clássica (TF-IDF + cosseno)")
        return {
            "modo": "classico",
            "resposta": resposta,
            "gerador": gerador,
            "fontes": recuperados,
            "metricas": {
                "trechos_indexados": len(self.trechos),
                "vocabulario": len(self.vetorizador.vocabulary_) if self.vetorizador else 0,
                "tempo_busca_ms": round(t_busca, 2),
                "tempo_total_ms": round((time.perf_counter() - inicio) * 1000, 2),
                "score_maximo": round(float(scores.max()), 4) if len(scores) else 0,
            },
            "grafico": {
                "rotulos": [f"#{t['id']} {t['documento'][:18]}" for t in recuperados],
                "valores": [round(t["score"], 4) for t in recuperados],
            },
        }
