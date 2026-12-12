"""Geração da resposta do agente a partir dos trechos recuperados.

Se a variável de ambiente ANTHROPIC_API_KEY estiver configurada, a resposta é
gerada por um LLM (Claude) usando somente o contexto recuperado.
Sem chave, o agente usa um gerador extrativo local (sem custo e sem internet).
"""
import os
import re

STOPWORDS_PT = set("""
a à ao aos as às até com como da das de dela dele do dos e é ela ele eles em entre era essa esse esta este eu foi
for há isso isto já lhe mais mas me mesmo meu minha muito na nas nem no nos nós o os ou para pela pelas pelo pelos
por qual quais quando que quem se sem ser seu sua são só também te tem têm um uma umas uns você vocês sobre qual
o que como onde porque pois foram ser está estão
""".split())


def stopwords_sem_acento():
    from sklearn.feature_extraction.text import strip_accents_unicode
    return sorted({strip_accents_unicode(w) for w in STOPWORDS_PT})


def filtrar_relevantes(trechos: list, proporcao: float = 0.3) -> list:
    """Mantém só os trechos com score >= 30% do melhor (evita contexto irrelevante)."""
    if not trechos:
        return trechos
    melhor = max(t["score"] for t in trechos)
    return [t for t in trechos if t["score"] >= melhor * proporcao]


def tokens(texto: str):
    return [t for t in re.findall(r"\w+", texto.lower()) if t not in STOPWORDS_PT and len(t) > 2]


def resposta_extrativa(pergunta: str, trechos: list, max_frases: int = 4) -> str:
    termos = set(tokens(pergunta))
    candidatas = []
    for ordem, t in enumerate(trechos):
        for frase in re.split(r"(?<=[.!?])\s+", t["texto"]):
            frase = frase.strip()
            if len(frase.split()) < 5:
                continue
            sobreposicao = len(termos & set(tokens(frase)))
            if sobreposicao == 0:
                continue
            # favorece frases dos trechos mais bem ranqueados
            candidatas.append((sobreposicao + t["score"] * 2 - ordem * 0.05, frase, t["documento"]))
    candidatas.sort(key=lambda c: c[0], reverse=True)
    escolhidas, vistas = [], set()
    for _, frase, doc in candidatas:
        if frase not in vistas:
            vistas.add(frase)
            escolhidas.append(f"{frase} [{doc}]")
        if len(escolhidas) >= max_frases:
            break
    if not escolhidas:
        return "Não encontrei nos documentos informação suficiente para responder a essa pergunta."
    return " ".join(escolhidas)


def resposta_llm(pergunta: str, trechos: list, modo: str) -> str:
    import anthropic

    contexto = "\n\n".join(f"[{i+1}] ({t['documento']}) {t['texto']}" for i, t in enumerate(trechos))
    cliente = anthropic.Anthropic()
    msg = cliente.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        max_tokens=700,
        system=(
            "Você é um agente RAG. Responda em português do Brasil usando SOMENTE o contexto fornecido. "
            "Cite as fontes no formato [n]. Se o contexto não tiver a resposta, diga isso claramente."
        ),
        messages=[{
            "role": "user",
            "content": f"Recuperação: {modo}\n\nContexto:\n{contexto}\n\nPergunta: {pergunta}",
        }],
    )
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")


def gerar_resposta(pergunta: str, trechos: list, modo: str):
    trechos = filtrar_relevantes(trechos)
    if os.getenv("ANTHROPIC_API_KEY") and trechos:
        try:
            return resposta_llm(pergunta, trechos, modo), "LLM (Claude via API Anthropic)"
        except Exception as erro:  # cai para o modo local se a API falhar
            return resposta_extrativa(pergunta, trechos) + f"\n\n(Aviso: LLM indisponível — {erro})", "Extrativo local"
    return resposta_extrativa(pergunta, trechos), "Extrativo local"
