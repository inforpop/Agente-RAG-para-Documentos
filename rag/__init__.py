"""Agente RAG para documentos — recuperação clássica e quântica."""
from pathlib import Path

from .classico import RecuperadorClassico
from .documentos import Documento, Trecho, dividir_em_trechos, extrair_texto
from .quantico import RecuperadorQuantico


class AgenteRAG:
    def __init__(self):
        self.documentos = {}
        self.classico = RecuperadorClassico()
        self.quantico = RecuperadorQuantico()

    def adicionar(self, nome, conteudo: bytes):
        texto = extrair_texto(nome, conteudo)
        if not texto.strip():
            raise ValueError("Não foi possível extrair texto do arquivo (PDF escaneado?).")
        self.documentos[nome] = Documento(nome=nome, texto=texto)
        self._reindexar()
        return self.documentos[nome]

    def remover(self, nome):
        self.documentos.pop(nome, None)
        self._reindexar()

    def carregar_pasta(self, pasta):
        self.documentos.clear()
        for arq in sorted(Path(pasta).glob("*")):
            if arq.suffix.lower() in {".txt", ".md", ".pdf", ".docx"}:
                texto = extrair_texto(arq.name, arq.read_bytes())
                self.documentos[arq.name] = Documento(nome=arq.name, texto=texto)
        self._reindexar()

    def _reindexar(self):
        trechos, i = [], 0
        for doc in self.documentos.values():
            doc.trechos = []
            for pos, t in enumerate(dividir_em_trechos(doc.texto)):
                tr = Trecho(id=i, documento=doc.nome, texto=t, posicao=pos)
                doc.trechos.append(tr)
                trechos.append(tr)
                i += 1
        self.classico.indexar(trechos)
        self.quantico.indexar(trechos)

    def resumo(self):
        return [{"nome": d.nome, "trechos": len(d.trechos), "palavras": len(d.texto.split())}
                for d in self.documentos.values()]
