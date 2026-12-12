"""Leitura de documentos e divisão em trechos (chunks) para o Agente RAG."""
import io
import re
from dataclasses import dataclass, field

from pypdf import PdfReader
from docx import Document

EXTENSOES_PERMITIDAS = {".txt", ".md", ".pdf", ".docx"}


@dataclass
class Trecho:
    id: int
    documento: str
    texto: str
    posicao: int


@dataclass
class Documento:
    nome: str
    texto: str
    trechos: list = field(default_factory=list)


def extrair_texto(nome_arquivo: str, conteudo: bytes) -> str:
    """Extrai texto puro de TXT, MD, PDF ou DOCX."""
    nome = nome_arquivo.lower()
    if nome.endswith(".pdf"):
        leitor = PdfReader(io.BytesIO(conteudo))
        return "\n".join((p.extract_text() or "") for p in leitor.pages)
    if nome.endswith(".docx"):
        doc = Document(io.BytesIO(conteudo))
        return "\n".join(p.text for p in doc.paragraphs)
    for codificacao in ("utf-8", "latin-1"):
        try:
            return conteudo.decode(codificacao)
        except UnicodeDecodeError:
            continue
    return conteudo.decode("utf-8", errors="ignore")


def limpar(texto: str) -> str:
    texto = texto.replace("\r", "\n")
    texto = re.sub(r"^\s*#+\s*", "", texto, flags=re.M)  # títulos Markdown
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def dividir_em_trechos(texto: str, palavras_por_trecho: int = 110, sobreposicao: int = 25):
    """Janela deslizante de palavras com sobreposição, respeitando frases."""
    frases = re.split(r"(?<=[.!?])\s+|\n+", limpar(texto))
    frases = [f.strip() for f in frases if f.strip()]
    trechos, atual, contagem = [], [], 0
    for frase in frases:
        n = len(frase.split())
        if contagem + n > palavras_por_trecho and atual:
            trechos.append(" ".join(atual))
            # sobreposição: repete as últimas frases inteiras (até `sobreposicao` palavras)
            manter, total = [], 0
            for f in reversed(atual):
                if total + len(f.split()) > sobreposicao:
                    break
                manter.insert(0, f)
                total += len(f.split())
            atual, contagem = manter, total
        atual.append(frase)
        contagem += n
    if atual:
        trechos.append(" ".join(atual))
    return trechos
