import streamlit as st
import streamlit.components.v1 as components

# Configuração da Página (Armazenamento / Interface)
st.set_page_config(
    page_title="Cosmic Snake 3D - Nebulosa",
    page_icon="🐍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilo para remover margens do Streamlit e focar 100% no jogo
st.markdown("""
    <style>
        .block-container {
            padding-top: 0.5rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
            max-width: 100%;
        }
        header {visibility: hidden;}
        footer {visibility: hidden;}
        body {
            background-color: #02030a;
            overflow: hidden;
        }
        iframe {
            border-radius: 12px;
            box-shadow: 0 0 30px rgba(0, 240, 255, 0.15);
            border: 1px solid rgba(0, 240, 255, 0.25);
        }
    </style>
""", unsafe_allow_html=True)

# Engine do Jogo em HTML5/JS/Three.js (Embutida para suportar Mouse, Touch e 3D Realista no Navegador)
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body {
        background: #02030a;
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        touch-action: none;
    }
    canvas {
        display: block;
        width: 100vw;
        height: 100vh;
    }
    /* HUD Holográfico */
    #hud {
        position: absolute;
        top: 16px;
        left: 20px;
        right: 20px;
        display: flex;
        justify-content: space-between;
        pointer-events: none;
        z-index: 10;
    }
    .panel {
        background: rgba(5, 12, 30, 0.55);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(0, 240, 255, 0.35);
        border-radius: 10px;
        padding: 10px 18px;
        color: #e0f7ff;
        box-shadow: 0 0 15px rgba(0, 240, 255, 0.15);
        display: flex;
        gap: 20px;
        align-items: center;
    }
    .stat-box { text-align: center; }
    .stat-label { font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: #70d6ff; }
    .stat-val { font-size: 22px; font-weight: 800; color: #ffffff; text-shadow: 0 0 10px rgba(0, 240, 255, 0.7); }
    
    #powerup-badge {
        position: absolute;
        top: 82px;
        left: 20px;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: bold;
        color: #fff;
        display: none;
        z-index: 10;
        text-transform: uppercase;
        letter-spacing: 1px;
        animation: pulse 1s infinite alternate;
    }
    @keyframes pulse { from { opacity: 0.75; transform: scale(0.98); } to { opacity: 1; transform: scale(1.03); } }

    /* Tela de Game Over */
    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 15, 0.78);
        backdrop-filter: blur(10px);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        color: #fff;
        text-align: center;
    }
    #overlay h1 {
        font-size: 46px;
        letter-spacing: 4px;
        text-transform: uppercase;
        background: linear-gradient(90deg, #ff3e6c, #ff9e00);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 25px rgba(255, 62, 108, 0.4);
        margin-bottom: 10px;
    }
    #overlay p {
        font-size: 18px;
        color: #b8e1ff;
        margin-bottom: 24px;
    }
    .btn {
        background: linear-gradient(135deg, #00d2ff 0%, #3a7bd5 100%);
        border: none;
        color: white;
        padding: 14px 38px;
        font-size: 18px;
        font-weight: bold;
        border-radius: 30px;
        cursor: pointer;
        letter-spacing: 1.5px;
        box-shadow: 0 0 25px rgba(0, 210, 255, 0.5);
        transition: all 0.2s ease;
    }
    .btn:hover { transform: scale(1.06); box-shadow: 0 0 35px rgba(0, 210, 255, 0.8); }
    .btn:active { transform: scale(0.96); }

    #hint {
        position: absolute;
        bottom: 14px;
        left: 50%;
        transform: translateX(-50%);
        color: rgba(160, 220, 255, 0.65);
        font-size: 12px;
        letter-spacing: 1px;
        pointer-events: none;
        text-align: center;
    }
</style>
</head>
<body>

<div id="hud">
    <div class="panel">
        <div class="stat-box">
            <div class="stat-label">Placar</div>
            <div class="stat-val" id="scoreVal">0</div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Recorde</div>
            <div class="stat-val" id="highScoreVal">0</div>
        </div>
    </div>
    <div class="panel">
        <div class="stat-box">
            <div class="stat-label">Velocidade</div>
            <div class="stat-val" id="speedVal">1.0x</div>
        </div>
        <div class="stat-box">
            <div class="stat-label">Tamanho</div>
            <div class="stat-val" id="lenVal">15</div>
        </div>
    </div>
</div>

<div id="powerup-badge"></div>

<div id="overlay">
    <h1>Fim de Jogo</h1>
    <p id="finalReason">Você colidiu com a própria cauda no vácuo espacial.</p>
    <p style="font-size: 22px; margin-bottom: 30px;">Placar Final: <strong id="finalScore" style="color:#00f0ff">0</strong></p>
    <button class="btn" onclick="resetGame()">REINICIAR MISSÃO</button>
</div>

<div id="hint">Mova o mouse ou deslize o dedo na tela para guiar a serpente cósmica</div>

<canvas id="gameCanvas"></canvas>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

let W, H;
function resize() {
    W = canvas.width = window.innerWidth;
    H = canvas.height = window.innerHeight;
}
window.addEventListener('resize', resize);
resize();

// --- ARMAZENAMENTO ---
let highScore = parseInt(localStorage.getItem('cosmic_snake_highscore') || '0', 10);
document.getElementById('highScoreVal').innerText = highScore;

// --- VARIÁVEIS DE MEMÓRIA / ESTADO ---
let gameState = 'PLAYING'; // PLAYING | GAMEOVER
let score = 0;
let baseSpeed = 2.6; // Velocidade inicial baixa
let currentSpeed = baseSpeed;
let speedMultiplier = 1.0;

// Power-ups
let activePowerup = null; // 'SLOW' | 'SHIELD'
let powerupTimer = 0;

// Entrada (Mouse / Touch)
let targetX = W / 2 + 120;
let targetY = H / 2;

function updateTarget(x, y) {
    targetX = x;
    targetY = y;
}
window.addEventListener('mousemove', e => updateTarget(e.clientX, e.clientY));
window.addEventListener('touchstart', e => {
    if (e.touches.length > 0) updateTarget(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });
window.addEventListener('touchmove', e => {
    if (e.touches.length > 0) updateTarget(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });

// Cobra (Segmentos em 3D simulado com iluminação esférica e onda de choque)
let snake = [];
let snakeAngle = 0;
let targetLength = 16;
let shockwaves = []; // Onda de brilho que percorre o corpo da cabeça até a cauda

// Parallax e Nebulosas
const stars = [];
for (let i = 0; i < 160; i++) {
    stars.push({
        x: Math.random() * 2000,
        y: Math.random() * 2000,
        size: Math.random() * 2.2 + 0.5,
        depth: Math.random() * 0.8 + 0.2,
        alpha: Math.random() * 0.7 + 0.3,
        twinkle: Math.random() * 0.03 + 0.01
    });
}
const nebulas = [
    { x: 0.25, y: 0.3, r: 380, color: 'rgba(138, 43, 226, 0.14)' },
    { x: 0.78, y: 0.65, r: 420, color: 'rgba(0, 140, 255, 0.13)' },
    { x: 0.55, y: 0.18, r: 320, color: 'rgba(255, 0, 150, 0.10)' }
];
let parallaxX = 0, parallaxY = 0;

// Itens Coletáveis, Partículas, Buracos Negros e Asteroides
let items = [];
let particles = [];
let blackHoles = [];
let asteroids = [];
let shieldFlash = 0; // Efeito de faísca no anel de contenção

function initEntities() {
    snake = [];
    const cx = W / 2, cy = H / 2;
    targetLength = 16;
    snakeAngle = 0;
    for (let i = 0; i < targetLength; i++) {
        snake.push({ x: cx - i * 7, y: cy });
    }
    targetX = cx + 150;
    targetY = cy;

    items = [];
    particles = [];
    shockwaves = [];
    asteroids = [];
    activePowerup = null;
    powerupTimer = 0;
    score = 0;
    currentSpeed = baseSpeed;
    speedMultiplier = 1.0;

    // Pares de Buracos Negros (Portais)
    blackHoles = [
        { x: W * 0.18, y: H * 0.25, r: 28, color: '#a855f7', pair: 1 },
        { x: W * 0.82, y: H * 0.75, r: 28, color: '#a855f7', pair: 0 }
    ];
    cooldownPortal = 0;

    for (let i = 0; i < 6; i++) spawnItem();
    updateHUD();
}

let cooldownPortal = 0;

function spawnItem() {
    const pad = 70;
    const x = pad + Math.random() * (W - pad * 2);
    const y = pad + Math.random() * (H - pad * 2);
    const rand = Math.random();

    if (rand < 0.62) {
        // Estrela / Fragmento de poeira cósmica (Comum = +1 pt)
        items.push({ x, y, type: 'STAR', r: 10, pts: 1, color: '#ffe066', angle: Math.random() * 6 });
    } else if (rand < 0.88) {
        // Planeta com anéis (Mais pontos = +3 pts)
        items.push({ x, y, type: 'PLANET', r: 15, pts: 3, color: '#38bdf8', ringColor: '#f472b6', angle: Math.random() * 6 });
    } else {
        // Cristal de energia / Núcleo de plasma (Especial = Bônus temporário +2 pts)
        const power = Math.random() < 0.5 ? 'SLOW' : 'SHIELD';
        items.push({
            x, y, type: 'CRYSTAL', power, r: 14, pts: 2,
            color: power === 'SLOW' ? '#00f5d4' : '#fbbf24', angle: 0
        });
    }
}

function spawnAsteroid() {
    if (asteroids.length >= 6) return;
    const edge = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const speed = 0.4 + Math.random() * 0.8;
    if (edge === 0) { x = -40; y = Math.random() * H; vx = speed; vy = (Math.random() - 0.5) * speed; }
    else if (edge === 1) { x = W + 40; y = Math.random() * H; vx = -speed; vy = (Math.random() - 0.5) * speed; }
    else if (edge === 2) { x = Math.random() * W; y = -40; vx = (Math.random() - 0.5) * speed; vy = speed; }
    else { x = Math.random() * W; y = H + 40; vx = (Math.random() - 0.5) * speed; vy = -speed; }

    asteroids.push({
        x, y, vx, vy,
        r: 16 + Math.random() * 14,
        rot: Math.random() * Math.PI * 2,
        vRot: (Math.random() - 0.5) * 0.03
    });
}

function createBurst(x, y, color, count = 16) {
    for (let i = 0; i < count; i++) {
        const ang = Math.random() * Math.PI * 2;
        const spd = Math.random() * 4 + 1;
        particles.push({
            x, y,
            vx: Math.cos(ang) * spd,
            vy: Math.sin(ang) * spd,
            life: 1.0,
            decay: 0.02 + Math.random() * 0.02,
            size: Math.random() * 3.5 + 1.5,
            color
        });
    }
}

function triggerGameOver(reason) {
    gameState = 'GAMEOVER';
    if (score > highScore) {
        highScore = score;
        localStorage.setItem('cosmic_snake_highscore', highScore);
        document.getElementById('highScoreVal').innerText = highScore;
    }
    document.getElementById('finalReason').innerText = reason;
    document.getElementById('finalScore').innerText = score;
    document.getElementById('overlay').style.display = 'flex';
}

window.resetGame = function() {
    document.getElementById('overlay').style.display = 'none';
    gameState = 'PLAYING';
    initEntities();
};

function updateHUD() {
    document.getElementById('scoreVal').innerText = score;
    document.getElementById('speedVal').innerText = speedMultiplier.toFixed(1) + 'x';
    document.getElementById('lenVal').innerText = targetLength;

    const badge = document.getElementById('powerup-badge');
    if (activePowerup) {
        badge.style.display = 'block';
        if (activePowerup === 'SLOW') {
            badge.style.background = 'rgba(0, 245, 212, 0.25)';
            badge.style.border = '1px solid #00f5d4';
            badge.innerText = `⏱️ CÂMERA LENTA: ${Math.ceil(powerupTimer / 60)}s`;
        } else {
            badge.style.background = 'rgba(251, 191, 36, 0.25)';
            badge.style.border = '1px solid #fbbf24';
            badge.innerText = `🛡️ INVENCIBILIDADE: ${Math.ceil(powerupTimer / 60)}s`;
        }
    } else {
        badge.style.display = 'none';
    }
}

// --- LOOP DE PROCESSAMENTO ---
function update() {
    if (gameState !== 'PLAYING') return;

    // Power-up timer
    if (activePowerup) {
        powerupTimer--;
        if (powerupTimer <= 0) activePowerup = null;
    }
    if (cooldownPortal > 0) cooldownPortal--;
    if (shieldFlash > 0) shieldFlash -= 0.04;

    const head = snake[0];
    const dx = targetX - head.x;
    const dy = targetY - head.y;
    const desiredAngle = Math.atan2(dy, dx);

    // Rotação suave
    let diff = desiredAngle - snakeAngle;
    while (diff < -Math.PI) diff += Math.PI * 2;
    while (diff > Math.PI) diff -= Math.PI * 2;
    snakeAngle += diff * 0.14;

    // Velocidade efetiva (considera câmera lenta)
    let effSpeed = currentSpeed;
    if (activePowerup === 'SLOW') effSpeed *= 0.55;

    let nx = head.x + Math.cos(snakeAngle) * effSpeed;
    let ny = head.y + Math.sin(snakeAngle) * effSpeed;

    // Anel de Contenção nas bordas (rebote suave + faísca)
    const margin = 18;
    if (nx < margin || nx > W - margin) {
        snakeAngle = Math.PI - snakeAngle;
        nx = Math.max(margin, Math.min(W - margin, nx));
        shieldFlash = 1.0;
        createBurst(nx, ny, '#00f0ff', 8);
    }
    if (ny < margin || ny > H - margin) {
        snakeAngle = -snakeAngle;
        ny = Math.max(margin, Math.min(H - margin, ny));
        shieldFlash = 1.0;
        createBurst(nx, ny, '#00f0ff', 8);
    }

    // Teleporte via Buracos Negros (Portais)
    if (cooldownPortal === 0) {
        for (let i = 0; i < blackHoles.length; i++) {
            const bh = blackHoles[i];
            if (Math.hypot(nx - bh.x, ny - bh.y) < bh.r + 6) {
                const dest = blackHoles[bh.pair];
                nx = dest.x + Math.cos(snakeAngle) * (dest.r + 22);
                ny = dest.y + Math.sin(snakeAngle) * (dest.r + 22);
                cooldownPortal = 45;
                createBurst(bh.x, bh.y, '#c084fc', 20);
                createBurst(dest.x, dest.y, '#c084fc', 20);
                break;
            }
        }
    }

    // Move Parallax
    parallaxX -= Math.cos(snakeAngle) * effSpeed * 0.35;
    parallaxY -= Math.sin(snakeAngle) * effSpeed * 0.35;

    // Atualiza cabeça e corpo mantendo espaçamento constante
    snake.unshift({ x: nx, y: ny });
    while (snake.length > targetLength) snake.pop();

    // Atualiza ondas de choque de crescimento
    for (let i = shockwaves.length - 1; i >= 0; i--) {
        shockwaves[i] += 0.9;
        if (shockwaves[i] > snake.length + 5) shockwaves.splice(i, 1);
    }

    // Colisão com a própria cauda (ignorando os 10 primeiros segmentos)
    if (activePowerup !== 'SHIELD' && snake.length > 22) {
        for (let i = 16; i < snake.length; i++) {
            const seg = snake[i];
            if (Math.hypot(nx - seg.x, ny - seg.y) < 10) {
                createBurst(nx, ny, '#ff3e6c', 30);
                triggerGameOver("Você colidiu com a própria cauda!");
                return;
            }
        }
    }

    // Coleta de Itens
    for (let i = items.length - 1; i >= 0; i--) {
        const it = items[i];
        it.angle += 0.03;
        if (Math.hypot(nx - it.x, ny - it.y) < it.r + 14) {
            score += it.pts;
            targetLength += it.pts * 3;
            currentSpeed = Math.min(7.5, baseSpeed + score * 0.06);
            speedMultiplier = currentSpeed / baseSpeed;

            // Onda de choque e partículas
            shockwaves.push(0);
            createBurst(it.x, it.y, it.color, 20);

            if (it.type === 'CRYSTAL') {
                activePowerup = it.power;
                powerupTimer = 360; // ~6 segundos
            }

            items.splice(i, 1);
            spawnItem();
            if (score >= 8 && Math.random() < 0.45) spawnAsteroid();
            updateHUD();
        }
    }

    // Atualiza Asteroides (Fases mais avançadas)
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const ast = asteroids[i];
        ast.x += ast.vx;
        ast.y += ast.vy;
        ast.rot += ast.vRot;

        if (ast.x < -80 || ast.x > W + 80 || ast.y < -80 || ast.y > H + 80) {
            asteroids.splice(i, 1);
            continue;
        }
        if (activePowerup !== 'SHIELD' && Math.hypot(nx - ast.x, ny - ast.y) < ast.r + 8) {
            createBurst(nx, ny, '#ff9e00', 35);
            triggerGameOver("Colisão fatal com um asteroide errante!");
            return;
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

    if (activePowerup) updateHUD();
}

// --- RENDERIZAÇÃO 3D REALISTA (SAÍDA) ---
function draw() {
    // 1. Fundo espacial profundo
    ctx.fillStyle = '#02030a';
    ctx.fillRect(0, 0, W, H);

    // 2. Nebulosas translúcidas
    nebulas.forEach(n => {
        const gx = (n.x * W + parallaxX * 0.15) % (W + 300);
        const gy = (n.y * H + parallaxY * 0.15) % (H + 300);
        const grad = ctx.createRadialGradient(gx, gy, 10, gx, gy, n.r);
        grad.addColorStop(0, n.color);
        grad.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, W, H);
    });

    // 3. Camadas de estrelas (Parallax)
    stars.forEach(s => {
        s.alpha += s.twinkle;
        if (s.alpha > 1 || s.alpha < 0.25) s.twinkle *= -1;
        const sx = ((s.x + parallaxX * s.depth) % W + W) % W;
        const sy = ((s.y + parallaxY * s.depth) % H + H) % H;
        ctx.fillStyle = `rgba(220, 240, 255, ${s.alpha})`;
        ctx.beginPath();
        ctx.arc(sx, sy, s.size, 0, Math.PI * 2);
        ctx.fill();
    });

    // 4. Grade Holográfica (Mapa estelar sutil)
    const gridSize = 60;
    const offX = ((parallaxX * 0.6) % gridSize + gridSize) % gridSize;
    const offY = ((parallaxY * 0.6) % gridSize + gridSize) % gridSize;
    ctx.strokeStyle = 'rgba(0, 240, 255, 0.055)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = offX; x < W; x += gridSize) {
        ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let y = offY; y < H; y += gridSize) {
        ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();

    // 5. Anel de Contenção (Campo de força nas bordas)
    ctx.strokeStyle = `rgba(0, 240, 255, ${0.3 + shieldFlash * 0.7})`;
    ctx.lineWidth = 3 + shieldFlash * 4;
    ctx.strokeRect(4, 4, W - 8, H - 8);

    // 6. Buracos Negros (Portais)
    blackHoles.forEach(bh => {
        const g = ctx.createRadialGradient(bh.x, bh.y, 6, bh.x, bh.y, bh.r * 1.9);
        g.addColorStop(0, '#000000');
        g.addColorStop(0.4, '#4c1d95');
        g.addColorStop(0.65, '#c084fc');
        g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(bh.x, bh.y, bh.r * 1.9, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#000';
        ctx.beginPath();
        ctx.arc(bh.x, bh.y, bh.r * 0.55, 0, Math.PI * 2);
        ctx.fill();
    });

    // 7. Coletáveis em 3D simulado
    items.forEach(it => {
        ctx.save();
        ctx.translate(it.x, it.y);
        if (it.type === 'STAR') {
            ctx.rotate(it.angle);
            const grad = ctx.createRadialGradient(0, 0, 1, 0, 0, it.r * 1.5);
            grad.addColorStop(0, '#ffffff');
            grad.addColorStop(0.4, it.color);
            grad.addColorStop(1, 'rgba(255, 224, 102, 0)');
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(0, 0, it.r * 1.5, 0, Math.PI * 2);
            ctx.fill();
        } else if (it.type === 'PLANET') {
            // Anel
            ctx.strokeStyle = it.ringColor;
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.ellipse(0, 0, it.r * 1.65, it.r * 0.45, Math.PI / 6, 0, Math.PI * 2);
            ctx.stroke();
            // Esfera 3D com iluminação
            const grad = ctx.createRadialGradient(-it.r * 0.3, -it.r * 0.3, 2, 0, 0, it.r);
            grad.addColorStop(0, '#e0f2fe');
            grad.addColorStop(0.5, it.color);
            grad.addColorStop(1, '#0c4a6e');
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(0, 0, it.r, 0, Math.PI * 2);
            ctx.fill();
        } else if (it.type === 'CRYSTAL') {
            ctx.rotate(it.angle * 1.5);
            ctx.shadowColor = it.color;
            ctx.shadowBlur = 18;
            ctx.fillStyle = it.color;
            ctx.beginPath();
            ctx.moveTo(0, -it.r);
            ctx.lineTo(it.r * 0.75, 0);
            ctx.lineTo(0, it.r);
            ctx.lineTo(-it.r * 0.75, 0);
            ctx.closePath();
            ctx.fill();
            ctx.shadowBlur = 0;
        }
        ctx.restore();
    });

    // 8. Asteroides (Sombreamento 3D rochoso)
    asteroids.forEach(ast => {
        ctx.save();
        ctx.translate(ast.x, ast.y);
        ctx.rotate(ast.rot);
        const grad = ctx.createRadialGradient(-ast.r * 0.3, -ast.r * 0.3, 2, 0, 0, ast.r);
        grad.addColorStop(0, '#94a3b8');
        grad.addColorStop(0.6, '#475569');
        grad.addColorStop(1, '#0f172a');
        ctx.fillStyle = grad;
        ctx.beginPath();
        for (let i = 0; i < 7; i++) {
            const a = (i / 7) * Math.PI * 2;
            const rad = ast.r * (0.85 + Math.sin(i * 3) * 0.15);
            if (i === 0) ctx.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
            else ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();
    });

    // 9. Serpente Cósmica 3D (Da cauda para a cabeça)
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const ratio = 1 - i / snake.length;
        let radius = 5 + ratio * 10;

        // Verifica se onda de choque está passando por este segmento
        let pulse = false;
        for (let sw of shockwaves) {
            if (Math.abs(i - sw) < 2.2) { pulse = true; radius += 3.5; break; }
        }

        const grad = ctx.createRadialGradient(seg.x - radius * 0.3, seg.y - radius * 0.3, 1, seg.x, seg.y, radius);
        if (activePowerup === 'SHIELD') {
            grad.addColorStop(0, '#fef08a');
            grad.addColorStop(0.5, '#f59e0b');
            grad.addColorStop(1, '#78350f');
        } else if (pulse) {
            grad.addColorStop(0, '#ffffff');
            grad.addColorStop(0.5, '#38bdf8');
            grad.addColorStop(1, '#0284c7');
        } else {
            grad.addColorStop(0, '#a5f3fc');
            grad.addColorStop(0.45, i === 0 ? '#00f0ff' : '#0284c7');
            grad.addColorStop(1, '#0f172a');
        }

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();

        // Olhos brilhantes na cabeça
        if (i === 0) {
            const ex1 = seg.x + Math.cos(snakeAngle - 0.55) * 8;
            const ey1 = seg.y + Math.sin(snakeAngle - 0.55) * 8;
            const ex2 = seg.x + Math.cos(snakeAngle + 0.55) * 8;
            const ey2 = seg.y + Math.sin(snakeAngle + 0.55) * 8;
            ctx.fillStyle = '#ffffff';
            ctx.beginPath(); ctx.arc(ex1, ey1, 2.8, 0, Math.PI * 2); ctx.fill();
            ctx.beginPath(); ctx.arc(ex2, ey2, 2.8, 0, Math.PI * 2); ctx.fill();
        }
    }

    // 10. Partículas
    particles.forEach(p => {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
    });
    ctx.globalAlpha = 1.0;
}

function loop() {
    update();
    draw();
    requestAnimationFrame(loop);
}

initEntities();
loop();
</script>
</body>
</html>
"""

# Renderiza o jogo ocupando a tela inteira
components.html(game_html, height=760, scrolling=False)
