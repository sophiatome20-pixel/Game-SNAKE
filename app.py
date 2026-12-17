import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# CONFIGURAÇÃO & ARMAZENAMENTO
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="wide",
)

DB_PATH = Path("historico_cobrinha.json")


def carregar_historico() -> pd.DataFrame:
    """Lê o armazenamento local e retorna um DataFrame do Pandas."""
    if not DB_PATH.exists():
        return pd.DataFrame(
            columns=["data", "pontuacao", "tamanho_cobra", "duracao_seg", "cor_final"]
        )
    try:
        dados = json.loads(DB_PATH.read_text(encoding="utf-8"))
        return pd.DataFrame(dados)
    except (json.JSONDecodeError, OSError):
        return pd.DataFrame(
            columns=["data", "pontuacao", "tamanho_cobra", "duracao_seg", "cor_final"]
        )


def salvar_partida(pontuacao: int, tamanho: int, duracao_seg: int, cor: str) -> None:
    """Persiste uma nova partida no arquivo JSON (Armazenamento)."""
    df = carregar_historico()
    nova_linha = {
        "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "pontuacao": int(pontuacao),
        "tamanho_cobra": int(tamanho),
        "duracao_seg": int(duracao_seg),
        "cor_final": cor,
    }
    df = pd.concat([df, pd.DataFrame([nova_linha])], ignore_index=True)
    DB_PATH.write_text(
        df.to_json(orient="records", force_ascii=False, indent=2),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# MEMÓRIA (Session State)
# ---------------------------------------------------------------------------
if "ultimo_registro" not in st.session_state:
    st.session_state.ultimo_registro = None

# ---------------------------------------------------------------------------
# INTERFACE STREAMLIT (Entradas / Processo / Saída)
# ---------------------------------------------------------------------------
st.title("🐍 Labirinto das Cobrinhas")
st.caption(
    "Fluxo: **Entradas** (Setas, A, B) → **Processo** (Motor do Labirinto) → "
    "**Memória** (Estado em tempo real) → **Armazenamento** (JSON/Pandas) → **Saída** (Placar & Análise 3D)"
)

with st.expander("🎮 Controles e Regras", expanded=False):
    st.markdown(
        """
        - **Setas Direcionais (`↑`, `↓`, `←`, `→`)**: Movem a cobrinha pelo labirinto.
        - **Tecla `A`**: Troca a cor da cobrinha instantaneamente.
        - **Tecla `B`**: Reinicia o jogo a qualquer momento.
        - **Frutas variadas**: Maçã 🍎, Banana 🍌, Uva 🍇 e Cereja 🍒 — **cada fruta = 1 ponto**.
        - **Fim de Jogo**: Ocorre ao colidir com o próprio corpo ou com as paredes do labirinto.
        """
    )

col_jogo, col_dados = st.columns([1.35, 1.0], gap="large")

with col_jogo:
    # -----------------------------------------------------------------------
    # MOTOR DO JOGO (Canvas 60 FPS embutido em arquivo único)
    # -----------------------------------------------------------------------
    jogo_html = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
      <meta charset="UTF-8" />
      <style>
        * { box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }
        body {
          margin: 0;
          padding: 12px;
          background: #0e1117;
          color: #f0f2f6;
          display: flex;
          flex-direction: column;
          align-items: center;
        }
        .hud {
          width: 520px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: #161b22;
          border: 1px solid #30363d;
          border-radius: 10px;
          padding: 10px 14px;
          margin-bottom: 10px;
          font-size: 14px;
        }
        .badge {
          background: #21262d;
          padding: 4px 10px;
          border-radius: 6px;
          font-weight: 600;
        }
        canvas {
          background: #0a0d12;
          border: 2px solid #30363d;
          border-radius: 10px;
          outline: none;
          box-shadow: 0 8px 24px rgba(0,0,0,0.45);
        }
        .controles {
          width: 520px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-top: 10px;
          font-size: 12px;
          color: #9ba3b0;
        }
        button {
          background: #238636;
          color: #fff;
          border: none;
          border-radius: 6px;
          padding: 8px 14px;
          font-weight: 600;
          cursor: pointer;
        }
        button:hover { background: #2ea043; }
        .btn-sec { background: #1f6feb; }
        .btn-sec:hover { background: #388bfd; }
        .overlay {
          position: relative;
          width: 520px;
        }
        .gameover {
          display: none;
          position: absolute;
          inset: 0;
          background: rgba(14, 17, 23, 0.88);
          border-radius: 10px;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 12px;
          text-align: center;
        }
        .gameover.ativo { display: flex; }
        .gameover h2 { margin: 0; color: #ff6b6b; font-size: 28px; }
      </style>
    </head>
    <body>
      <div class="hud">
        <div>Placar: <span id="placar" class="badge">0</span></div>
        <div>Tamanho: <span id="tamanho" class="badge">3</span></div>
        <div>Cor: <span id="nomeCor" class="badge">Verde</span></div>
        <div>Tempo: <span id="tempo" class="badge">0s</span></div>
      </div>

      <div class="overlay">
        <canvas id="game" width="520" height="520" tabindex="0"></canvas>
        <div id="gameoverScreen" class="gameover">
          <h2>Fim de Jogo!</h2>
          <div id="resumoFinal">Pontuação: 0 | Tamanho: 3</div>
          <button onclick="reiniciarJogo()">🔄 Reiniciar (Tecla B)</button>
        </div>
      </div>

      <div class="controles">
        <span>Clique no tabuleiro para focar • Setas: mover • <b>A</b>: cor • <b>B</b>: reiniciar</span>
        <div>
          <button class="btn-sec" onclick="trocarCor()">Cor (A)</button>
          <button onclick="reiniciarJogo()">Reiniciar (B)</button>
        </div>
      </div>

      <script>
        const canvas = document.getElementById("game");
        const ctx = canvas.getContext("2d");

        const COLS = 26;
        const ROWS = 26;
        const CELL = canvas.width / COLS; // 20px

        const CORES = [
          { nome: "Verde",   cabeca: "#39d353", corpo: "#26a641" },
          { nome: "Ciano",   cabeca: "#58a6ff", corpo: "#1f6feb" },
          { nome: "Dourado", cabeca: "#f2cc60", corpo: "#d29922" },
          { nome: "Roxo",    cabeca: "#bc8cff", corpo: "#8957e5" },
          { nome: "Coral",   cabeca: "#ff7b72", corpo: "#da3633" }
        ];

        const FRUTAS = [
          { nome: "Maçã",   emoji: "🍎" },
          { nome: "Banana", emoji: "🍌" },
          { nome: "Uva",    emoji: "🍇" },
          { nome: "Cereja", emoji: "🍒" }
        ];

        // Paredes internas do labirinto (grade 26x26)
        const LABIRINTO = new Set();
        function addWall(x, y) { LABIRINTO.add(`${x},${y}`); }
        function buildMaze() {
          LABIRINTO.clear();
          for (let i = 0; i < COLS; i++) {
            addWall(i, 0);
            addWall(i, ROWS - 1);
          }
          for (let j = 0; j < ROWS; j++) {
            addWall(0, j);
            addWall(COLS - 1, j);
          }
          // Obstáculos internos com passagens amplas
          for (let x = 5; x <= 10; x++) { addWall(x, 6); addWall(x, 19); }
          for (let x = 15; x <= 20; x++) { addWall(x, 6); addWall(x, 19); }
          for (let y = 9; y <= 16; y++) { addWall(7, y); addWall(18, y); }
          addWall(12, 12); addWall(13, 12);
          addWall(12, 13); addWall(13, 13);
        }
        buildMaze();

        let snake, dir, nextDir, fruta, placar, corIdx, gameOver, startTime, loopId;

        function posLivre() {
          while (true) {
            const x = 1 + Math.floor(Math.random() * (COLS - 2));
            const y = 1 + Math.floor(Math.random() * (ROWS - 2));
            const key = `${x},${y}`;
            if (LABIRINTO.has(key)) continue;
            if (snake.some(s => s.x === x && s.y === y)) continue;
            return { x, y };
          }
        }

        function gerarFruta() {
          const p = posLivre();
          const tipo = FRUTAS[Math.floor(Math.random() * FRUTAS.length)];
          fruta = { x: p.x, y: p.y, ...tipo };
        }

        function atualizarHUD() {
          document.getElementById("placar").textContent = placar;
          document.getElementById("tamanho").textContent = snake.length;
          document.getElementById("nomeCor").textContent = CORES[corIdx].nome;
          const seg = Math.floor((Date.now() - startTime) / 1000);
          document.getElementById("tempo").textContent = `${seg}s`;
        }

        function trocarCor() {
          corIdx = (corIdx + 1) % CORES.length;
          atualizarHUD();
          desenhar();
        }

        function reiniciarJogo() {
          snake = [
            { x: 4, y: 12 },
            { x: 3, y: 12 },
            { x: 2, y: 12 }
          ];
          dir = { x: 1, y: 0 };
          nextDir = { x: 1, y: 0 };
          placar = 0;
          corIdx = typeof corIdx === "number" ? corIdx : 0;
          gameOver = false;
          startTime = Date.now();
          document.getElementById("gameoverScreen").classList.remove("ativo");
          gerarFruta();
          atualizarHUD();
          canvas.focus();
          if (loopId) clearInterval(loopId);
          loopId = setInterval(tick, 125);
          desenhar();
        }

        function encerrarJogo() {
          gameOver = true;
          clearInterval(loopId);
          const resumo = document.getElementById("resumoFinal");
          const dur = Math.floor((Date.now() - startTime) / 1000);
          resumo.textContent = `Pontuação: ${placar} | Tamanho: ${snake.length} | Tempo: ${dur}s`;
          document.getElementById("gameoverScreen").classList.add("ativo");
        }

        function tick() {
          if (gameOver) return;
          dir = nextDir;
          const cabeca = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };

          // Colisão com paredes do labirinto ou próprio corpo
          if (
            LABIRINTO.has(`${cabeca.x},${cabeca.y}`) ||
            snake.some(seg => seg.x === cabeca.x && seg.y === cabeca.y)
          ) {
            encerrarJogo();
            return;
          }

          snake.unshift(cabeca);

          // Comer fruta (+1 ponto e cresce)
          if (cabeca.x === fruta.x && cabeca.y === fruta.y) {
            placar += 1;
            gerarFruta();
          } else {
            snake.pop();
          }

          atualizarHUD();
          desenhar();
        }

        function desenhar() {
          ctx.fillStyle = "#0a0d12";
          ctx.fillRect(0, 0, canvas.width, canvas.height);

          // Grade sutil
          ctx.strokeStyle = "#141923";
          ctx.lineWidth = 1;
          for (let i = 0; i <= COLS; i++) {
            ctx.beginPath(); ctx.moveTo(i * CELL, 0); ctx.lineTo(i * CELL, canvas.height); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(0, i * CELL); ctx.lineTo(canvas.width, i * CELL); ctx.stroke();
          }

          // Paredes do labirinto
          ctx.fillStyle = "#30363d";
          LABIRINTO.forEach(key => {
            const [x, y] = key.split(",").map(Number);
            ctx.fillRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2);
          });

          // Fruta variada
          ctx.font = `${CELL - 2}px serif`;
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillText(fruta.emoji, fruta.x * CELL + CELL / 2, fruta.y * CELL + CELL / 2 + 1);

          // Cobrinha
          const paleta = CORES[corIdx];
          snake.forEach((seg, idx) => {
            ctx.fillStyle = idx === 0 ? paleta.cabeca : paleta.corpo;
            ctx.fillRect(seg.x * CELL + 2, seg.y * CELL + 2, CELL - 4, CELL - 4);
          });
        }

        window.addEventListener("keydown", (e) => {
          const key = e.key.toLowerCase();
          if (["arrowup", "arrowdown", "arrowleft", "arrowright", " "].includes(key)) {
            e.preventDefault();
          }
          if (key === "a") {
            trocarCor();
            return;
          }
          if (key === "b") {
            reiniciarJogo();
            return;
          }
          if (gameOver) return;

          if (key === "arrowup" && dir.y !== 1)    nextDir = { x: 0, y: -1 };
          if (key === "arrowdown" && dir.y !== -1) nextDir = { x: 0, y: 1 };
          if (key === "arrowleft" && dir.x !== 1)  nextDir = { x: -1, y: 0 };
          if (key === "arrowright" && dir.x !== -1) nextDir = { x: 1, y: 0 };
        }, { passive: false });

        reiniciarJogo();
      </script>
    </body>
    </html>
    """
    components.html(jogo_html, height=640, scrolling=False)

with col_dados:
    st.subheader("💾 Armazenamento & Análise 3D (Pandas + Plotly)")

    with st.form("registrar_partida"):
        st.caption("Registre o resultado da sua última partida no histórico local:")
        c1, c2 = st.columns(2)
        p_pts = c1.number_input("Pontuação", min_value=0, step=1, value=0)
        p_tam = c2.number_input("Tamanho final", min_value=3, step=1, value=3)
        c3, c4 = st.columns(2)
        p_dur = c3.number_input("Duração (s)", min_value=1, step=1, value=15)
        p_cor = c4.selectbox("Cor", ["Verde", "Ciano", "Dourado", "Roxo", "Coral"])
        enviado = st.form_submit_button("Salvar no Histórico", use_container_width=True)
        if enviado:
            salvar_partida(p_pts, p_tam, p_dur, p_cor)
            st.success("Partida salva em `historico_cobrinha.json`!")

    df = carregar_historico()

    if df.empty:
        st.info("Nenhuma partida salva ainda. Salve uma pontuação acima para gerar o ranking e o gráfico 3D.")
    else:
        st.metric("Recorde Atual", int(df["pontuacao"].max()))
        st.dataframe(
            df.sort_values("pontuacao", ascending=False).head(8),
            use_container_width=True,
            hide_index=True,
        )

        # Visualização 3D dos dados tabulares do Pandas
        fig = px.scatter_3d(
            df,
            x="duracao_seg",
            y="tamanho_cobra",
            z="pontuacao",
            color="cor_final",
            title="Desempenho 3D: Tempo × Tamanho × Pontuação",
            labels={
                "duracao_seg": "Tempo (s)",
                "tamanho_cobra": "Tamanho",
                "pontuacao": "Pontuação",
                "cor_final": "Cor",
            },
        )
        fig.update_layout(height=360, margin=dict(l=0, r=0, b=0, t=35))
        st.plotly_chart(fig, use_container_width=True)
