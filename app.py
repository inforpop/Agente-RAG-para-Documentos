"""Agente RAG para Documentos — Dashboard Flask (Computação Clássica x Quântica).
Autor: Pedro Paulo Ribeiro — www.inforpop.com
"""
import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from rag import AgenteRAG
from rag.documentos import EXTENSOES_PERMITIDAS

BASE = Path(__file__).parent
app = Flask(__name__)
app.json.sort_keys = False  # mantém a ordem das métricas no dashboard
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB por envio

agente = AgenteRAG()
agente.carregar_pasta(BASE / "documentos_exemplo")


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return {"status": "ok", "documentos": len(agente.documentos)}


@app.get("/api/documentos")
def documentos():
    return jsonify(agente.resumo())


@app.post("/api/upload")
def upload():
    arquivos = request.files.getlist("arquivos")
    if not arquivos:
        return jsonify({"erro": "Nenhum arquivo enviado."}), 400
    erros = []
    for arq in arquivos:
        if Path(arq.filename).suffix.lower() not in EXTENSOES_PERMITIDAS:
            erros.append(f"{arq.filename}: formato não suportado (use PDF, DOCX, TXT ou MD).")
            continue
        try:
            agente.adicionar(Path(arq.filename).name, arq.read())
        except Exception as e:
            erros.append(f"{arq.filename}: {e}")
    return jsonify({"documentos": agente.resumo(), "erros": erros})


@app.delete("/api/documentos/<path:nome>")
def remover(nome):
    agente.remover(nome)
    return jsonify(agente.resumo())


@app.post("/api/reiniciar")
def reiniciar():
    agente.carregar_pasta(BASE / "documentos_exemplo")
    return jsonify(agente.resumo())


@app.post("/api/perguntar/<modo>")
def perguntar(modo):
    dados = request.get_json(silent=True) or {}
    pergunta = (dados.get("pergunta") or "").strip()
    k = int(dados.get("k", 4))
    if not pergunta:
        return jsonify({"erro": "Digite uma pergunta."}), 400
    if modo == "classico":
        return jsonify(agente.classico.responder(pergunta, k))
    if modo == "quantico":
        return jsonify(agente.quantico.responder(pergunta, k))
    return jsonify({"erro": "Modo inválido."}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
