# 📚 Agente RAG para Documentos — Computação Clássica x Computação Quântica

📞 Meus Contatos: [www.inforpop.com](https://www.inforpop.com)
📱 WhatsApp: [55 21 99961-8643](https://wa.me/5521999618643)
✉️ Email: inforpop@hotmail.com
🔗 LinkedIn: [Pedro Paulo Ribeiro](https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/) (https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/)

![Qualidade · Agilidade · Simplicidade — Diploma de Ciência de Dados](static/img/banner.png)

Projeto prático: um **agente de IA RAG (Retrieval-Augmented Generation)** em Python que lê seus documentos
(PDF, DOCX, TXT, MD), recupera os trechos mais relevantes e responde citando as fontes.
O dashboard em **Flask** tem duas abas que comparam a recuperação **clássica** e a **quântica**.

## 🧠 Como funciona

| Etapa | 🖥️ Computação Clássica | ⚛️ Computação Quântica (simulada) |
|---|---|---|
| Ingestão | PDF (pypdf), DOCX (python-docx), TXT, MD | igual |
| Chunking | ~110 palavras com sobreposição de frases | igual |
| Representação | Vetor TF-IDF (unigramas + bigramas) | TF-IDF → SVD → **codificação por amplitude** em 4 qubits (16 amplitudes) |
| Similaridade | **Cosseno** | **Swap Test**: P(0) = ½ + ½·\|⟨q\|ψ⟩\|², estimado com 2048 shots |
| Seleção | top-k por ordenação | **Algoritmo de Grover**: oráculo marca os top-k, difusor amplifica (~π/4·√(N/k) iterações) |
| Geração | Claude (se houver `ANTHROPIC_API_KEY`) ou extrativo local | igual |

A parte quântica é simulada em *statevector* com NumPy — roda no Heroku sem hardware quântico.
Os circuitos (amplitude encoding, Swap Test com porta Fredkin e Grover) podem ser levados para Qiskit / IBM Quantum.

## 📁 Estrutura

```
agente-rag-documentos/
├── app.py                  # Flask: rotas e API
├── rag/
│   ├── __init__.py         # AgenteRAG (base de documentos e reindexação)
│   ├── documentos.py       # leitura de PDF/DOCX/TXT/MD e chunking
│   ├── classico.py         # TF-IDF + cosseno
│   ├── quantico.py         # amplitude encoding + Swap Test + Grover
│   └── gerador.py          # resposta via Claude ou extrativa local
├── templates/index.html    # dashboard com as duas abas
├── static/                 # CSS, JS (Chart.js) e banner
├── documentos_exemplo/     # documentos carregados ao iniciar
├── requirements.txt
├── Procfile
└── .python-version
```

## ▶️ Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                      # http://localhost:5000
```

Opcional — respostas escritas por LLM:

```bash
export ANTHROPIC_API_KEY="sua-chave"        # Windows: set ANTHROPIC_API_KEY=sua-chave
export ANTHROPIC_MODEL="claude-haiku-5-5"   # opcional
```

## ☁️ Implantação no Heroku

```bash
heroku login
git init && git add . && git commit -m "Agente RAG para Documentos"
heroku create agente-rag-documentos-inforpop
heroku config:set ANTHROPIC_API_KEY="sua-chave"   # opcional
git push heroku main          # ou: git push heroku master
heroku open
heroku logs --tail            # acompanhar os logs
```

O `Procfile` usa **1 worker com 4 threads**, para que todos os acessos vejam a mesma base de documentos em memória.
Observação: o sistema de arquivos do Heroku é efêmero — documentos enviados somem quando o dyno reinicia;
os exemplos em `documentos_exemplo/` são recarregados sempre.

## 🔌 API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/documentos` | lista documentos indexados |
| POST | `/api/upload` | envia arquivos (campo `arquivos`, multipart) |
| DELETE | `/api/documentos/<nome>` | remove um documento |
| POST | `/api/reiniciar` | volta aos documentos de exemplo |
| POST | `/api/perguntar/classico` | `{"pergunta": "...", "k": 4}` |
| POST | `/api/perguntar/quantico` | `{"pergunta": "...", "k": 4}` |
| GET | `/health` | status |

---
Pedro Paulo Ribeiro · [www.inforpop.com](https://www.inforpop.com) · **Qualidade · Agilidade · Simplicidade**
