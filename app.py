"""
Jogo: Labirinto das Cobrinhas Espacial (Cosmic Snake)
Arquitetura: Entradas -> Processos -> Memória -> Armazenamento -> Saída
Arquivo único pronto para hospedagem no GitHub e Streamlit Community Cloud.

Dependências (requirements.txt):
streamlit
"""

import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. CONFIGURAÇÃO E ARMAZENAMENTO DE SESSÃO (Memória / Estado no Python)
# ==============================================================================
st.set_page_config(
    page_title="Cosmic Snake - Labirinto Espacial",
    page_icon="🌌",
    layout="centered",
    initial_sidebar_state="collapsed"
)

if "recorde_local" not in st.session_state:
    st.session_state["recorde_local"] = 0

# ==============================================================================
# 2. ESTILO DA INTERFACE STREAMLIT (Saída Visual)
# ==============================================================================
st.markdown(
    """
    <style>
        .stApp {
            background-color: #030712;
            color: #e2e8f0;
        }
        #MainMenu, footer, header {visibility: hidden;}
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            max-width: 820px;
        }
        .titulo-jogo {
            text-align: center;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            color: #38bdf8;
            text-shadow: 0 0 12px rgba(56, 189, 248, 0.7);
            margin-bottom: 0.2rem;
        }
        .subtitulo-jogo {
            text-align: center;
            font-size: 0.9rem;
            color: #94a3b8;
            margin-bottom: 0.8rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<h1 class="titulo-jogo">🌌 Cosmic Snake: Labirinto Espacial</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitulo-jogo">Controle com o <b>Mouse</b> (Desktop) ou <b>Toque na Tela</b> (Mobile) • '
    'Desvie de asteroides e use os Buracos Negros!</p>',
    unsafe_allow_html=True,
)

# ==============================================================================
# 3. MOTOR DO JOGO (Entradas -> Processos -> Memória -> Armazenamento -> Saída)
# ==============================================================================
GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body {
        background: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: 'Segoe UI', system-ui, sans-serif;
        overflow: hidden;
        color: #f8fafc;
    }
    #hud {
        width: 100%;
        max-width: 760px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 16px;
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 12px 12px 0 0;
        backdrop-filter: blur(6px);
        font-size: 14px;
    }
    .hud-item span {
        color: #38bdf8;
        font-weight: bold;
        font-size: 16px;
    }
    #status-bonus {
        color: #facc15;
        font-weight: bold;
        font-size: 13px;
        text-shadow: 0 0 8px rgba(250, 204, 21, 0.8);
    }
    #canvas-wrapper {
        position: relative;
        width: 100%;
        max-width: 760px;
        aspect-ratio: 4 / 3;
        background: #020617;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
        box-shadow: 0 0 30px rgba(14, 165, 233, 0.25);
        touch-action: none;
    }
    canvas {
        width: 100%;
        height: 100%;
        display: block;
        cursor: crosshair;
    }
    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 6, 23, 0.82);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        backdrop-filter: blur(4px);
    }
    #overlay.hidden { display: none; }
    #overlay h2 {
        font-size: 32px;
        color: #f43f5e;
        text-shadow: 0 0 16px rgba(244, 63, 94, 0.8);
        margin-bottom: 10px;
    }
    #overlay p {
        font-size: 16px;
        color: #cbd5e1;
        margin-bottom: 6px;
    }
    #final-score {
        font-size: 24px;
        color: #38bdf8;
        font-weight: bold;
        margin: 10px 0 20px 0;
    }
    button {
        padding: 12px 32px;
        font-size: 16px;
        font-weight: bold;
        color: #020617;
        background: linear-gradient(135deg, #38bdf8, #818cf8);
        border: none;
        border-radius: 999px;
        cursor: pointer;
        box-shadow: 0 0 20px rgba(56, 189, 248, 0.5);
        transition: transform 0.15s, box-shadow 0.15s;
    }
    button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 28px rgba(56, 189, 248, 0.8);
    }
    .legenda {
        width: 100%;
        max-width: 760px;
        display: flex;
        justify-content: center;
        gap: 16px;
        flex-wrap: wrap;
        margin-top: 8px;
        font-size: 12px;
        color: #94a3b8;
    }
</style>
</head>
<body>

<div id="hud">
    <div class="hud-item">PLACAR: <span id="score">0</span></div>
    <div id="status-bonus"></div>
    <div class="hud-item">RECORDE: <span id="highscore">0</span></div>
</div>

<div id="canvas-wrapper">
    <canvas id="gameCanvas" width="800" height="600"></canvas>
    <div id="overlay" class="hidden">
        <h2>FIM DE JOGO</h2>
        <p id="death-reason">Você colidiu consigo mesmo!</p>
        <div id="final-score">Placar: 0</div>
        <button id="restartBtn">REINICIAR</button>
    </div>
</div>

<div class="legenda">
    <span>⭐ Poeira Cósmica (+1 pt)</span>
    <span>🪐 Planeta (+1 pt e +Bônus)</span>
    <span>💎 Cristal de Plasma (Câmera Lenta / Invencível)</span>
    <span>🌀 Buraco Negro (Teleporte)</span>
    <span>☄️ Asteroide (Perigo)</span>
</div>

<script>
(() => {
    // -------------------------------------------------------------------------
    // MEMÓRIA & ARMAZENAMENTO (Canvas, Contexto e LocalStorage)
    // -------------------------------------------------------------------------
    const canvas = document.getElementById("gameCanvas");
    const ctx = canvas.getContext("2d");
    const scoreEl = document.getElementById("score");
    const highscoreEl = document.getElementById("highscore");
    const statusBonusEl = document.getElementById("status-bonus");
    const overlay = document.getElementById("overlay");
    const finalScoreEl = document.getElementById("final-score");
    const deathReasonEl = document.getElementById("death-reason");
    const restartBtn = document.getElementById("restartBtn");

    const W = canvas.width;
    const H = canvas.height;

    let highScore = parseInt(localStorage.getItem("cosmic_snake_highscore") || "0", 10);
    highscoreEl.textContent = highScore;

    // Estado do jogo
    let gameOver = false;
    let score = 0;
    let snake = [];
    let targetAngle = 0;
    let currentAngle = 0;
    let baseSpeed = 2.1; // Velocidade inicial pequena
    let speed = baseSpeed;
    let desiredLength = 18;
    const segmentSpacing = 6;
    const headRadius = 9;

    // Ponteiro (Mouse / Touch)
    let pointerX = W / 2 + 100;
    let pointerY = H / 2;

    // Feedback de crescimento (onda de brilho que percorre o corpo)
    let pulseWaves = [];
    let particles = [];

    // Poderes temporários
    let slowMoTimer = 0;
    let invincibilityTimer = 0;

    // Cenário Parallax e Nebulosas
    let parallaxX = 0;
    let parallaxY = 0;
    const starsLayers = [[], [], []];
    const nebulae = [
        { x: 180, y: 150, r: 220, color: "rgba(139, 92, 246, 0.14)" },
        { x: 640, y: 420, r: 260, color: "rgba(236, 72, 153, 0.12)" },
        { x: 450, y: 180, r: 200, color: "rgba(14, 165, 233, 0.12)" }
    ];

    for (let layer = 0; layer < 3; layer++) {
        const count = layer === 0 ? 55 : layer === 1 ? 35 : 20;
        for (let i = 0; i < count; i++) {
            starsLayers[layer].push({
                x: Math.random() * W,
                y: Math.random() * H,
                r: (layer + 1) * 0.7 + Math.random() * 0.8,
                alpha: 0.3 + Math.random() * 0.7,
                twinkle: Math.random() * Math.PI * 2
            });
        }
    }

    // Coletáveis, Portais e Asteroides
    let foods = [];
    let portals = [];
    let asteroids = [];
    let teleportCooldown = 0;

    // -------------------------------------------------------------------------
    // ENTRADAS (Mouse e Touch)
    // -------------------------------------------------------------------------
    function updatePointer(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        pointerX = (clientX - rect.left) * (W / rect.width);
        pointerY = (clientY - rect.top) * (H / rect.height);
    }

    canvas.addEventListener("mousemove", (e) => {
        updatePointer(e.clientX, e.clientY);
    });

    canvas.addEventListener("touchstart", (e) => {
        if (e.touches.length > 0) {
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: true });

    canvas.addEventListener("touchmove", (e) => {
        if (e.touches.length > 0) {
            e.preventDefault();
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    restartBtn.addEventListener("click", resetGame);

    // -------------------------------------------------------------------------
    // INICIALIZAÇÃO / REINÍCIO
    // -------------------------------------------------------------------------
    function resetGame() {
        gameOver = false;
        score = 0;
        scoreEl.textContent = "0";
        statusBonusEl.textContent = "";
        overlay.classList.add("hidden");

        baseSpeed = 2.1;
        speed = baseSpeed;
        desiredLength = 22;
        slowMoTimer = 0;
        invincibilityTimer = 0;
        teleportCooldown = 0;

        pulseWaves = [];
        particles = [];
        foods = [];
        asteroids = [];

        currentAngle = 0;
        targetAngle = 0;
        pointerX = W / 2 + 120;
        pointerY = H / 2;

        // Cria o corpo inicial no centro (tela aberta sem obstáculos no começo)
        snake = [];
        for (let i = 0; i < desiredLength; i++) {
            snake.push({ x: W / 2 - i * segmentSpacing, y: H / 2 });
        }

        // Par de Buracos Negros (Portais)
        portals = [
            { x: 130, y: 130, r: 22, color: "#a855f7", pairIndex: 1 },
            { x: W - 130, y: H - 130, r: 22, color: "#06b6d4", pairIndex: 0 }
        ];

        // Gera comidas variadas iniciais
        for (let i = 0; i < 6; i++) {
            spawnFood();
        }
    }

    function spawnFood() {
        const margin = 45;
        let x, y;
        let tries = 0;
        do {
            x = margin + Math.random() * (W - margin * 2);
            y = margin + Math.random() * (H - margin * 2);
            tries++;
        } while (
            tries < 20 &&
            (portals.some(p => Math.hypot(p.x - x, p.y - y) < 55) ||
             asteroids.some(a => Math.hypot(a.x - x, a.y - y) < a.r + 30))
        );

        const roll = Math.random();
        let type = "star"; // Estrela / poeira cósmica (comum)
        if (roll > 0.85) {
            type = "crystal"; // Cristal de plasma (bônus especial)
        } else if (roll > 0.55) {
            type = "planet"; // Planeta com anel / lua
        }

        foods.push({
            x, y,
            type,
            r: type === "planet" ? 13 : type === "crystal" ? 12 : 9,
            angle: Math.random() * Math.PI * 2
        });
    }

    function spawnAsteroid() {
        const margin = 60;
        let x, y;
        const head = snake[0];
        let tries = 0;
        do {
            x = margin + Math.random() * (W - margin * 2);
            y = margin + Math.random() * (H - margin * 2);
            tries++;
        } while (tries < 25 && Math.hypot(x - head.x, y - head.y) < 160);

        asteroids.push({
            x, y,
            r: 18 + Math.random() * 14,
            vx: (Math.random() - 0.5) * 0.45,
            vy: (Math.random() - 0.5) * 0.45,
            rot: Math.random() * Math.PI * 2,
            rotSpeed: (Math.random() - 0.5) * 0.015
        });
    }

    function createExplosion(x, y, color, count = 16) {
        for (let i = 0; i < count; i++) {
            const ang = Math.random() * Math.PI * 2;
            const spd = 1 + Math.random() * 3.5;
            particles.push({
                x, y,
                vx: Math.cos(ang) * spd,
                vy: Math.sin(ang) * spd,
                life: 1.0,
                decay: 0.025 + Math.random() * 0.02,
                color,
                r: 2 + Math.random() * 2.5
            });
        }
    }

    // -------------------------------------------------------------------------
    // PROCESSOS (Lógica e Física)
    // -------------------------------------------------------------------------
    function update() {
        if (gameOver) return;

        const head = snake[0];

        // Direção suave rumo ao ponteiro do mouse / touch
        const dx = pointerX - head.x;
        const dy = pointerY - head.y;
        if (Math.hypot(dx, dy) > 8) {
            targetAngle = Math.atan2(dy, dx);
        }

        let diff = targetAngle - currentAngle;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        currentAngle += diff * 0.14;

        // Timers de bônus
        if (slowMoTimer > 0) slowMoTimer--;
        if (invincibilityTimer > 0) invincibilityTimer--;
        if (teleportCooldown > 0) teleportCooldown--;

        let activeLabels = [];
        if (slowMoTimer > 0) activeLabels.push("CÂMERA LENTA");
        if (invincibilityTimer > 0) activeLabels.push("INVENCÍVEL");
        statusBonusEl.textContent = activeLabels.join(" • ");

        // Cálculo da velocidade atual
        const speedMult = slowMoTimer > 0 ? 0.55 : 1.0;
        speed = (baseSpeed + score * 0.045) * speedMult;

        // Move a cabeça
        let newX = head.x + Math.cos(currentAngle) * speed;
        let newY = head.y + Math.sin(currentAngle) * speed;

        // Parallax sutil baseado na direção
        parallaxX -= Math.cos(currentAngle) * speed * 0.35;
        parallaxY -= Math.sin(currentAngle) * speed * 0.35;

        // Anel de contenção nas bordas (rebate suave para manter o foco na auto-colisão)
        const pad = headRadius + 4;
        if (newX < pad) { newX = pad; currentAngle = Math.PI - currentAngle; }
        if (newX > W - pad) { newX = W - pad; currentAngle = Math.PI - currentAngle; }
        if (newY < pad) { newY = pad; currentAngle = -currentAngle; }
        if (newY > H - pad) { newY = H - pad; currentAngle = -currentAngle; }

        // Teleporte pelos Buracos Negros (Portais)
        if (teleportCooldown <= 0) {
            for (const p of portals) {
                if (Math.hypot(newX - p.x, newY - p.y) < p.r) {
                    const dest = portals[p.pairIndex];
                    createExplosion(p.x, p.y, p.color, 18);
                    newX = dest.x + Math.cos(currentAngle) * (dest.r + 12);
                    newY = dest.y + Math.sin(currentAngle) * (dest.r + 12);
                    createExplosion(dest.x, dest.y, dest.color, 18);
                    teleportCooldown = 35;
                    break;
                }
            }
        }

        // Atualiza posição dos segmentos do corpo
        snake.unshift({ x: newX, y: newY });
        while (snake.length > desiredLength) {
            snake.pop();
        }

        // Colisão consigo mesma (encerra o jogo)
        if (invincibilityTimer <= 0 && snake.length > 26) {
            for (let i = 18; i < snake.length; i++) {
                if (Math.hypot(newX - snake[i].x, newY - snake[i].y) < headRadius * 1.15) {
                    triggerGameOver("Você colidiu com seu próprio corpo!");
                    return;
                }
            }
        }

        // Movimento e colisão com Asteroides
        for (const a of asteroids) {
            a.x += a.vx;
            a.y += a.vy;
            a.rot += a.rotSpeed;
            if (a.x < a.r + 10 || a.x > W - a.r - 10) a.vx *= -1;
            if (a.y < a.r + 10 || a.y > H - a.r - 10) a.vy *= -1;

            if (invincibilityTimer <= 0 && Math.hypot(newX - a.x, newY - a.y) < a.r + headRadius - 2) {
                triggerGameOver("Você foi atingido por um asteroide!");
                return;
            }
        }

        // Colisão com Comidas (Coletáveis)
        for (let i = foods.length - 1; i >= 0; i--) {
            const f = foods[i];
            f.angle += 0.03;
            if (Math.hypot(newX - f.x, newY - f.y) < f.r + headRadius + 4) {
                foods.splice(i, 1);

                // Regra: cada fruta equivale a 1 ponto
                score += 1;
                scoreEl.textContent = score;
                desiredLength += f.type === "planet" ? 9 : 6;

                // Feedback de crescimento (onda de brilho + partículas)
                const burstColor = f.type === "crystal" ? "#facc15" : f.type === "planet" ? "#fb7185" : "#38bdf8";
                createExplosion(f.x, f.y, burstColor, 18);
                pulseWaves.push({ idx: 0, color: burstColor });

                // Efeitos dos Cristais de Plasma
                if (f.type === "crystal") {
                    if (Math.random() > 0.5) {
                        slowMoTimer = 300; // ~5s
                    } else {
                        invincibilityTimer = 280; // ~4.6s
                    }
                }

                // Fases avançadas: adiciona asteroides aos poucos
                if (score >= 6 && score % 5 === 0 && asteroids.length < 5) {
                    spawnAsteroid();
                }

                // Atualiza recorde no armazenamento local
                if (score > highScore) {
                    highScore = score;
                    highscoreEl.textContent = highScore;
                    localStorage.setItem("cosmic_snake_highscore", String(highScore));
                }

                spawnFood();
            }
        }

        // Atualiza ondas de brilho no corpo
        for (let i = pulseWaves.length - 1; i >= 0; i--) {
            pulseWaves[i].idx += 1.4;
            if (pulseWaves[i].idx >= snake.length) {
                pulseWaves.splice(i, 1);
            }
        }

        // Atualiza partículas
        for (let i = particles.length - 1; i >= 0; i--) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.life -= p.decay;
            if (p.life <= 0) particles.splice(i, 1);
        }
    }

    function triggerGameOver(reason) {
        gameOver = true;
        deathReasonEl.textContent = reason;
        finalScoreEl.textContent = `Placar Final: ${score}`;
        overlay.classList.remove("hidden");
        createExplosion(snake[0].x, snake[0].y, "#f43f5e", 35);
    }

    // -------------------------------------------------------------------------
    // SAÍDA VISUAL (Renderização Espacial)
    // -------------------------------------------------------------------------
    function drawBackground() {
        ctx.fillStyle = "#020617";
        ctx.fillRect(0, 0, W, H);

        // Nebulosas suaves
        for (const n of nebulae) {
            const nx = ((n.x + parallaxX * 0.15) % (W + 200) + (W + 200)) % (W + 200) - 100;
            const ny = ((n.y + parallaxY * 0.15) % (H + 200) + (H + 200)) % (H + 200) - 100;
            const grad = ctx.createRadialGradient(nx, ny, 10, nx, ny, n.r);
            grad.addColorStop(0, n.color);
            grad.addColorStop(1, "rgba(0,0,0,0)");
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(nx, ny, n.r, 0, Math.PI * 2);
            ctx.fill();
        }

        // Estrelas com Parallax
        const now = Date.now() * 0.002;
        starsLayers.forEach((layer, idx) => {
            const mult = (idx + 1) * 0.25;
            for (const s of layer) {
                const sx = ((s.x + parallaxX * mult) % W + W) % W;
                const sy = ((s.y + parallaxY * mult) % H + H) % H;
                const a = s.alpha * (0.65 + 0.35 * Math.sin(now + s.twinkle));
                ctx.fillStyle = `rgba(226, 232, 240, ${a})`;
                ctx.beginPath();
                ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
                ctx.fill();
            }
        });

        // Grade holográfica sutil (radar espacial)
        ctx.strokeStyle = "rgba(56, 189, 248, 0.06)";
        ctx.lineWidth = 1;
        const step = 40;
        const ox = ((parallaxX * 0.5) % step + step) % step;
        const oy = ((parallaxY * 0.5) % step + step) % step;
        ctx.beginPath();
        for (let x = ox; x < W; x += step) {
            ctx.moveTo(x, 0); ctx.lineTo(x, H);
        }
        for (let y = oy; y < H; y += step) {
            ctx.moveTo(0, y); ctx.lineTo(W, y);
        }
        ctx.stroke();
    }

    function drawContainmentRing() {
        const head = snake[0];
        const distBorder = Math.min(head.x, W - head.x, head.y, H - head.y);
        const danger = Math.max(0, 1 - distBorder / 70);
        const alpha = 0.25 + danger * 0.7;
        ctx.strokeStyle = danger > 0.35 ? `rgba(244, 63, 94, ${alpha})` : `rgba(56, 189, 248, ${alpha})`;
        ctx.lineWidth = 3 + danger * 4;
        ctx.strokeRect(2, 2, W - 4, H - 4);
    }

    function drawPortals() {
        const t = Date.now() * 0.005;
        for (const p of portals) {
            const grad = ctx.createRadialGradient(p.x, p.y, 4, p.x, p.y, p.r * 1.4);
            grad.addColorStop(0, "#000000");
            grad.addColorStop(0.55, p.color);
            grad.addColorStop(1, "rgba(0,0,0,0)");
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r * 1.4, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = "#ffffff";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r * 0.8, t, t + Math.PI * 1.4);
            ctx.stroke();
        }
    }

    function drawAsteroids() {
        for (const a of asteroids) {
            ctx.save();
            ctx.translate(a.x, a.y);
            ctx.rotate(a.rot);
            ctx.fillStyle = "#475569";
            ctx.strokeStyle = "#94a3b8";
            ctx.lineWidth = 2;
            ctx.beginPath();
            const spikes = 7;
            for (let i = 0; i < spikes; i++) {
                const ang = (i / spikes) * Math.PI * 2;
                const rad = a.r * (i % 2 === 0 ? 1.0 : 0.82);
                const px = Math.cos(ang) * rad;
                const py = Math.sin(ang) * rad;
                if (i === 0) ctx.moveTo(px, py);
                else ctx.lineTo(px, py);
            }
            ctx.closePath();
            ctx.fill();
            ctx.stroke();
            ctx.restore();
        }
    }

    function drawFoods() {
        for (const f of foods) {
            ctx.save();
            ctx.translate(f.x, f.y);
            if (f.type === "star") {
                ctx.rotate(f.angle);
                ctx.fillStyle = "#38bdf8";
                ctx.shadowColor = "#38bdf8";
                ctx.shadowBlur = 12;
                ctx.beginPath();
                for (let i = 0; i < 4; i++) {
                    const a = (i * Math.PI) / 2;
                    ctx.lineTo(Math.cos(a) * f.r, Math.sin(a) * f.r);
                    ctx.lineTo(Math.cos(a + Math.PI / 4) * (f.r * 0.4), Math.sin(a + Math.PI / 4) * (f.r * 0.4));
                }
                ctx.closePath();
                ctx.fill();
            } else if (f.type === "planet") {
                ctx.fillStyle = "#fb7185";
                ctx.shadowColor = "#fb7185";
                ctx.shadowBlur = 12;
                ctx.beginPath();
                ctx.arc(0, 0, f.r * 0.75, 0, Math.PI * 2);
                ctx.fill();
                ctx.strokeStyle = "#fde68a";
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.ellipse(0, 0, f.r * 1.25, f.r * 0.4, 0.35, 0, Math.PI * 2);
                ctx.stroke();
            } else {
                // Cristal de plasma
                ctx.rotate(f.angle * 1.3);
                ctx.fillStyle = "#facc15";
                ctx.shadowColor = "#facc15";
                ctx.shadowBlur = 16;
                ctx.beginPath();
                ctx.moveTo(0, -f.r);
                ctx.lineTo(f.r * 0.7, 0);
                ctx.lineTo(0, f.r);
                ctx.lineTo(-f.r * 0.7, 0);
                ctx.closePath();
                ctx.fill();
            }
            ctx.restore();
        }
    }

    function drawSnake() {
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const ratio = 1 - i / snake.length;
            const r = Math.max(3.5, headRadius * (0.45 + 0.55 * ratio));

            // Verifica se há uma onda de brilho passando neste segmento
            let waveColor = null;
            for (const w of pulseWaves) {
                if (Math.abs(w.idx - i) < 4) {
                    waveColor = w.color;
                    break;
                }
            }

            ctx.beginPath();
            ctx.arc(seg.x, seg.y, r, 0, Math.PI * 2);
            if (waveColor) {
                ctx.fillStyle = waveColor;
                ctx.shadowColor = waveColor;
                ctx.shadowBlur = 14;
            } else if (invincibilityTimer > 0) {
                ctx.fillStyle = "#facc15";
                ctx.shadowColor = "#facc15";
                ctx.shadowBlur = 10;
            } else {
                ctx.fillStyle = i === 0 ? "#e0f2fe" : `hsl(${195 + i * 1.8}, 85%, 58%)`;
                ctx.shadowColor = "#38bdf8";
                ctx.shadowBlur = i === 0 ? 12 : 4;
            }
            ctx.fill();
            ctx.shadowBlur = 0;

            // Olhos na cabeça
            if (i === 0) {
                const ex = Math.cos(currentAngle + 0.55) * 4.5;
                const ey = Math.sin(currentAngle + 0.55) * 4.5;
                const ex2 = Math.cos(currentAngle - 0.55) * 4.5;
                const ey2 = Math.sin(currentAngle - 0.55) * 4.5;
                ctx.fillStyle = "#020617";
                ctx.beginPath();
                ctx.arc(seg.x + ex, seg.y + ey, 2, 0, Math.PI * 2);
                ctx.arc(seg.x + ex2, seg.y + ey2, 2, 0, Math.PI * 2);
                ctx.fill();
            }
        }
    }

    function drawParticles() {
        for (const p of particles) {
            ctx.globalAlpha = Math.max(0, p.life);
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.globalAlpha = 1;
    }

    function loop() {
        update();
        drawBackground();
        drawContainmentRing();
        drawPortals();
        drawAsteroids();
        drawFoods();
        drawSnake();
        drawParticles();
        requestAnimationFrame(loop);
    }

    resetGame();
    loop();
})();
</script>
</body>
</html>
"""

# Renderiza o jogo em um iframe responsivo no Streamlit
components.html(GAME_HTML, height=680, scrolling=False)
