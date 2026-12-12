const graficos = {};
const cores = { classico: "#1565c0", quantico: "#6a1b9a" };
const nomesKpi = {
  trechos_indexados: "Trechos indexados", vocabulario: "Vocabulário TF-IDF", score_maximo: "Cosseno máximo",
  tempo_busca_ms: "Busca (ms)", tempo_total_ms: "Total (ms)", qubits_embedding: "Qubits do embedding",
  qubits_indice: "Qubits do índice", qubits_total_swap_test: "Qubits no Swap Test", shots: "Shots",
  espaco_busca: "Espaço de busca (2^m)", iteracoes_grover: "Iterações de Grover",
  prob_sucesso_inicial: "P(sucesso) inicial", prob_sucesso_final: "P(sucesso) após Grover",
  consultas_classicas_esperadas: "Consultas clássicas esperadas",
};

function esc(s) { const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

// ---------- Abas ----------
document.querySelectorAll(".aba").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".aba").forEach(x => x.classList.toggle("ativa", x === b));
  document.querySelectorAll(".painel").forEach(p => p.classList.toggle("ativo", p.id === "painel-" + b.dataset.aba));
}));

// ---------- Documentos ----------
function mostrarDocs(lista) {
  const el = document.getElementById("lista-docs");
  el.innerHTML = lista.length ? "" : "<em>Nenhum documento. Envie arquivos para começar.</em>";
  lista.forEach(d => {
    const c = document.createElement("div");
    c.className = "doc";
    c.innerHTML = `📄 ${esc(d.nome)} · ${d.trechos} trechos · ${d.palavras} palavras <button title="Remover">✕</button>`;
    c.querySelector("button").onclick = async () => {
      const r = await fetch("/api/documentos/" + encodeURIComponent(d.nome), { method: "DELETE" });
      mostrarDocs(await r.json());
    };
    el.appendChild(c);
  });
}
fetch("/api/documentos").then(r => r.json()).then(mostrarDocs);

document.getElementById("arquivos").addEventListener("change", async e => {
  const fd = new FormData();
  [...e.target.files].forEach(f => fd.append("arquivos", f));
  const msg = document.getElementById("msg-upload");
  msg.textContent = "Enviando e indexando…";
  const r = await fetch("/api/upload", { method: "POST", body: fd });
  const j = await r.json();
  if (j.documentos) mostrarDocs(j.documentos);
  msg.textContent = (j.erros || []).join(" ") || (j.erro || "");
  e.target.value = "";
});
document.getElementById("reiniciar").onclick = async () =>
  mostrarDocs(await (await fetch("/api/reiniciar", { method: "POST" })).json());

// ---------- Perguntas ----------
document.querySelectorAll(".chip").forEach(c => c.addEventListener("click", () => {
  const form = c.closest(".cartao").querySelector("form");
  form.pergunta.value = c.textContent;
  form.requestSubmit();
}));

document.querySelectorAll("form.pergunta").forEach(form => form.addEventListener("submit", async e => {
  e.preventDefault();
  const modo = form.dataset.modo;
  const painel = document.getElementById("painel-" + modo);
  painel.classList.add("carregando");
  try {
    const r = await fetch("/api/perguntar/" + modo, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pergunta: form.pergunta.value, k: form.k.value }),
    });
    const j = await r.json();
    if (j.erro) throw new Error(j.erro);
    renderizar(modo, j);
  } catch (err) {
    document.getElementById("resposta-" + modo).textContent = "Erro: " + err.message;
  } finally { painel.classList.remove("carregando"); }
}));

function renderizar(modo, j) {
  document.getElementById("resposta-" + modo).textContent = j.resposta;
  document.getElementById("gerador-" + modo).textContent = j.gerador;
  document.getElementById("kpis-" + modo).innerHTML = Object.entries(j.metricas || {})
    .map(([k, v]) => `<div class="kpi"><b>${v}</b><span>${nomesKpi[k] || k}</span></div>`).join("");

  document.getElementById("fontes-" + modo).innerHTML = (j.fontes || []).map((f, i) => {
    const extra = modo === "quantico"
      ? `fidelidade estimada ${f.score.toFixed(4)} · exata ${f.fidelidade_exata.toFixed(4)} · ${f.medicoes} medições`
      : `cosseno ${f.score.toFixed(4)}`;
    return `<div class="fonte"><div class="meta">[${i + 1}] ${esc(f.documento)} · trecho #${f.id} · ${extra}</div>${esc(f.texto)}</div>`;
  }).join("") || "<em>Nenhum trecho relevante encontrado.</em>";

  desenhar("grafico-" + modo, j.grafico.rotulos, j.grafico.valores, cores[modo],
           modo === "classico" ? "Cosseno" : "Contagens");
  if (modo === "quantico" && j.amplitudes_pergunta) {
    desenhar("amplitudes", j.amplitudes_pergunta.map((_, i) => "|" + i.toString(2).padStart(4, "0") + "⟩"),
             j.amplitudes_pergunta, "#ab47bc", "Amplitude");
  }
}

function desenhar(id, rotulos, valores, cor, rotulo) {
  if (typeof Chart === "undefined") return; // sem internet para o CDN: segue sem gráfico
  if (graficos[id]) graficos[id].destroy();
  graficos[id] = new Chart(document.getElementById(id), {
    type: "bar",
    data: { labels: rotulos, datasets: [{ label: rotulo, data: valores, backgroundColor: cor, borderRadius: 4 }] },
    options: { plugins: { legend: { display: false } }, scales: { x: { ticks: { font: { size: 10 } } } } },
  });
}
