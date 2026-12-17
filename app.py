"""
Jogo da Cobrinha Cósmica 3D (Cosmic Snake Arena)
Autor: Engenheiro Python Sênior
Arquitetura: Entradas -> Processos -> Memória -> Armazenamento -> Saída
Deploy: Arquivo único pronto para GitHub + Streamlit Community Cloud
"""

import streamlit as st
import streamlit.components.v1 as components

# 1. CONFIGURAÇÃO DA PÁGINA E ESTADO (MEMÓRIA DO STREAMLIT)
st.set_page_config(
    page_title="Cosmic Snake 3D",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Nota técnica: Pygame é importado de forma segura apenas caso o ambiente local
# possua suporte, garantindo compatibilidade total em servidores headless (Streamlit Cloud).
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

# Estilização minimalista para maximizar a área do universo
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        header {visibility: hidden;}
        footer {visibility: hidden;}
        body {
            background-color: #03050a;
            color: #e0f2fe;
        }
    </style>
""", unsafe_allow_html=True)

# 2. MOTOR GRÁFICO E LÓGICO EMBARCADO (60 FPS, Mouse + Touch, Visual 3D Espacial)
GAME_HTML = """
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
    }
    #game-container {
        position: relative;
        width: 100vw;
        height: 88vh;
        min-height: 550px;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 0 40px rgba(0, 212, 255, 0.15);
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
        touch-action: none;
    }
    /* HUD Superior */
    #hud {
        position: absolute;
        top: 18px;
        left: 24px;
        right: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(6, 12, 28, 0.65);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 10px 20px;
        border-radius: 30px;
        color: #f0f9ff;
        font-size: 16px;
        font-weight: 600;
        letter-spacing: 1px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .score-val { color: #38bdf8; font-size: 20px; text-shadow: 0 0 10px #38bdf8; }
    .high-val { color: #c084fc; font-size: 18px; text-shadow: 0 0 10px #c084fc; }
    #powerup-badge {
        position: absolute;
        top: 75px;
        left: 50%;
        transform: translateX(-50%);
        padding: 6px 18px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 14px;
        letter-spacing: 1.5px;
        display: none;
        pointer-events: none;
        z-index: 10;
        text-transform: uppercase;
    }
    /* Tela de Game Over */
    #gameover-screen {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 12, 0.82);
        backdrop-filter: blur(10px);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        color: white;
        text-align: center;
    }
    #gameover-screen h1 {
        font-size: 48px;
        letter-spacing: 4px;
        background: linear-gradient(90deg, #f43f5e, #c084fc, #38bdf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 12px;
        text-shadow: 0 0 30px rgba(244, 63, 94, 0.3);
    }
    #gameover-screen p {
        font-size: 22px;
        color: #cbd5e1;
        margin-bottom: 30px;
    }
    #restart-btn {
        background: linear-gradient(135deg, #0ea5e9, #6366f1);
        color: white;
        border: none;
        padding: 15px 42px;
        font-size: 18px;
        font-weight: bold;
        letter-spacing: 2px;
        border-radius: 50px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(14, 165, 233, 0.6);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    #restart-btn:hover {
        transform: scale(1.06);
        box-shadow: 0 0 40px rgba(99, 102, 241, 0.9);
    }
    /* Legenda discreta inferior */
    #legend {
        position: absolute;
        bottom: 14px;
        left: 50%;
        transform: translateX(-50%);
        color: rgba(148, 163, 184, 0.75);
        font-size: 12px;
        letter-spacing: 0.5px;
        pointer-events: none;
        background: rgba(2, 6, 23, 0.5);
        padding: 5px 16px;
        border-radius: 20px;
        border: 1px solid rgba(56, 189, 248, 0.15);
    }
</style>
</head>
<body>

<div id="game-container">
    <div id="hud">
        <div class="hud-box">
            <span>PLACAR: <span id="score" class="score-val">0</span></span>
            <span>|</span>
            <span>RECORDE: <span id="highscore" class="high-val">0</span></span>
        </div>
        <div class="hud-box">
            <span>VELOCIDADE: <span id="speed-lvl" style="color:#34d399;">1.0x</span></span>
        </div>
    </div>

    <div id="powerup-badge"></div>

    <div id="gameover-screen">
        <h1>FIM DE JOGO</h1>
        <p>Pontuação Final: <strong id="final-score" style="color:#38bdf8;">0</strong></p>
        <button id="restart-btn">REINICIAR MISSÃO</button>
    </div>

    <div id="legend">
        Mova o mouse ou deslize o dedo na tela • ⭐ Estrela (+1) • 🪐 Planeta (+3) • 💎 Cristal (Bônus) • 🕳️ Portais
    </div>

    <canvas id="gameCanvas"></canvas>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

let W, H;
function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    W = canvas.width = rect.width;
    H = canvas.height = rect.height;
}
window.addEventListener('resize', resize);
resize();

// --- ARMAZENAMENTO (High Score persistente) ---
let highScore = parseInt(localStorage.getItem('cosmic_snake_highscore')) || 0;
document.getElementById('highscore').innerText = highScore;

// --- MEMÓRIA E ESTADO DO JOGO ---
let score = 0;
let gameOver = false;
let time = 0;

// Cobra
let snake = [];
let targetAngle = 0;
let currentAngle = 0;
let baseSpeed = 2.6;       // Velocidade inicial pequena
let speedMultiplier = 1.0;
let segmentDistance = 7;
let targetLength = 22;
let headRadius = 11;

// Feedback de crescimento (Onda de choque ao longo do corpo)
let shockwaves = []; // { position: 0..snake.length, color }
let particles = [];

// Power-ups
let activePowerup = null; // { type: 'slow' | 'invincible', timer: ms }

// Entradas (Mouse e Touch)
let pointer = { x: W / 2 + 100, y: H / 2, active: false };

function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = clientX - rect.left;
    pointer.y = clientY - rect.top;
    pointer.active = true;
}

canvas.addEventListener('mousemove', e => updatePointer(e.clientX, e.clientY));
canvas.addEventListener('touchstart', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });
canvas.addEventListener('touchmove', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });

// --- CENÁRIO: PARALLAX DE ESTRELAS E NEBULOSAS ---
let stars = [];
function initStars() {
    stars = [];
    for (let i = 0; i < 180; i++) {
        stars.push({
            x: Math.random() * W,
            y: Math.random() * H,
            r: Math.random() * 1.8 + 0.4,
            layer: Math.random() * 2.5 + 0.3, // Profundidade parallax
            alpha: Math.random() * 0.8 + 0.2,
            twinkle: Math.random() * 0.03 + 0.01
        });
    }
}

let nebulae = [];
function initNebulae() {
    nebulae = [
        { x: W * 0.2, y: H * 0.25, r: 280, color: 'rgba(139, 92, 246, 0.08)' }, // Roxo
        { x: W * 0.8, y: H * 0.7,  r: 320, color: 'rgba(14, 165, 233, 0.07)' }, // Azul
        { x: W * 0.55, y: H * 0.2, r: 250, color: 'rgba(217, 70, 239, 0.06)' }  // Magenta
    ];
}

// --- COLETÁVEIS (Estrelas, Planetas, Cristais) ---
let collectibles = [];
function spawnCollectible(forceType = null) {
    const margin = 70;
    const x = margin + Math.random() * (W - margin * 2);
    const y = margin + Math.random() * (H - margin * 2);
    const rand = Math.random();
    let type = forceType || (rand < 0.65 ? 'star' : (rand < 0.88 ? 'planet' : 'crystal'));

    collectibles.push({
        x, y, type,
        r: type === 'star' ? 9 : (type === 'planet' ? 14 : 12),
        points: type === 'star' ? 1 : (type === 'planet' ? 3 : 2),
        angle: Math.random() * Math.PI * 2,
        pulse: Math.random() * Math.PI * 2
    });
}

// --- PORTAIS (BURACOS NEGROS) ---
let blackHoles = [];
let teleportCooldown = 0;
function initBlackHoles() {
    blackHoles = [
        { x: W * 0.18, y: H * 0.72, r: 26, color: '#a855f7' },
        { x: W * 0.82, y: H * 0.28, r: 26, color: '#38bdf8' }
    ];
}

// --- ASTEROIDES (Aparecem progressivamente com o placar) ---
let asteroids = [];
function spawnAsteroid() {
    const side = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const speed = 0.5 + Math.random() * 0.8;
    if (side === 0) { x = -30; y = Math.random() * H; vx = speed; vy = (Math.random() - 0.5) * speed; }
    else if (side === 1) { x = W + 30; y = Math.random() * H; vx = -speed; vy = (Math.random() - 0.5) * speed; }
    else if (side === 2) { x = Math.random() * W; y = -30; vx = (Math.random() - 0.5) * speed; vy = speed; }
    else { x = Math.random() * W; y = H + 30; vx = (Math.random() - 0.5) * speed; vy = -speed; }

    asteroids.push({
        x, y, vx, vy,
        r: 16 + Math.random() * 14,
        rot: Math.random() * Math.PI * 2,
        vRot: (Math.random() - 0.5) * 0.03,
        vertices: Array.from({ length: 8 }, () => 0.75 + Math.random() * 0.35)
    });
}

// --- PARTÍCULAS ---
function emitParticles(x, y, color, count = 18) {
    for (let i = 0; i < count; i++) {
        const ang = Math.random() * Math.PI * 2;
        const spd = Math.random() * 4 + 1;
        particles.push({
            x, y,
            vx: Math.cos(ang) * spd,
            vy: Math.sin(ang) * spd,
            life: 1,
            decay: 0.02 + Math.random() * 0.02,
            r: Math.random() * 3.5 + 1.5,
            color
        });
    }
}

// --- INICIALIZAÇÃO / REINÍCIO ---
function initGame() {
    score = 0;
    gameOver = false;
    speedMultiplier = 1.0;
    targetLength = 22;
    activePowerup = null;
    shockwaves = [];
    particles = [];
    asteroids = [];
    collectibles = [];
    teleportCooldown = 0;

    document.getElementById('score').innerText = '0';
    document.getElementById('speed-lvl').innerText = '1.0x';
    document.getElementById('powerup-badge').style.display = 'none';
    document.getElementById('gameover-screen').style.display = 'none';

    initStars();
    initNebulae();
    initBlackHoles();

    // Posiciona cobra no centro
    snake = [];
    const startX = W / 2;
    const startY = H / 2;
    currentAngle = 0;
    targetAngle = 0;
    for (let i = 0; i < targetLength; i++) {
        snake.push({ x: startX - i * segmentDistance, y: startY });
    }

    // Spawna itens iniciais variados
    for (let i = 0; i < 4; i++) spawnCollectible();
    spawnCollectible('planet');
}

document.getElementById('restart-btn').addEventListener('click', initGame);

// --- PROCESSO DE ATUALIZAÇÃO (FÍSICA E REGRAS) ---
function update() {
    if (gameOver) return;
    time += 0.016;

    if (teleportCooldown > 0) teleportCooldown--;

    // Atualiza Power-up
    const badge = document.getElementById('powerup-badge');
    if (activePowerup) {
        activePowerup.timer -= 16;
        if (activePowerup.timer <= 0) {
            activePowerup = null;
            badge.style.display = 'none';
        } else {
            badge.style.display = 'block';
            const secs = (activePowerup.timer / 1000).toFixed(1);
            if (activePowerup.type === 'slow') {
                badge.innerText = `⏳ CÂMERA LENTA: ${secs}s`;
                badge.style.background = 'rgba(56, 189, 248, 0.25)';
                badge.style.border = '1px solid #38bdf8';
                badge.style.color = '#7dd3fc';
            } else {
                badge.innerText = `🛡️ INVENCÍVEL: ${secs}s`;
                badge.style.background = 'rgba(250, 204, 21, 0.25)';
                badge.style.border = '1px solid #facc15';
                badge.style.color = '#fef08a';
            }
        }
    }

    // Controle suave pela entrada (Mouse / Touch)
    const head = snake[0];
    if (pointer.active) {
        const dx = pointer.x - head.x;
        const dy = pointer.y - head.y;
        targetAngle = Math.atan2(dy, dx);
    }

    // Interpolação angular (curva suave e realista)
    let diff = targetAngle - currentAngle;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    currentAngle += diff * 0.14;

    // Velocidade efetiva (reduzida se Câmera Lenta estiver ativa)
    const slowFactor = (activePowerup && activePowerup.type === 'slow') ? 0.55 : 1.0;
    const currentSpeed = baseSpeed * speedMultiplier * slowFactor;

    let newHeadX = head.x + Math.cos(currentAngle) * currentSpeed;
    let newHeadY = head.y + Math.sin(currentAngle) * currentSpeed;

    // Anel de Contenção (rebate suavemente nas bordas como campo de força)
    const pad = headRadius + 4;
    if (newHeadX < pad) { newHeadX = pad; currentAngle = Math.PI - currentAngle; emitParticles(newHeadX, newHeadY, '#38bdf8', 5); }
    if (newHeadX > W - pad) { newHeadX = W - pad; currentAngle = Math.PI - currentAngle; emitParticles(newHeadX, newHeadY, '#38bdf8', 5); }
    if (newHeadY < pad) { newHeadY = pad; currentAngle = -currentAngle; emitParticles(newHeadX, newHeadY, '#38bdf8', 5); }
    if (newHeadY > H - pad) { newHeadY = H - pad; currentAngle = -currentAngle; emitParticles(newHeadX, newHeadY, '#38bdf8', 5); }

    // Buracos Negros (Portais)
    if (teleportCooldown <= 0 && blackHoles.length === 2) {
        for (let i = 0; i < 2; i++) {
            const bh = blackHoles[i];
            const dist = Math.hypot(newHeadX - bh.x, newHeadY - bh.y);
            if (dist < bh.r + 4) {
                const targetBh = blackHoles[1 - i];
                newHeadX = targetBh.x + Math.cos(currentAngle) * (targetBh.r + 14);
                newHeadY = targetBh.y + Math.sin(currentAngle) * (targetBh.r + 14);
                teleportCooldown = 45;
                emitParticles(bh.x, bh.y, bh.color, 20);
                emitParticles(targetBh.x, targetBh.y, targetBh.color, 20);
                break;
            }
        }
    }

    // Move o corpo da cobra (efeito cadeia orgânica 3D)
    snake.unshift({ x: newHeadX, y: newHeadY });
    for (let i = 1; i < snake.length; i++) {
        const prev = snake[i - 1];
        const curr = snake[i];
        const dx = prev.x - curr.x;
        const dy = prev.y - curr.y;
        const dist = Math.hypot(dx, dy);
        if (dist > segmentDistance) {
            const angle = Math.atan2(dy, dx);
            curr.x = prev.x - Math.cos(angle) * segmentDistance;
            curr.y = prev.y - Math.sin(angle) * segmentDistance;
        }
    }
    while (snake.length > targetLength) snake.pop();

    // Atualiza ondas de choque no corpo
    for (let i = shockwaves.length - 1; i >= 0; i--) {
        shockwaves[i].pos += 1.4;
        if (shockwaves[i].pos > snake.length) shockwaves.splice(i, 1);
    }

    // Parallax do fundo com base no movimento da cobra
    const moveX = Math.cos(currentAngle) * currentSpeed;
    const moveY = Math.sin(currentAngle) * currentSpeed;
    stars.forEach(s => {
        s.x -= moveX * 0.12 * s.layer;
        s.y -= moveY * 0.12 * s.layer;
        if (s.x < 0) s.x = W;
        if (s.x > W) s.x = 0;
        if (s.y < 0) s.y = H;
        if (s.y > H) s.y = 0;
        s.alpha += Math.sin(time * 5 + s.r) * 0.005;
    });

    // Colisão com Coletáveis
    for (let i = collectibles.length - 1; i >= 0; i--) {
        const c = collectibles[i];
        c.pulse += 0.08;
        c.angle += 0.02;
        if (Math.hypot(head.x - c.x, head.y - c.y) < headRadius + c.r + 3) {
            score += c.points;
            targetLength += c.points * 3;
            speedMultiplier = Math.min(2.6, 1.0 + score * 0.025);

            document.getElementById('score').innerText = score;
            document.getElementById('speed-lvl').innerText = speedMultiplier.toFixed(1) + 'x';

            if (score > highScore) {
                highScore = score;
                localStorage.setItem('cosmic_snake_highscore', highScore);
                document.getElementById('highscore').innerText = highScore;
            }

            // Onda de choque e partículas
            const fxColor = c.type === 'star' ? '#fde047' : (c.type === 'planet' ? '#fb923c' : '#38bdf8');
            emitParticles(c.x, c.y, fxColor, 22);
            shockwaves.push({ pos: 0, color: fxColor });

            // Ativa Power-Up se for Cristal
            if (c.type === 'crystal') {
                const pType = Math.random() < 0.5 ? 'slow' : 'invincible';
                activePowerup = { type: pType, timer: 6000 };
            }

            collectibles.splice(i, 1);
            spawnCollectible();

            // Spawna asteroides em fases mais avançadas (placar >= 6)
            if (score >= 6 && asteroids.length < Math.min(6, Math.floor(score / 4))) {
                spawnAsteroid();
            }
        }
    }

    // Atualiza e checa Asteroides
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const a = asteroids[i];
        a.x += a.vx * slowFactor;
        a.y += a.vy * slowFactor;
        a.rot += a.vRot;

        if (a.x < -60 || a.x > W + 60 || a.y < -60 || a.y > H + 60) {
            asteroids.splice(i, 1);
            spawnAsteroid();
            continue;
        }

        if (!(activePowerup && activePowerup.type === 'invincible')) {
            if (Math.hypot(head.x - a.x, head.y - a.y) < headRadius + a.r * 0.78) {
                triggerGameOver();
            }
        }
    }

    // Colisão com o próprio corpo (ignora pescoço)
    if (!(activePowerup && activePowerup.type === 'invincible')) {
        for (let i = 16; i < snake.length; i++) {
            const seg = snake[i];
            if (Math.hypot(head.x - seg.x, head.y - seg.y) < headRadius * 1.15) {
                triggerGameOver();
                break;
            }
        }
    }

    // Atualiza Partículas
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;
        p.life -= p.decay;
        if (p.life <= 0) particles.splice(i, 1);
    }
}

function triggerGameOver() {
    gameOver = true;
    emitParticles(snake[0].x, snake[0].y, '#f43f5e', 45);
    document.getElementById('final-score').innerText = score;
    document.getElementById('gameover-screen').style.display = 'flex';
}

// --- SAÍDA: RENDERIZAÇÃO 3D REALISTA ---
function draw() {
    // 1. Fundo Espacial Profundo
    const bgGrad = ctx.createRadialGradient(W/2, H/2, 100, W/2, H/2, Math.max(W, H));
    bgGrad.addColorStop(0, '#091026');
    bgGrad.addColorStop(1, '#020308');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // 2. Nebulosas Coloridas Translúcidas
    nebulae.forEach(n => {
        const g = ctx.createRadialGradient(n.x, n.y, 10, n.x, n.y, n.r);
        g.addColorStop(0, n.color);
        g.addColorStop(1, 'transparent');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
        ctx.fill();
    });

    // 3. Estrelas Parallax
    stars.forEach(s => {
        ctx.fillStyle = `rgba(240, 249, 255, ${Math.max(0.1, Math.min(1, s.alpha))})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
    });

    // 4. Grade Holográfica (Radar Estelar Sutil)
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.06)';
    ctx.lineWidth = 1;
    const gridSize = 60;
    for (let x = 0; x < W; x += gridSize) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y < H; y += gridSize) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // 5. Anel de Contenção (Campo de Força nas Bordas)
    const head = snake[0];
    const nearEdge = head && (head.x < 70 || head.x > W - 70 || head.y < 70 || head.y > H - 70);
    ctx.strokeStyle = nearEdge ? 'rgba(56, 189, 248, 0.85)' : 'rgba(56, 189, 248, 0.28)';
    ctx.lineWidth = nearEdge ? 5 : 2;
    ctx.shadowColor = '#38bdf8';
    ctx.shadowBlur = nearEdge ? 20 : 8;
    ctx.strokeRect(2, 2, W - 4, H - 4);
    ctx.shadowBlur = 0;

    // 6. Buracos Negros (Portais)
    blackHoles.forEach(bh => {
        ctx.save();
        ctx.translate(bh.x, bh.y);
        ctx.rotate(time * 1.5);
        const halo = ctx.createRadialGradient(0, 0, bh.r * 0.4, 0, 0, bh.r * 1.6);
        halo.addColorStop(0, '#000000');
        halo.addColorStop(0.55, bh.color);
        halo.addColorStop(1, 'transparent');
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(0, 0, bh.r * 1.6, 0, Math.PI * 2);
        ctx.fill();

        // Horizonte de eventos
        ctx.fillStyle = '#020205';
        ctx.beginPath();
        ctx.arc(0, 0, bh.r * 0.65, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = bh.color;
        ctx.lineWidth = 2;
        ctx.setLineDash([8, 6]);
        ctx.beginPath();
        ctx.arc(0, 0, bh.r * 0.9, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
    });

    // 7. Coletáveis 3D (Estrelas, Planetas com Anéis, Cristais)
    collectibles.forEach(c => {
        ctx.save();
        ctx.translate(c.x, c.y);
        const scale = 1 + Math.sin(c.pulse) * 0.08;
        ctx.scale(scale, scale);

        if (c.type === 'star') {
            ctx.shadowColor = '#fde047';
            ctx.shadowBlur = 18;
            const g = ctx.createRadialGradient(-2, -2, 1, 0, 0, c.r);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.4, '#fde047');
            g.addColorStop(1, '#f59e0b');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(0, 0, c.r, 0, Math.PI * 2);
            ctx.fill();
        } else if (c.type === 'planet') {
            ctx.shadowColor = '#fb923c';
            ctx.shadowBlur = 15;
            // Anel traseiro
            ctx.strokeStyle = 'rgba(253, 186, 116, 0.75)';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.7, c.r * 0.5, -0.35, Math.PI, Math.PI * 2);
            ctx.stroke();
            // Esfera 3D do planeta
            const g = ctx.createRadialGradient(-4, -4, 2, 0, 0, c.r);
            g.addColorStop(0, '#ffedd5');
            g.addColorStop(0.4, '#f97316');
            g.addColorStop(1, '#431407');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(0, 0, c.r, 0, Math.PI * 2);
            ctx.fill();
            // Anel frontal
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.7, c.r * 0.5, -0.35, 0, Math.PI);
            ctx.stroke();
        } else if (c.type === 'crystal') {
            ctx.rotate(c.angle);
            ctx.shadowColor = '#38bdf8';
            ctx.shadowBlur = 22;
            const g = ctx.createLinearGradient(-c.r, -c.r, c.r, c.r);
            g.addColorStop(0, '#e0f2fe');
            g.addColorStop(0.5, '#0ea5e9');
            g.addColorStop(1, '#6366f1');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.moveTo(0, -c.r * 1.2);
            ctx.lineTo(c.r * 0.85, 0);
            ctx.lineTo(0, c.r * 1.2);
            ctx.lineTo(-c.r * 0.85, 0);
            ctx.closePath();
            ctx.fill();
        }
        ctx.restore();
    });

    // 8. Asteroides 3D
    asteroids.forEach(a => {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        ctx.fillStyle = '#475569';
        ctx.strokeStyle = '#94a3b8';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        a.vertices.forEach((v, idx) => {
            const ang = (idx / a.vertices.length) * Math.PI * 2;
            const px = Math.cos(ang) * a.r * v;
            const py = Math.sin(ang) * a.r * v;
            if (idx === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
        });
        ctx.closePath();
        const g = ctx.createRadialGradient(-a.r * 0.3, -a.r * 0.3, 2, 0, 0, a.r);
        g.addColorStop(0, '#94a3b8');
        g.addColorStop(0.6, '#334155');
        g.addColorStop(1, '#0f172a');
        ctx.fillStyle = g;
        ctx.fill();
        ctx.stroke();
        ctx.restore();
    });

    // 9. Cobra 3D com Iluminação Especular e Onda de Choque
    const isInvincible = activePowerup && activePowerup.type === 'invincible';
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const ratio = i / snake.length;
        const r = i === 0 ? headRadius : Math.max(4, headRadius * (1 - ratio * 0.55));

        // Verifica se há uma onda de choque passando por este segmento
        let shockColor = null;
        for (const sw of shockwaves) {
            if (Math.abs(sw.pos - i) < 3) { shockColor = sw.color; break; }
        }

        const g = ctx.createRadialGradient(seg.x - r * 0.3, seg.y - r * 0.3, r * 0.1, seg.x, seg.y, r);
        if (shockColor) {
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.5, shockColor);
            g.addColorStop(1, '#0f172a');
            ctx.shadowColor = shockColor;
            ctx.shadowBlur = 16;
        } else if (isInvincible) {
            g.addColorStop(0, '#fef08a');
            g.addColorStop(0.5, '#eab308');
            g.addColorStop(1, '#713f12');
            ctx.shadowColor = '#facc15';
            ctx.shadowBlur = 12;
        } else {
            g.addColorStop(0, '#a5f3fc');
            g.addColorStop(0.45, '#0284c7');
            g.addColorStop(1, '#1e1b4b');
            ctx.shadowBlur = 0;
        }

        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, r, 0, Math.PI * 2);
        ctx.fill();

        // Olhos brilhantes na cabeça
        if (i === 0) {
            ctx.save();
            ctx.translate(seg.x, seg.y);
            ctx.rotate(currentAngle);
            ctx.fillStyle = '#ffffff';
            ctx.shadowColor = '#38bdf8';
            ctx.shadowBlur = 10;
            ctx.beginPath(); ctx.arc(4, -4.5, 2.6, 0, Math.PI * 2); ctx.fill();
            ctx.beginPath(); ctx.arc(4,  4.5, 2.6, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#020617';
            ctx.beginPath(); ctx.arc(5, -4.5, 1.2, 0, Math.PI * 2); ctx.fill();
            ctx.beginPath(); ctx.arc(5,  4.5, 1.2, 0, Math.PI * 2); ctx.fill();
            ctx.restore();
        }
    }
    ctx.shadowBlur = 0;

    // 10. Partículas de Explosão / Onda
    particles.forEach(p => {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.globalAlpha = 1;
}

function loop() {
    update();
    draw();
    requestAnimationFrame(loop);
}

initGame();
loop();
</script>
</body>
</html>
"""

# 3. RENDERIZAÇÃO FINAL NA INTERFACE STREAMLIT
components.html(GAME_HTML, height=680, scrolling=False)
