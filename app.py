# app.py
# Jogo: Cosmic Snake Labirinto 3D (Edição Realista)
# Arquitetura: Streamlit (Container/UI) + Motor Gráfico HTML5 Canvas 3D/Parallax (60 FPS, Mouse/Touch)
# Como executar localmente: pip install streamlit && streamlit run app.py

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Cosmic Snake 3D - Labirinto do Universo",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        .block-container {
            padding-top: 0.4rem;
            padding-bottom: 0rem;
            padding-left: 0.8rem;
            padding-right: 0.8rem;
            max-width: 100%;
        }
        header, footer, #MainMenu { visibility: hidden; }
        body, .stApp { background-color: #010206; color: #e0f7fa; }
    </style>
""", unsafe_allow_html=True)

game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body, html {
        width: 100%; height: 100%;
        background-color: #010206;
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        color: #fff;
    }
    #game-container {
        position: relative;
        width: 100vw;
        height: 93vh;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    canvas {
        display: block;
        border-radius: 14px;
        box-shadow: 0 0 50px rgba(0, 229, 255, 0.16), inset 0 0 30px rgba(0, 0, 0, 0.9);
        touch-action: none;
        cursor: crosshair;
    }
    #hud {
        position: absolute;
        top: 16px;
        left: 22px;
        right: 22px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(4, 10, 24, 0.72);
        border: 1px solid rgba(0, 229, 255, 0.32);
        backdrop-filter: blur(10px);
        padding: 10px 18px;
        border-radius: 12px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .score-label { font-size: 0.72rem; color: #80deea; text-transform: uppercase; letter-spacing: 1.2px; }
    .score-value { font-size: 1.45rem; font-weight: 700; color: #fff; text-shadow: 0 0 12px rgba(0, 229, 255, 0.7); }
    #powerup-badge {
        display: none;
        background: rgba(170, 0, 255, 0.25);
        border: 1px solid rgba(234, 128, 252, 0.7);
        color: #fce4ec;
        padding: 7px 16px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        text-shadow: 0 0 10px #d500f9;
        animation: pulse 1s infinite alternate;
    }
    @keyframes pulse { from { opacity: 0.72; transform: scale(0.99); } to { opacity: 1; transform: scale(1.02); } }

    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 12, 0.84);
        backdrop-filter: blur(8px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        text-align: center;
        border-radius: 14px;
        padding: 20px;
    }
    #overlay h1 {
        font-size: 3.1rem;
        background: linear-gradient(90deg, #40c4ff, #e040fb, #ffd740);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 12px;
        letter-spacing: 2px;
    }
    #overlay p {
        color: #cfd8dc;
        font-size: 1.04rem;
        max-width: 500px;
        margin-bottom: 24px;
        line-height: 1.55;
    }
    .legend {
        display: flex;
        gap: 18px;
        margin-bottom: 28px;
        font-size: 0.85rem;
        color: #eceff1;
        flex-wrap: wrap;
        justify-content: center;
    }
    .legend-item { display: flex; align-items: center; gap: 7px; background: rgba(255,255,255,0.04); padding: 6px 12px; border-radius: 16px; }
    .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }

    button {
        background: linear-gradient(135deg, #00b0ff, #7c4dff);
        color: white;
        border: none;
        padding: 14px 42px;
        font-size: 1.12rem;
        font-weight: 700;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(0, 176, 255, 0.45);
        letter-spacing: 1px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        text-transform: uppercase;
    }
    button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 38px rgba(124, 77, 255, 0.8);
    }
</style>
</head>
<body>

<div id="game-container">
    <div id="hud">
        <div class="hud-box">
            <div>
                <div class="score-label">Placar</div>
                <div class="score-value" id="score">0</div>
            </div>
            <div style="border-left: 1px solid rgba(255,255,255,0.14); padding-left: 16px;">
                <div class="score-label">Recorde</div>
                <div class="score-value" id="highscore" style="color: #ffd740;">0</div>
            </div>
        </div>
        <div id="powerup-badge">⚡ Bônus Ativo</div>
        <div class="hud-box">
            <div>
                <div class="score-label">Fase</div>
                <div class="score-value" id="level" style="color: #ea80fc;">1</div>
            </div>
        </div>
    </div>

    <div id="overlay">
        <h1 id="overlay-title">COSMIC SNAKE 3D</h1>
        <p id="overlay-desc">
            Guie a serpente estelar com o <b>mouse</b> ou <b>toque na tela</b>.<br>
            Colete estrelas, planetas com anéis e cristais de plasma, use os buracos negros como portais e desvie dos asteroides.
        </p>
        <div class="legend">
            <div class="legend-item"><span class="dot" style="background:radial-gradient(circle at 30% 30%, #fff, #00e5ff);"></span> Estrela (+1)</div>
            <div class="legend-item"><span class="dot" style="background:radial-gradient(circle at 30% 30%, #ffe0b2, #ff6d00);"></span> Planeta (+3)</div>
            <div class="legend-item"><span class="dot" style="background:radial-gradient(circle at 30% 30%, #fff, #d500f9);"></span> Plasma (+2 / Bônus)</div>
            <div class="legend-item"><span class="dot" style="background:#000; border:2px solid #40c4ff;"></span> Buraco Negro</div>
        </div>
        <button id="start-btn">Iniciar Missão</button>
    </div>

    <canvas id="gameCanvas"></canvas>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const highscoreEl = document.getElementById('highscore');
const levelEl = document.getElementById('level');
const powerupBadge = document.getElementById('powerup-badge');
const overlay = document.getElementById('overlay');
const overlayTitle = document.getElementById('overlay-title');
const overlayDesc = document.getElementById('overlay-desc');
const startBtn = document.getElementById('start-btn');

let highScore = parseInt(localStorage.getItem('cosmicSnakeHighScore')) || 0;
highscoreEl.innerText = highScore;

let width, height;
function resize() {
    width = Math.min(window.innerWidth - 16, 1440);
    height = Math.min(window.innerHeight * 0.91, 840);
    canvas.width = width;
    canvas.height = height;
}
window.addEventListener('resize', resize);
resize();

let gameState = 'MENU';
let score = 0;
let level = 1;
let lastTime = 0;
let pulseWave = -1;

let activeEffect = null;
let effectTimer = 0;

let snake = [];
let snakeLength = 155;
let headPos = { x: 0, y: 0 };
let targetPos = { x: 0, y: 0 };
let currentAngle = 0;
let baseSpeed = 160;
let speed = 160;
const snakeRadius = 12;
let portalCooldown = 0;

const stars = [];
const nebulae = [];
const particles = [];
let collectibles = [];
let portals = [];
let asteroids = [];
let borderGlow = 0;

function initUniverse() {
    stars.length = 0;
    for (let i = 0; i < 240; i++) {
        const z = Math.random() * 2.4 + 0.4;
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            z,
            size: Math.random() * 2.1 + 0.35,
            alpha: Math.random() * 0.85 + 0.15,
            twinkle: Math.random() * Math.PI * 2,
            hue: Math.random() > 0.75 ? (Math.random() > 0.5 ? '180, 245, 255' : '255, 215, 140') : '255, 255, 255'
        });
    }

    nebulae.length = 0;
    const blobs = [
        { x: 0.22, y: 0.30, r: 280, c: 'rgba(106, 27, 154, 0.16)' },
        { x: 0.30, y: 0.38, r: 210, c: 'rgba(0, 176, 255, 0.12)' },
        { x: 0.76, y: 0.68, r: 300, c: 'rgba(198, 40, 142, 0.14)' },
        { x: 0.68, y: 0.60, r: 220, c: 'rgba(41, 98, 255, 0.13)' },
        { x: 0.52, y: 0.20, r: 240, c: 'rgba(0, 150, 136, 0.10)' }
    ];
    for (let b of blobs) {
        nebulae.push({ x: width * b.x, y: height * b.y, radius: b.r, color: b.c });
    }
}

function initPortals() {
    portals = [
        { x: width * 0.22, y: height * 0.30, r: 30, primary: '#40c4ff', secondary: '#7c4dff' },
        { x: width * 0.78, y: height * 0.70, r: 30, primary: '#ff4081', secondary: '#ffab40' }
    ];
}

function spawnCollectible() {
    const rand = Math.random();
    let type = 'STAR';
    let points = 1;
    let r = 10;

    if (rand > 0.84) {
        type = 'CRYSTAL';
        points = 2;
        r = 13;
    } else if (rand > 0.58) {
        type = 'PLANET';
        points = 3;
        r = 16;
    }

    let x, y, valid, attempts = 0;
    do {
        valid = true;
        x = Math.random() * (width - 110) + 55;
        y = Math.random() * (height - 110) + 55;
        for (let p of portals) {
            if (Math.hypot(x - p.x, y - p.y) < 85) valid = false;
        }
        attempts++;
    } while (!valid && attempts < 25);

    const palette = [
        { light: '#ffe0b2', mid: '#ff8f00', dark: '#3e1a00', ring: 'rgba(255, 224, 178, 0.75)' },
        { light: '#b3e5fc', mid: '#0288d1', dark: '#002138', ring: 'rgba(179, 229, 252, 0.7)' },
        { light: '#f8bbd0', mid: '#c2185b', dark: '#380018', ring: 'rgba(248, 187, 208, 0.7)' }
    ];

    collectibles.push({
        x, y, r, type, points,
        angle: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 2.2,
        pal: palette[Math.floor(Math.random() * palette.length)]
    });
}

function spawnAsteroid() {
    const edge = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const spd = 28 + Math.random() * 34;
    if (edge === 0) { x = -35; y = Math.random() * height; vx = spd; vy = (Math.random() - 0.5) * 28; }
    else if (edge === 1) { x = width + 35; y = Math.random() * height; vx = -spd; vy = (Math.random() - 0.5) * 28; }
    else if (edge === 2) { x = Math.random() * width; y = -35; vx = (Math.random() - 0.5) * 28; vy = spd; }
    else { x = Math.random() * width; y = height + 35; vx = (Math.random() - 0.5) * 28; vy = -spd; }

    const r = Math.random() * 14 + 15;
    const craters = Array.from({ length: 4 }, () => ({
        ang: Math.random() * Math.PI * 2,
        dist: Math.random() * r * 0.45,
        cr: Math.random() * 3.5 + 2
    }));

    asteroids.push({
        x, y, vx, vy, r,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 1.4,
        vertices: Array.from({ length: 10 }, () => 0.78 + Math.random() * 0.36),
        craters
    });
}

function createParticles(x, y, color, count = 20) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const spd = Math.random() * 150 + 35;
        particles.push({
            x, y,
            vx: Math.cos(angle) * spd,
            vy: Math.sin(angle) * spd,
            life: 1.0,
            color,
            size: Math.random() * 3.4 + 1.2
        });
    }
}

function resetGame() {
    score = 0;
    level = 1;
    scoreEl.innerText = score;
    levelEl.innerText = level;
    activeEffect = null;
    effectTimer = 0;
    powerupBadge.style.display = 'none';

    headPos = { x: width / 2, y: height / 2 };
    targetPos = { x: width / 2 + 120, y: height / 2 };
    currentAngle = 0;
    baseSpeed = 160;
    speed = 160;
    snakeLength = 155;
    snake = [];
    for (let i = 0; i < 32; i++) {
        snake.push({ x: headPos.x - i * 5, y: headPos.y });
    }
    collectibles = [];
    asteroids = [];
    particles.length = 0;
    portalCooldown = 0;
    pulseWave = -1;

    initUniverse();
    initPortals();
    for (let i = 0; i < 4; i++) spawnCollectible();

    gameState = 'PLAYING';
    overlay.style.display = 'none';
    lastTime = performance.now();
    requestAnimationFrame(gameLoop);
}

function updateTarget(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    targetPos.x = clientX - rect.left;
    targetPos.y = clientY - rect.top;
}

canvas.addEventListener('mousemove', (e) => {
    if (gameState === 'PLAYING') updateTarget(e.clientX, e.clientY);
});

canvas.addEventListener('touchmove', (e) => {
    e.preventDefault();
    if (gameState === 'PLAYING' && e.touches.length > 0) {
        updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: false });

canvas.addEventListener('touchstart', (e) => {
    if (gameState === 'PLAYING' && e.touches.length > 0) {
        updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: false });

startBtn.addEventListener('click', resetGame);

function triggerGameOver(reason) {
    gameState = 'GAMEOVER';
    if (score > highScore) {
        highScore = score;
        localStorage.setItem('cosmicSnakeHighScore', highScore);
        highscoreEl.innerText = highScore;
    }
    overlayTitle.innerText = 'FIM DE JOGO';
    overlayDesc.innerHTML = `${reason}<br><br><b style="color:#40c4ff; font-size:1.35rem;">Pontuação Final: ${score}</b>`;
    startBtn.innerText = 'Reiniciar Missão';
    overlay.style.display = 'flex';
}

function gameLoop(now) {
    if (gameState !== 'PLAYING') return;
    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    update(dt);
    render(now);

    requestAnimationFrame(gameLoop);
}

function update(dt) {
    if (activeEffect) {
        effectTimer -= dt;
        if (effectTimer <= 0) {
            activeEffect = null;
            powerupBadge.style.display = 'none';
        }
    }

    const dx = targetPos.x - headPos.x;
    const dy = targetPos.y - headPos.y;
    const desiredAngle = Math.atan2(dy, dx);
    let diff = desiredAngle - currentAngle;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    currentAngle += diff * Math.min(dt * 8.5, 1);

    speed = (activeEffect === 'SLOW') ? baseSpeed * 0.55 : baseSpeed;
    headPos.x += Math.cos(currentAngle) * speed * dt;
    headPos.y += Math.sin(currentAngle) * speed * dt;

    // Anel de Contenção (Campo de Força)
    const margin = 16;
    let nearWall = false;
    if (headPos.x < margin) { headPos.x = margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.x > width - margin) { headPos.x = width - margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.y < margin) { headPos.y = margin; currentAngle = -currentAngle; nearWall = true; }
    if (headPos.y > height - margin) { headPos.y = height - margin; currentAngle = -currentAngle; nearWall = true; }
    if (nearWall) {
        borderGlow = 1.0;
        createParticles(headPos.x, headPos.y, '#40c4ff', 8);
    }
    borderGlow = Math.max(0, borderGlow - dt * 2.4);

    // Corpo da cobra
    snake.unshift({ x: headPos.x, y: headPos.y });
    let totalDist = 0;
    for (let i = 0; i < snake.length - 1; i++) {
        totalDist += Math.hypot(snake[i].x - snake[i+1].x, snake[i].y - snake[i+1].y);
        if (totalDist > snakeLength) {
            snake.splice(i + 1);
            break;
        }
    }

    // Portais (Buracos Negros)
    if (portalCooldown > 0) portalCooldown -= dt;
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(headPos.x - p.x, headPos.y - p.y) < p.r) {
                const dest = portals[(i + 1) % portals.length];
                headPos.x = dest.x + Math.cos(currentAngle) * (dest.r + 14);
                headPos.y = dest.y + Math.sin(currentAngle) * (dest.r + 14);
                portalCooldown = 1.2;
                createParticles(p.x, p.y, p.primary, 24);
                createParticles(dest.x, dest.y, dest.primary, 24);
                break;
            }
        }
    }

    // Colisão com ela mesma
    if (activeEffect !== 'INVINCIBLE' && snake.length > 26) {
        for (let i = 24; i < snake.length; i++) {
            if (Math.hypot(snake[i].x - snake[i-1].x, snake[i].y - snake[i-1].y) > 80) continue;
            if (Math.hypot(headPos.x - snake[i].x, headPos.y - snake[i].y) < snakeRadius * 1.12) {
                createParticles(headPos.x, headPos.y, '#ff1744', 32);
                triggerGameOver('Você colidiu com seu próprio rastro estelar!');
                return;
            }
        }
    }

    // Coleta
    for (let i = collectibles.length - 1; i >= 0; i--) {
        const c = collectibles[i];
        c.angle += c.rotSpeed * dt;
        if (Math.hypot(headPos.x - c.x, headPos.y - c.y) < snakeRadius + c.r + 4) {
            score += c.points;
            scoreEl.innerText = score;
            snakeLength += c.points * 18;
            baseSpeed = Math.min(340, baseSpeed + 3.5);
            pulseWave = 0;

            if (c.type === 'CRYSTAL') {
                const isSlow = Math.random() > 0.5;
                activeEffect = isSlow ? 'SLOW' : 'INVINCIBLE';
                effectTimer = 6.0;
                powerupBadge.innerText = isSlow ? '⏳ Câmera Lenta Ativa' : '🛡️ Invencibilidade Ativa';
                powerupBadge.style.display = 'block';
                createParticles(c.x, c.y, '#ea80fc', 26);
            } else if (c.type === 'PLANET') {
                createParticles(c.x, c.y, c.pal.mid, 24);
            } else {
                createParticles(c.x, c.y, '#40c4ff', 16);
            }

            collectibles.splice(i, 1);
            spawnCollectible();

            const newLevel = Math.floor(score / 10) + 1;
            if (newLevel > level) {
                level = newLevel;
                levelEl.innerText = level;
                if (level >= 2) spawnAsteroid();
            }
        }
    }

    // Asteroides
    if (level >= 2 && asteroids.length < Math.min(level, 6) && Math.random() < dt * 0.4) {
        spawnAsteroid();
    }
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const a = asteroids[i];
        a.x += a.vx * dt;
        a.y += a.vy * dt;
        a.rot += a.rotSpeed * dt;
        if (a.x < -70 || a.x > width + 70 || a.y < -70 || a.y > height + 70) {
            asteroids.splice(i, 1);
            continue;
        }
        if (activeEffect !== 'INVINCIBLE' && Math.hypot(headPos.x - a.x, headPos.y - a.y) < snakeRadius + a.r - 3) {
            createParticles(headPos.x, headPos.y, '#ff6d00', 34);
            triggerGameOver('Colisão direta com um asteroide!');
            return;
        }
    }

    if (pulseWave >= 0) {
        pulseWave += dt * 4.2;
        if (pulseWave > 1.2) pulseWave = -1;
    }

    const moveX = Math.cos(currentAngle) * speed * dt;
    const moveY = Math.sin(currentAngle) * speed * dt;
    for (let s of stars) {
        s.x -= moveX * 0.085 * s.z;
        s.y -= moveY * 0.085 * s.z;
        if (s.x < 0) s.x += width;
        if (s.x > width) s.x -= width;
        if (s.y < 0) s.y += height;
        if (s.y > height) s.y -= height;
    }

    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.life -= dt * 1.75;
        if (p.life <= 0) particles.splice(i, 1);
    }
}

function render(now) {
    const bgGrad = ctx.createRadialGradient(width * 0.5, height * 0.45, 40, width * 0.5, height * 0.5, width * 0.85);
    bgGrad.addColorStop(0, '#090e24');
    bgGrad.addColorStop(0.55, '#040611');
    bgGrad.addColorStop(1, '#010105');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, width, height);

    // Nebulosas multicamadas
    for (let n of nebulae) {
        const grad = ctx.createRadialGradient(n.x, n.y, 12, n.x, n.y, n.radius);
        grad.addColorStop(0, n.color);
        grad.addColorStop(0.6, n.color.replace(/0\.\d+\)/, '0.04)'));
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Grade holográfica sutil
    ctx.strokeStyle = 'rgba(64, 196, 255, 0.04)';
    ctx.lineWidth = 1;
    const gridSize = 64;
    for (let x = 0; x < width; x += gridSize) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke();
    }
    for (let y = 0; y < height; y += gridSize) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
    }

    // Estrelas em parallax
    for (let s of stars) {
        const twinkle = 0.65 + 0.35 * Math.sin(now * 0.003 + s.twinkle);
        ctx.fillStyle = `rgba(${s.hue}, ${s.alpha * twinkle})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2);
        ctx.fill();
    }

    // Campo de força nas bordas
    ctx.strokeStyle = borderGlow > 0.05
        ? `rgba(64, 196, 255, ${0.35 + borderGlow * 0.65})`
        : 'rgba(64, 196, 255, 0.22)';
    ctx.lineWidth = 3 + borderGlow * 5;
    ctx.strokeRect(2, 2, width - 4, height - 4);

    // Buracos Negros (Lente gravitacional + Disco de acreção + Horizonte de eventos)
    for (let p of portals) {
        const aura = ctx.createRadialGradient(p.x, p.y, p.r * 0.5, p.x, p.y, p.r * 2.1);
        aura.addColorStop(0, 'rgba(0,0,0,0)');
        aura.addColorStop(0.55, p.primary + '33');
        aura.addColorStop(0.75, p.secondary + '55');
        aura.addColorStop(1, 'transparent');
        ctx.fillStyle = aura;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 2.1, 0, Math.PI * 2); ctx.fill();

        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(now * 0.0022);
        ctx.strokeStyle = p.primary;
        ctx.lineWidth = 2.5;
        ctx.setLineDash([14, 9]);
        ctx.beginPath(); ctx.arc(0, 0, p.r * 1.15, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();

        const core = ctx.createRadialGradient(p.x - 3, p.y - 3, 2, p.x, p.y, p.r * 0.85);
        core.addColorStop(0, '#000000');
        core.addColorStop(0.78, '#05050a');
        core.addColorStop(1, p.primary);
        ctx.fillStyle = core;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r * 0.85, 0, Math.PI * 2); ctx.fill();
    }

    // Coletáveis 3D realistas
    for (let c of collectibles) {
        ctx.save();
        ctx.translate(c.x, c.y);
        if (c.type === 'STAR') {
            const g = ctx.createRadialGradient(-2, -2, 1, 0, 0, c.r * 1.6);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.35, '#80d8ff');
            g.addColorStop(0.75, 'rgba(0, 176, 255, 0.25)');
            g.addColorStop(1, 'transparent');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 1.6, 0, Math.PI * 2); ctx.fill();
        } else if (c.type === 'PLANET') {
            ctx.rotate(-0.35);
            // Anel posterior
            ctx.strokeStyle = c.pal.ring;
            ctx.lineWidth = 3.2;
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.45, 0, Math.PI, Math.PI * 2);
            ctx.stroke();

            // Esfera com iluminação e sombra
            const g = ctx.createRadialGradient(-c.r * 0.35, -c.r * 0.35, c.r * 0.1, 0, 0, c.r);
            g.addColorStop(0, c.pal.light);
            g.addColorStop(0.55, c.pal.mid);
            g.addColorStop(1, c.pal.dark);
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 0.92, 0, Math.PI * 2); ctx.fill();

            // Anel frontal sobreposto
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.45, 0, 0, Math.PI);
            ctx.stroke();
        } else if (c.type === 'CRYSTAL') {
            ctx.rotate(c.angle);
            const g = ctx.createRadialGradient(-2, -2, 1, 0, 0, c.r * 1.4);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.45, '#ea80fc');
            g.addColorStop(1, '#6a1b9a');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.moveTo(0, -c.r * 1.25);
            ctx.lineTo(c.r * 0.8, 0);
            ctx.lineTo(0, c.r * 1.25);
            ctx.lineTo(-c.r * 0.8, 0);
            ctx.closePath();
            ctx.fill();
        }
        ctx.restore();
    }

    // Asteroides rochosos com crateras
    for (let a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        const g = ctx.createRadialGradient(-a.r * 0.35, -a.r * 0.35, 2, 0, 0, a.r * 1.1);
        g.addColorStop(0, '#b0bec5');
        g.addColorStop(0.55, '#546e7a');
        g.addColorStop(1, '#1c242b');
        ctx.fillStyle = g;
        ctx.strokeStyle = '#37474f';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let i = 0; i < a.vertices.length; i++) {
            const ang = (i / a.vertices.length) * Math.PI * 2;
            const rad = a.r * a.vertices[i];
            if (i === 0) ctx.moveTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
            else ctx.lineTo(Math.cos(ang) * rad, Math.sin(ang) * rad);
        }
        ctx.closePath();
        ctx.fill();
        ctx.stroke();

        // Crateras
        ctx.fillStyle = 'rgba(15, 22, 28, 0.55)';
        for (let cr of a.craters) {
            ctx.beginPath();
            ctx.arc(Math.cos(cr.ang) * cr.dist, Math.sin(cr.ang) * cr.dist, cr.cr, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }

    // Serpente 3D com sombreamento especular e onda de choque
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const t = i / snake.length;
        const radius = snakeRadius * (1 - t * 0.52);

        const isPulse = pulseWave >= 0 && Math.abs(t - pulseWave) < 0.085;
        let highlight = activeEffect === 'INVINCIBLE' ? '#fff59d' : (isPulse ? '#ffffff' : '#b3e5fc');
        let mid = activeEffect === 'INVINCIBLE' ? '#fbc02d' : (isPulse ? '#80d8ff' : '#00b0ff');
        let shadow = activeEffect === 'INVINCIBLE' ? '#4e342e' : '#00243d';

        const g = ctx.createRadialGradient(seg.x - radius * 0.35, seg.y - radius * 0.35, radius * 0.1, seg.x, seg.y, radius);
        g.addColorStop(0, highlight);
        g.addColorStop(0.55, mid);
        g.addColorStop(1, shadow);

        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Olhos
    if (snake.length > 0) {
        const h = snake[0];
        const ex1 = h.x + Math.cos(currentAngle + 0.52) * 6.5;
        const ey1 = h.y + Math.sin(currentAngle + 0.52) * 6.5;
        const ex2 = h.x + Math.cos(currentAngle - 0.52) * 6.5;
        const ey2 = h.y + Math.sin(currentAngle - 0.52) * 6.5;
        ctx.fillStyle = '#ffffff';
        ctx.beginPath(); ctx.arc(ex1, ey1, 2.8, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(ex2, ey2, 2.8, 0, Math.PI * 2); ctx.fill();
    }

    // Partículas
    for (let p of particles) {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
    }
    ctx.globalAlpha = 1.0;
}
</script>
</body>
</html>
"""

components.html(game_html, height=860, scrolling=False)
