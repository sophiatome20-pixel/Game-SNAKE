import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. CONFIGURAÇÃO E MEMÓRIA (STREAMLIT)
# ==============================================================================
st.set_page_config(
    page_title="Cosmic Serpent 3D",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Armazenamento em sessão (pode ser expandido para SQLite/JSON se rodar localmente)
if "high_score" not in st.session_state:
    st.session_state.high_score = 0

# Remove margens padrão do Streamlit para imersão total
st.markdown("""
    <style>
        .block-container {
            padding-top: 0.5rem;
            padding-bottom: 0rem;
            padding-left: 0.5rem;
            padding-right: 0.5rem;
        }
        header {visibility: hidden;}
        footer {visibility: hidden;}
        body { background-color: #03050a; }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. ENGINE DO JOGO (ENTRADAS -> PROCESSOS -> SAÍDA VISUAL 3D)
# ==============================================================================
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body, html {
        width: 100%;
        height: 100%;
        overflow: hidden;
        background: #020308;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        color: #fff;
    }
    #game-container {
        position: relative;
        width: 100%;
        height: 96vh;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    canvas {
        display: block;
        border-radius: 12px;
        box-shadow: 0 0 30px rgba(0, 229, 255, 0.25);
        touch-action: none; /* Impede rolagem no mobile ao usar o touch */
    }
    #hud {
        position: absolute;
        top: 15px;
        left: 25px;
        right: 25px;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(5, 12, 28, 0.65);
        border: 1px solid rgba(0, 229, 255, 0.35);
        backdrop-filter: blur(6px);
        padding: 10px 18px;
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(0, 229, 255, 0.15);
    }
    .hud-title { font-size: 11px; color: #7fe7ff; text-transform: uppercase; letter-spacing: 1.5px; }
    .hud-value { font-size: 24px; font-weight: bold; color: #ffffff; text-shadow: 0 0 10px #00e5ff; }
    #status-badges {
        display: flex;
        gap: 10px;
        margin-top: 6px;
    }
    .badge {
        font-size: 12px;
        font-weight: bold;
        padding: 4px 10px;
        border-radius: 20px;
        display: none;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    #badge-slow { background: rgba(0, 150, 255, 0.3); border: 1px solid #00aaff; color: #99d6ff; }
    #badge-inv { background: rgba(255, 200, 0, 0.3); border: 1px solid #ffcc00; color: #ffe680; }

    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 12, 0.82);
        backdrop-filter: blur(8px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        border-radius: 12px;
        text-align: center;
        padding: 20px;
    }
    #overlay h1 {
        font-size: clamp(28px, 5vw, 48px);
        background: linear-gradient(90deg, #00e5ff, #b366ff, #ff4da6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
        text-transform: uppercase;
        letter-spacing: 3px;
    }
    #overlay p {
        color: #b0c4de;
        max-width: 500px;
        font-size: 15px;
        margin-bottom: 20px;
        line-height: 1.5;
    }
    .legend {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 15px;
        margin-bottom: 25px;
        font-size: 13px;
        color: #d0e0ff;
    }
    .legend span { display: flex; align-items: center; gap: 6px; }
    .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
    button {
        padding: 14px 36px;
        font-size: 18px;
        font-weight: bold;
        color: #020308;
        background: linear-gradient(90deg, #00e5ff, #00aaff);
        border: none;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(0, 229, 255, 0.5);
        transition: transform 0.15s, box-shadow 0.15s;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    button:hover { transform: scale(1.05); box-shadow: 0 0 35px rgba(0, 229, 255, 0.85); }
    button:active { transform: scale(0.97); }
</style>
</head>
<body>
<div id="game-container">
    <canvas id="gameCanvas"></canvas>

    <div id="hud">
        <div class="hud-box">
            <div class="hud-title">Placar Cósmico</div>
            <div class="hud-value" id="scoreVal">0</div>
            <div id="status-badges">
                <div class="badge" id="badge-slow">Câmera Lenta</div>
                <div class="badge" id="badge-inv">Invencível</div>
            </div>
        </div>
        <div class="hud-box" style="text-align: right;">
            <div class="hud-title">Recorde (Local)</div>
            <div class="hud-value" id="highScoreVal">0</div>
        </div>
    </div>

    <div id="overlay">
        <h1 id="overlayTitle">Cosmic Serpent 3D</h1>
        <p id="overlayDesc">
            Controle a serpente estelar com o <b>mouse</b> ou <b>toque na tela</b>.<br>
            Use os <b>Buracos Negros</b> para atravessar o espaço e desvie dos <b>Asteroides</b>!
        </p>
        <div class="legend">
            <span><i class="dot" style="background:#ffe066; box-shadow:0 0 8px #ffe066;"></i> Estrela (+1)</span>
            <span><i class="dot" style="background:#ff8533; box-shadow:0 0 8px #ff8533;"></i> Planeta c/ Anéis (+3)</span>
            <span><i class="dot" style="background:#00ffcc; box-shadow:0 0 8px #00ffcc;"></i> Núcleo de Plasma (+5 & Bônus)</span>
        </div>
        <button id="startBtn">Iniciar Missão</button>
    </div>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const overlay = document.getElementById('overlay');
const overlayTitle = document.getElementById('overlayTitle');
const overlayDesc = document.getElementById('overlayDesc');
const startBtn = document.getElementById('startBtn');
const scoreVal = document.getElementById('scoreVal');
const highScoreVal = document.getElementById('highScoreVal');
const badgeSlow = document.getElementById('badge-slow');
const badgeInv = document.getElementById('badge-inv');

let W, H;
function resize() {
    W = Math.min(window.innerWidth - 16, 1280);
    H = Math.min(window.innerHeight - 24, 800);
    canvas.width = W;
    canvas.height = H;
}
window.addEventListener('resize', resize);
resize();

// Memória & Armazenamento
let highScore = Number(localStorage.getItem('cosmic_serpent_hs') || 0);
highScoreVal.textContent = highScore;

// Estado do Jogo
let gameState = 'START'; // START, PLAYING, GAMEOVER
let score = 0;
let baseSpeed = 2.6;
let currentSpeed = baseSpeed;
let pointer = { x: W / 2, y: H / 2, active: false };
let camOffset = { x: 0, y: 0 };

// Cobrinha
let snake = [];
let snakeLength = 18;
let angle = 0;
let segmentSpacing = 6.5;
let headRadius = 11;
let pulseWave = -1; // Onda de choque percorrendo o corpo

// Bônus Temporários
let slowTimer = 0;
let invTimer = 0;
let portalCooldown = 0;

// Cenário e Entidades
let stars = [];
let nebulas = [];
let foods = [];
let particles = [];
let asteroids = [];
let portals = [];

// Inicializa Fundo Parallax e Nebulosas
function initBackground() {
    stars = [];
    for (let i = 0; i < 180; i++) {
        const layer = Math.floor(Math.random() * 3) + 1;
        stars.push({
            x: Math.random() * W,
            y: Math.random() * H,
            r: layer * 0.65 + Math.random() * 0.6,
            layer: layer,
            alpha: 0.3 + Math.random() * 0.7,
            twinkle: Math.random() * Math.PI * 2
        });
    }
    nebulas = [
        { x: W * 0.2, y: H * 0.3, r: 260, color: 'rgba(130, 40, 200, 0.12)' },
        { x: W * 0.8, y: H * 0.7, r: 300, color: 'rgba(20, 100, 220, 0.12)' },
        { x: W * 0.55, y: H * 0.2, r: 220, color: 'rgba(220, 40, 130, 0.09)' }
    ];
}

// Cria Par de Buracos Negros (Portais)
function initPortals() {
    portals = [
        { x: W * 0.22, y: H * 0.5, r: 26, color: '#00e5ff', spin: 0 },
        { x: W * 0.78, y: H * 0.5, r: 26, color: '#c44dff', spin: 0 }
    ];
}

// Gera Comida Variada
function spawnFood() {
    const rand = Math.random();
    let type = 'star'; // Comum
    if (rand > 0.88) type = 'plasma';      // Especial (bônus)
    else if (rand > 0.62) type = 'planet'; // Raro (anéis)

    let fx, fy, valid = false;
    let tries = 0;
    while (!valid && tries < 50) {
        fx = 55 + Math.random() * (W - 110);
        fy = 55 + Math.random() * (H - 110);
        valid = true;
        for (let p of portals) {
            if (Math.hypot(fx - p.x, fy - p.y) < p.r + 45) valid = false;
        }
        for (let a of asteroids) {
            if (Math.hypot(fx - a.x, fy - a.y) < a.r + 35) valid = false;
        }
        tries++;
    }

    foods.push({
        x: fx,
        y: fy,
        type: type,
        r: type === 'star' ? 9 : (type === 'planet' ? 14 : 13),
        pulse: Math.random() * Math.PI * 2
    });
}

// Gera Asteroide (Fases avançadas)
function spawnAsteroid() {
    const r = 16 + Math.random() * 14;
    let ax, ay, valid = false;
    let tries = 0;
    while (!valid && tries < 50) {
        ax = 70 + Math.random() * (W - 140);
        ay = 70 + Math.random() * (H - 140);
        valid = true;
        if (snake.length > 0 && Math.hypot(ax - snake[0].x, ay - snake[0].y) < 160) valid = false;
        for (let p of portals) {
            if (Math.hypot(ax - p.x, ay - p.y) < p.r + r + 50) valid = false;
        }
        tries++;
    }
    const vertices = [];
    const sides = 7 + Math.floor(Math.random() * 4);
    for (let i = 0; i < sides; i++) {
        const a = (i / sides) * Math.PI * 2;
        const rad = r * (0.75 + Math.random() * 0.35);
        vertices.push({ x: Math.cos(a) * rad, y: Math.sin(a) * rad });
    }
    asteroids.push({
        x: ax, y: ay, r: r,
        vx: (Math.random() - 0.5) * 0.45,
        vy: (Math.random() - 0.5) * 0.45,
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 0.015,
        vertices: vertices
    });
}

function createParticles(x, y, color, count = 18) {
    for (let i = 0; i < count; i++) {
        const a = Math.random() * Math.PI * 2;
        const sp = 1 + Math.random() * 4;
        particles.push({
            x: x, y: y,
            vx: Math.cos(a) * sp,
            vy: Math.sin(a) * sp,
            r: 2 + Math.random() * 3,
            color: color,
            life: 1.0,
            decay: 0.025 + Math.random() * 0.025
        });
    }
}

function resetGame() {
    score = 0;
    scoreVal.textContent = score;
    baseSpeed = 2.6;
    currentSpeed = baseSpeed;
    snakeLength = 18;
    angle = 0;
    slowTimer = 0;
    invTimer = 0;
    portalCooldown = 0;
    pulseWave = -1;

    snake = [];
    const startX = W / 2;
    const startY = H / 2;
    for (let i = 0; i < snakeLength; i++) {
        snake.push({ x: startX - i * segmentSpacing, y: startY });
    }
    pointer = { x: startX + 100, y: startY, active: false };
    foods = [];
    particles = [];
    asteroids = [];
    initPortals();
    for (let i = 0; i < 4; i++) spawnFood();

    overlay.style.display = 'none';
    gameState = 'PLAYING';
}

function triggerGameOver(reason) {
    gameState = 'GAMEOVER';
    if (score > highScore) {
        highScore = score;
        localStorage.setItem('cosmic_serpent_hs', highScore);
        highScoreVal.textContent = highScore;
    }
    overlayTitle.textContent = 'Fim de Jogo';
    overlayDesc.innerHTML = `${reason}<br>Pontuação Final: <b style="color:#00e5ff; font-size:20px;">${score}</b>`;
    startBtn.textContent = 'Reiniciar';
    overlay.style.display = 'flex';
}

// ==============================================================================
// ENTRADAS: MOUSE (DESKTOP) E TOUCH (MOBILE)
// ==============================================================================
function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = (clientX - rect.left) * (W / rect.width);
    pointer.y = (clientY - rect.top) * (H / rect.height);
    pointer.active = true;
}

canvas.addEventListener('mousemove', e => updatePointer(e.clientX, e.clientY));
canvas.addEventListener('touchstart', e => {
    e.preventDefault();
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: false });
canvas.addEventListener('touchmove', e => {
    e.preventDefault();
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: false });

startBtn.addEventListener('click', resetGame);

// ==============================================================================
// PROCESSOS: FÍSICA, COLISÕES, BÔNUS E PORTAIS
// ==============================================================================
function update() {
    if (gameState !== 'PLAYING') return;

    // Timers de Bônus
    if (slowTimer > 0) {
        slowTimer--;
        badgeSlow.style.display = 'inline-block';
    } else {
        badgeSlow.style.display = 'none';
    }

    if (invTimer > 0) {
        invTimer--;
        badgeInv.style.display = 'inline-block';
    } else {
        badgeInv.style.display = 'none';
    }

    if (portalCooldown > 0) portalCooldown--;

    // Velocidade dinâmica (câmera lenta reduz 45%)
    const targetSpeed = slowTimer > 0 ? baseSpeed * 0.55 : baseSpeed;
    currentSpeed += (targetSpeed - currentSpeed) * 0.1;

    // Direção suave em relação ao mouse/touch
    const head = snake[0];
    if (pointer.active) {
        const dx = pointer.x - head.x;
        const dy = pointer.y - head.y;
        const targetAngle = Math.atan2(dy, dx);
        let diff = targetAngle - angle;
        while (diff < -Math.PI) diff += Math.PI * 2;
        while (diff > Math.PI) diff -= Math.PI * 2;
        angle += diff * 0.13; // Curva fluida
    }

    // Move a cabeça
    const newHead = {
        x: head.x + Math.cos(angle) * currentSpeed,
        y: head.y + Math.sin(angle) * currentSpeed
    };

    // Anel de Contenção (Rebote/Wrap com faíscas)
    const margin = 12;
    let hitWall = false;
    if (newHead.x < margin) { newHead.x = margin; angle = Math.PI - angle; hitWall = true; }
    if (newHead.x > W - margin) { newHead.x = W - margin; angle = Math.PI - angle; hitWall = true; }
    if (newHead.y < margin) { newHead.y = margin; angle = -angle; hitWall = true; }
    if (newHead.y > H - margin) { newHead.y = H - margin; angle = -angle; hitWall = true; }
    if (hitWall) createParticles(newHead.x, newHead.y, '#00e5ff', 8);

    // Buracos Negros (Portais)
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(newHead.x - p.x, newHead.y - p.y) < p.r) {
                const dest = portals[(i + 1) % portals.length];
                createParticles(p.x, p.y, p.color, 20);
                newHead.x = dest.x + Math.cos(angle) * (dest.r + 14);
                newHead.y = dest.y + Math.sin(angle) * (dest.r + 14);
                createParticles(dest.x, dest.y, dest.color, 20);
                portalCooldown = 40;
                break;
            }
        }
    }

    // Atualiza o corpo da cobra mantendo espaçamento constante
    snake.unshift(newHead);
    while (snake.length > snakeLength) {
        snake.pop();
    }
    for (let i = 1; i < snake.length; i++) {
        const prev = snake[i - 1];
        const curr = snake[i];
        const dx = curr.x - prev.x;
        const dy = curr.y - prev.y;
        const dist = Math.hypot(dx, dy);
        if (dist > segmentSpacing) {
            const ratio = segmentSpacing / dist;
            curr.x = prev.x + dx * ratio;
            curr.y = prev.y + dy * ratio;
        }
    }

    // Atualiza onda de choque de crescimento
    if (pulseWave >= 0) {
        pulseWave += 1.4;
        if (pulseWave > snake.length + 5) pulseWave = -1;
    }

    // Efeito Parallax suave baseado na direção da cobra
    camOffset.x += (Math.cos(angle) * 1.5 - camOffset.x) * 0.05;
    camOffset.y += (Math.sin(angle) * 1.5 - camOffset.y) * 0.05;

    // Colisão com Comidas (Coletáveis)
    for (let i = foods.length - 1; i >= 0; i--) {
        const f = foods[i];
        f.pulse += 0.08;
        if (Math.hypot(newHead.x - f.x, newHead.y - f.y) < headRadius + f.r + 4) {
            let pts = 1;
            let growth = 3;
            let pColor = '#ffe066';

            if (f.type === 'planet') {
                pts = 3;
                growth = 6;
                pColor = '#ff8533';
            } else if (f.type === 'plasma') {
                pts = 5;
                growth = 8;
                pColor = '#00ffcc';
                // Ativa bônus aleatório: Câmera lenta ou Invencibilidade
                if (Math.random() > 0.5) slowTimer = 360; // ~6 segundos
                else invTimer = 360;
            }

            score += pts;
            scoreVal.textContent = score;
            snakeLength += growth;
            baseSpeed = Math.min(6.2, baseSpeed + 0.065);
            pulseWave = 0; // Inicia onda de choque do início à cauda

            createParticles(f.x, f.y, pColor, 22);
            foods.splice(i, 1);
            spawnFood();

            // A cada 6 pontos adiciona um asteroide (máximo 8)
            if (score >= 6 && Math.floor(score / 6) > asteroids.length && asteroids.length < 8) {
                spawnAsteroid();
            }
        }
    }

    // Atualiza Asteroides e Colisão
    for (let a of asteroids) {
        a.x += a.vx;
        a.y += a.vy;
        a.rot += a.vrot;
        if (a.x < a.r + 15 || a.x > W - a.r - 15) a.vx *= -1;
        if (a.y < a.r + 15 || a.y > H - a.r - 15) a.vy *= -1;

        if (invTimer <= 0 && Math.hypot(newHead.x - a.x, newHead.y - a.y) < headRadius + a.r * 0.8) {
            createParticles(newHead.x, newHead.y, '#ff3366', 35);
            triggerGameOver('Você colidiu com um asteroide!');
            return;
        }
    }

    // Colisão da cobra consigo mesma (ignora primeiros 16 segmentos da cabeça)
    if (invTimer <= 0 && snake.length > 20) {
        for (let i = 16; i < snake.length; i++) {
            const seg = snake[i];
            if (Math.hypot(newHead.x - seg.x, newHead.y - seg.y) < headRadius * 1.15) {
                createParticles(newHead.x, newHead.y, '#ff3366', 35);
                triggerGameOver('A serpente colidiu consigo mesma!');
                return;
            }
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

    // Gira portais
    for (let p of portals) p.spin += 0.05;
}

// ==============================================================================
// SAÍDA: RENDERIZAÇÃO REALISTA / 3D
// ==============================================================================
function draw() {
    // Fundo espacial profundo
    const bgGrad = ctx.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, Math.max(W, H) * 0.75);
    bgGrad.addColorStop(0, '#070b1a');
    bgGrad.addColorStop(1, '#010205');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Nebulosas suaves e translúcidas
    for (let n of nebulas) {
        const nx = n.x - camOffset.x * 3;
        const ny = n.y - camOffset.y * 3;
        const ng = ctx.createRadialGradient(nx, ny, 10, nx, ny, n.r);
        ng.addColorStop(0, n.color);
        ng.addColorStop(1, 'transparent');
        ctx.fillStyle = ng;
        ctx.beginPath();
        ctx.arc(nx, ny, n.r, 0, Math.PI * 2);
        ctx.fill();
    }

    // Estrelas com Parallax
    for (let s of stars) {
        s.twinkle += 0.03;
        s.x -= camOffset.x * s.layer * 0.25;
        s.y -= camOffset.y * s.layer * 0.25;
        if (s.x < 0) s.x += W;
        if (s.x > W) s.x -= W;
        if (s.y < 0) s.y += H;
        if (s.y > H) s.y -= H;

        const alpha = s.alpha * (0.65 + 0.35 * Math.sin(s.twinkle));
        ctx.fillStyle = `rgba(220, 240, 255, ${alpha})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
    }

    // Grade Holográfica (Mapa Estelar / Radar)
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.055)';
    ctx.lineWidth = 1;
    const gridSize = 48;
    const ox = (-camOffset.x * 4) % gridSize;
    const oy = (-camOffset.y * 4) % gridSize;
    ctx.beginPath();
    for (let x = ox; x < W; x += gridSize) { ctx.moveTo(x, 0); ctx.lineTo(x, H); }
    for (let y = oy; y < H; y += gridSize) { ctx.moveTo(0, y); ctx.lineTo(W, y); }
    ctx.stroke();

    // Anel de Contenção (Campo de força nas bordas)
    let nearWall = false;
    if (snake.length > 0) {
        const h = snake[0];
        if (h.x < 55 || h.x > W - 55 || h.y < 55 || h.y > H - 55) nearWall = true;
    }
    ctx.strokeStyle = nearWall ? 'rgba(0, 255, 255, 0.85)' : 'rgba(0, 229, 255, 0.35)';
    ctx.lineWidth = nearWall ? 4 : 2;
    ctx.strokeRect(4, 4, W - 8, H - 8);

    // Buracos Negros (Portais)
    for (let p of portals) {
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.spin);

        // Disco de acreção
        const pg = ctx.createRadialGradient(0, 0, p.r * 0.3, 0, 0, p.r * 1.45);
        pg.addColorStop(0, '#000000');
        pg.addColorStop(0.55, p.color);
        pg.addColorStop(1, 'transparent');
        ctx.fillStyle = pg;
        ctx.beginPath();
        ctx.arc(0, 0, p.r * 1.45, 0, Math.PI * 2);
        ctx.fill();

        // Horizonte de eventos
        ctx.fillStyle = '#000000';
        ctx.beginPath();
        ctx.arc(0, 0, p.r * 0.55, 0, Math.PI * 2);
        ctx.fill();

        // Anéis espirais
        ctx.strokeStyle = 'rgba(255,255,255,0.4)';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(0, 0, p.r * 0.85, 0, Math.PI * 1.2);
        ctx.stroke();
        ctx.restore();
    }

    // Asteroides com sombreamento 3D
    for (let a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        ctx.beginPath();
        a.vertices.forEach((v, idx) => idx === 0 ? ctx.moveTo(v.x, v.y) : ctx.lineTo(v.x, v.y));
        ctx.closePath();

        const ag = ctx.createRadialGradient(-a.r * 0.3, -a.r * 0.3, 2, 0, 0, a.r);
        ag.addColorStop(0, '#8a827d');
        ag.addColorStop(1, '#262120');
        ctx.fillStyle = ag;
        ctx.fill();
        ctx.strokeStyle = '#524b48';
        ctx.lineWidth = 1.5;
        ctx.stroke();
        ctx.restore();
    }

    // Comidas (Coletáveis 3D)
    for (let f of foods) {
        const s = 1 + Math.sin(f.pulse) * 0.12;
        ctx.save();
        ctx.translate(f.x, f.y);
        ctx.scale(s, s);

        if (f.type === 'star') {
            const sg = ctx.createRadialGradient(0, 0, 1, 0, 0, f.r * 1.8);
            sg.addColorStop(0, '#ffffff');
            sg.addColorStop(0.4, '#ffe066');
            sg.addColorStop(1, 'transparent');
            ctx.fillStyle = sg;
            ctx.beginPath();
            ctx.arc(0, 0, f.r * 1.8, 0, Math.PI * 2);
            ctx.fill();
        } else if (f.type === 'planet') {
            // Anel traseiro
            ctx.strokeStyle = 'rgba(255, 200, 140, 0.7)';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.ellipse(0, 0, f.r * 1.7, f.r * 0.45, -0.4, 0, Math.PI * 2);
            ctx.stroke();
            // Esfera 3D
            const pg = ctx.createRadialGradient(-4, -4, 2, 0, 0, f.r);
            pg.addColorStop(0, '#ffd480');
            pg.addColorStop(0.6, '#e65c00');
            pg.addColorStop(1, '#4d1a00');
            ctx.fillStyle = pg;
            ctx.beginPath();
            ctx.arc(0, 0, f.r, 0, Math.PI * 2);
            ctx.fill();
        } else if (f.type === 'plasma') {
            // Núcleo de Energia
            const cg = ctx.createRadialGradient(0, 0, 2, 0, 0, f.r * 2);
            cg.addColorStop(0, '#ffffff');
            cg.addColorStop(0.35, '#00ffcc');
            cg.addColorStop(1, 'transparent');
            ctx.fillStyle = cg;
            ctx.beginPath();
            ctx.arc(0, 0, f.r * 2, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = '#00ffcc';
            ctx.rotate(f.pulse * 0.6);
            ctx.fillRect(-f.r * 0.65, -f.r * 0.65, f.r * 1.3, f.r * 1.3);
        }
        ctx.restore();
    }

    // Cobrinha 3D (Segmentos sombreados + Onda de Choque)
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const t = i / snake.length;
        const r = headRadius * (1 - t * 0.55);

        const isPulsing = pulseWave >= 0 && Math.abs(i - pulseWave) < 3.5;
        const sg = ctx.createRadialGradient(seg.x - r * 0.35, seg.y - r * 0.35, r * 0.1, seg.x, seg.y, r);

        if (invTimer > 0) {
            sg.addColorStop(0, '#ffffff');
            sg.addColorStop(0.5, '#ffdd00');
            sg.addColorStop(1, '#806600');
        } else if (isPulsing) {
            sg.addColorStop(0, '#ffffff');
            sg.addColorStop(0.6, '#00ffff');
            sg.addColorStop(1, '#0055aa');
        } else {
            sg.addColorStop(0, '#b3f7ff');
            sg.addColorStop(0.45, `hsl(${190 + t * 85}, 90%, 55%)`);
            sg.addColorStop(1, `hsl(${190 + t * 85}, 95%, 18%)`);
        }

        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, isPulsing ? r * 1.28 : r, 0, Math.PI * 2);
        ctx.fill();

        // Olhos na cabeça
        if (i === 0) {
            ctx.save();
            ctx.translate(seg.x, seg.y);
            ctx.rotate(angle);
            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.arc(4, -4.5, 2.5, 0, Math.PI * 2);
            ctx.arc(4, 4.5, 2.5, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = '#000';
            ctx.beginPath();
            ctx.arc(4.8, -4.5, 1.2, 0, Math.PI * 2);
            ctx.arc(4.8, 4.5, 1.2, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }
    }

    // Partículas de feedback
    for (let p of particles) {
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
    draw();
    requestAnimationFrame(loop);
}

initBackground();
initPortals();
loop();
</script>
</body>
</html>
"""

# Renderiza a aplicação completa dentro do Streamlit
components.html(game_html, height=780, scrolling=False)
