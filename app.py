# app.py
# Jogo: Cosmic Snake Labirinto 3D (Edição Visual Aprimorada)
# Arquivo único para hospedar no GitHub e executar com: streamlit run app.py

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
        body, .stApp { background-color: #020308; color: #e0f7fa; }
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
        background: radial-gradient(circle at center, #060b1c 0%, #010206 100%);
        overflow: hidden;
        font-family: 'Segoe UI', Inter, Roboto, Helvetica, Arial, sans-serif;
        color: #fff;
    }
    #game-container {
        position: relative;
        width: 100vw;
        height: 94vh;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    canvas {
        display: block;
        border-radius: 16px;
        box-shadow:
            0 0 0 1px rgba(0, 229, 255, 0.22),
            0 20px 60px rgba(0, 0, 0, 0.85),
            0 0 50px rgba(124, 77, 255, 0.14);
        touch-action: none;
        cursor: none;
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
        gap: 12px;
    }
    .hud-box {
        background: linear-gradient(145deg, rgba(10, 20, 44, 0.78), rgba(4, 9, 22, 0.68));
        border: 1px solid rgba(0, 229, 255, 0.28);
        backdrop-filter: blur(12px);
        padding: 9px 18px;
        border-radius: 12px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .score-label {
        font-size: 0.68rem;
        color: #80deea;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    .score-value {
        font-size: 1.45rem;
        font-weight: 800;
        color: #ffffff;
        text-shadow: 0 0 14px rgba(0, 229, 255, 0.65);
        line-height: 1.1;
    }
    #powerup-panel {
        display: none;
        flex-direction: column;
        align-items: center;
        gap: 5px;
        background: rgba(24, 8, 46, 0.82);
        border: 1px solid rgba(234, 128, 252, 0.55);
        backdrop-filter: blur(10px);
        padding: 8px 16px;
        border-radius: 14px;
        box-shadow: 0 0 24px rgba(213, 0, 249, 0.35);
    }
    #powerup-text {
        font-size: 0.82rem;
        font-weight: 700;
        letter-spacing: 0.6px;
        color: #f8e5ff;
    }
    .powerup-track {
        width: 140px;
        height: 5px;
        background: rgba(255, 255, 255, 0.14);
        border-radius: 999px;
        overflow: hidden;
    }
    #powerup-fill {
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, #00e5ff, #ea80fc);
        transition: width 0.08s linear;
    }

    #overlay {
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at center, rgba(6, 12, 28, 0.84) 0%, rgba(2, 4, 11, 0.92) 100%);
        backdrop-filter: blur(10px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        text-align: center;
        border-radius: 16px;
        padding: 24px;
    }
    #overlay h1 {
        font-size: clamp(2.1rem, 4.5vw, 3.3rem);
        font-weight: 900;
        background: linear-gradient(110deg, #40c4ff 0%, #ea80fc 52%, #ffd740 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 12px;
        letter-spacing: 2.5px;
        filter: drop-shadow(0 0 22px rgba(64, 196, 255, 0.25));
    }
    #overlay p {
        color: #b8c7d9;
        font-size: 1.02rem;
        max-width: 520px;
        margin-bottom: 24px;
        line-height: 1.55;
    }
    .legend {
        display: flex;
        gap: 12px 18px;
        margin-bottom: 28px;
        font-size: 0.84rem;
        color: #e1ecf7;
        flex-wrap: wrap;
        justify-content: center;
        max-width: 640px;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 8px;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.09);
        padding: 6px 12px;
        border-radius: 999px;
    }
    .dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }

    button {
        background: linear-gradient(135deg, #00b0ff 0%, #651fff 60%, #d500f9 100%);
        color: #fff;
        border: 1px solid rgba(255, 255, 255, 0.25);
        padding: 14px 42px;
        font-size: 1.08rem;
        font-weight: 800;
        border-radius: 999px;
        cursor: pointer;
        box-shadow: 0 0 28px rgba(0, 176, 255, 0.45), 0 10px 25px rgba(0, 0, 0, 0.5);
        letter-spacing: 1.4px;
        transition: transform 0.16s ease, box-shadow 0.16s ease, filter 0.16s ease;
        text-transform: uppercase;
    }
    button:hover {
        transform: translateY(-2px) scale(1.04);
        box-shadow: 0 0 38px rgba(213, 0, 249, 0.65), 0 12px 28px rgba(0, 0, 0, 0.6);
        filter: brightness(1.08);
    }
    button:active { transform: scale(0.97); }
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
                <div class="score-value" id="highscore" style="color: #ffd740; text-shadow: 0 0 14px rgba(255,215,64,0.5);">0</div>
            </div>
        </div>

        <div id="powerup-panel">
            <div id="powerup-text">⚡ Bônus Ativo</div>
            <div class="powerup-track"><div id="powerup-fill"></div></div>
        </div>

        <div class="hud-box">
            <div>
                <div class="score-label">Setor / Fase</div>
                <div class="score-value" id="level" style="color: #ea80fc; text-shadow: 0 0 14px rgba(234,128,252,0.55);">1</div>
            </div>
        </div>
    </div>

    <div id="overlay">
        <h1 id="overlay-title">COSMIC SNAKE 3D</h1>
        <p id="overlay-desc">
            Guie sua serpente estelar com o <b>mouse</b> ou <b>toque na tela</b>.<br>
            Colete astros, atravesse buracos negros e desvie de asteroides e do próprio corpo.
        </p>
        <div class="legend">
            <div class="legend-item"><span class="dot" style="background:#e0f7fa; box-shadow:0 0 10px #00e5ff;"></span> Poeira / Estrela (+1)</div>
            <div class="legend-item"><span class="dot" style="background:#ff9100; box-shadow:0 0 10px #ff9100;"></span> Planeta com Anéis (+3)</div>
            <div class="legend-item"><span class="dot" style="background:#ea80fc; box-shadow:0 0 10px #d500f9;"></span> Cristal de Plasma (+2 &amp; Bônus)</div>
            <div class="legend-item"><span class="dot" style="background:#05060c; border:2px solid #40c4ff; box-shadow:0 0 8px #40c4ff;"></span> Buraco Negro</div>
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
const powerupPanel = document.getElementById('powerup-panel');
const powerupText = document.getElementById('powerup-text');
const powerupFill = document.getElementById('powerup-fill');
const overlay = document.getElementById('overlay');
const overlayTitle = document.getElementById('overlay-title');
const overlayDesc = document.getElementById('overlay-desc');
const startBtn = document.getElementById('start-btn');

let highScore = parseInt(localStorage.getItem('cosmicSnakeHighScore')) || 0;
highscoreEl.innerText = highScore;

let width, height, dpr;
function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = Math.min(window.innerWidth - 16, 1440);
    height = Math.min(window.innerHeight * 0.92, 840);
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = width + 'px';
    canvas.style.height = height + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
window.addEventListener('resize', resize);
resize();

let gameState = 'MENU';
let score = 0;
let level = 1;
let animFrameId;
let lastTime = 0;
let pulseWave = -1;

let activeEffect = null;
let effectTimer = 0;
const effectDuration = 6.0;

let snake = [];
let snakeLength = 150;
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

const planetPalettes = [
    { light: '#ffe082', mid: '#ff8f00', dark: '#3e1904', ring: 'rgba(255, 213, 128, 0.68)' },
    { light: '#80deea', mid: '#00838f', dark: '#062730', ring: 'rgba(128, 222, 234, 0.62)' },
    { light: '#f48fb1', mid: '#ad1457', dark: '#2d0618', ring: 'rgba(244, 143, 177, 0.62)' }
];

function initUniverse() {
    stars.length = 0;
    for (let i = 0; i < 240; i++) {
        const layer = Math.random();
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            z: 0.4 + layer * 2.1,
            size: 0.6 + layer * 2.1,
            alpha: 0.25 + layer * 0.75,
            twinkle: Math.random() * Math.PI * 2,
            tint: layer > 0.78 ? '#b3e5fc' : (layer < 0.22 ? '#ffe0b2' : '#ffffff')
        });
    }

    nebulae.length = 0;
    const colors = [
        'rgba(101, 31, 255, 0.16)',
        'rgba(0, 229, 255, 0.13)',
        'rgba(213, 0, 249, 0.13)',
        'rgba(24, 255, 255, 0.08)',
        'rgba(123, 31, 162, 0.15)'
    ];
    for (let i = 0; i < 7; i++) {
        nebulae.push({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 240 + 180,
            color: colors[i % colors.length],
            driftX: (Math.random() - 0.5) * 6,
            driftY: (Math.random() - 0.5) * 6
        });
    }
}

function initPortals() {
    portals = [
        { x: width * 0.22, y: height * 0.30, r: 30, color: '#00e5ff', accent: '#18ffff' },
        { x: width * 0.78, y: height * 0.70, r: 30, color: '#d500f9', accent: '#ea80fc' }
    ];
}

function spawnCollectible() {
    const rand = Math.random();
    let type = 'STAR';
    let points = 1;
    let r = 10;
    let palette = null;

    if (rand > 0.83) {
        type = 'CRYSTAL';
        points = 2;
        r = 13;
    } else if (rand > 0.58) {
        type = 'PLANET';
        points = 3;
        r = 16;
        palette = planetPalettes[Math.floor(Math.random() * planetPalettes.length)];
    }

    let x, y, valid, attempts = 0;
    do {
        valid = true;
        x = Math.random() * (width - 120) + 60;
        y = Math.random() * (height - 120) + 60;
        for (let p of portals) {
            if (Math.hypot(x - p.x, y - p.y) < 85) valid = false;
        }
        attempts++;
    } while (!valid && attempts < 25);

    collectibles.push({
        x, y, r, type, points, palette,
        angle: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 2.2
    });
}

function spawnAsteroid() {
    const edge = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const spd = 34 + Math.random() * 38;
    if (edge === 0) { x = -35; y = Math.random() * height; vx = spd; vy = (Math.random() - 0.5) * 32; }
    else if (edge === 1) { x = width + 35; y = Math.random() * height; vx = -spd; vy = (Math.random() - 0.5) * 32; }
    else if (edge === 2) { x = Math.random() * width; y = -35; vx = (Math.random() - 0.5) * 32; vy = spd; }
    else { x = Math.random() * width; y = height + 35; vx = (Math.random() - 0.5) * 32; vy = -spd; }

    const r = Math.random() * 14 + 15;
    asteroids.push({
        x, y, vx, vy, r,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 1.6,
        vertices: Array.from({ length: 10 }, () => 0.72 + Math.random() * 0.44),
        craters: Array.from({ length: 3 }, () => ({
            dx: (Math.random() - 0.5) * r * 0.7,
            dy: (Math.random() - 0.5) * r * 0.7,
            cr: r * (0.14 + Math.random() * 0.14)
        }))
    });
}

function createParticles(x, y, color, count = 20) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const spd = Math.random() * 165 + 45;
        particles.push({
            x, y,
            vx: Math.cos(angle) * spd,
            vy: Math.sin(angle) * spd,
            life: 1.0,
            color,
            size: Math.random() * 3.8 + 1.4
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
    powerupPanel.style.display = 'none';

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

    animFrameId = requestAnimationFrame(gameLoop);
}

function update(dt) {
    if (activeEffect) {
        effectTimer -= dt;
        powerupFill.style.width = Math.max(0, (effectTimer / effectDuration) * 100) + '%';
        if (effectTimer <= 0) {
            activeEffect = null;
            powerupPanel.style.display = 'none';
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

    const margin = 16;
    let nearWall = false;
    const wallProximity = 42;
    if (
        headPos.x < margin + wallProximity ||
        headPos.x > width - margin - wallProximity ||
        headPos.y < margin + wallProximity ||
        headPos.y > height - margin - wallProximity
    ) {
        borderGlow = Math.max(borderGlow, 0.45);
    }

    if (headPos.x < margin) { headPos.x = margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.x > width - margin) { headPos.x = width - margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.y < margin) { headPos.y = margin; currentAngle = -currentAngle; nearWall = true; }
    if (headPos.y > height - margin) { headPos.y = height - margin; currentAngle = -currentAngle; nearWall = true; }

    if (nearWall) {
        borderGlow = 1.0;
        createParticles(headPos.x, headPos.y, '#00e5ff', 8);
    }
    borderGlow = Math.max(0, borderGlow - dt * 2.2);

    snake.unshift({ x: headPos.x, y: headPos.y });
    let totalDist = 0;
    for (let i = 0; i < snake.length - 1; i++) {
        const segDist = Math.hypot(snake[i].x - snake[i + 1].x, snake[i].y - snake[i + 1].y);
        totalDist += segDist;
        if (totalDist > snakeLength) {
            snake.splice(i + 1);
            break;
        }
    }

    if (portalCooldown > 0) portalCooldown -= dt;
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(headPos.x - p.x, headPos.y - p.y) < p.r) {
                const targetPortal = portals[(i + 1) % portals.length];
                headPos.x = targetPortal.x + Math.cos(currentAngle) * (targetPortal.r + 12);
                headPos.y = targetPortal.y + Math.sin(currentAngle) * (targetPortal.r + 12);
                portalCooldown = 1.2;
                createParticles(p.x, p.y, p.color, 24);
                createParticles(targetPortal.x, targetPortal.y, targetPortal.color, 24);
                break;
            }
        }
    }

    if (activeEffect !== 'INVINCIBLE' && snake.length > 26) {
        for (let i = 24; i < snake.length; i++) {
            const dJump = Math.hypot(snake[i].x - snake[i - 1].x, snake[i].y - snake[i - 1].y);
            if (dJump > 80) continue;
            if (Math.hypot(headPos.x - snake[i].x, headPos.y - snake[i].y) < snakeRadius * 1.12) {
                createParticles(headPos.x, headPos.y, '#ff1744', 34);
                triggerGameOver('Você colidiu com seu próprio rastro estelar!');
                return;
            }
        }
    }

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
                effectTimer = effectDuration;
                powerupText.innerText = isSlow ? '⏳ Distorção Temporal (Câmera Lenta)' : '🛡️ Escudo de Energia (Invencível)';
                powerupFill.style.width = '100%';
                powerupPanel.style.display = 'flex';
                createParticles(c.x, c.y, '#ea80fc', 28);
            } else if (c.type === 'PLANET') {
                createParticles(c.x, c.y, c.palette ? c.palette.light : '#ff9100', 24);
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

    if (level >= 2 && asteroids.length < Math.min(level, 6) && Math.random() < dt * 0.42) {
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
            createParticles(headPos.x, headPos.y, '#ff6d00', 38);
            triggerGameOver('Colisão direta com um asteroide errante!');
            return;
        }
    }

    if (pulseWave >= 0) {
        pulseWave += dt * 4.2;
        if (pulseWave > 1.25) pulseWave = -1;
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

    for (let n of nebulae) {
        n.x += n.driftX * dt;
        n.y += n.driftY * dt;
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
    // 1. Fundo Cósmico Profundo
    const bgGrad = ctx.createRadialGradient(width * 0.5, height * 0.45, 40, width * 0.5, height * 0.5, width * 0.85);
    bgGrad.addColorStop(0, '#0a1229');
    bgGrad.addColorStop(0.55, '#050814');
    bgGrad.addColorStop(1, '#010206');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, width, height);

    // 2. Nebulosas Multicamadas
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

    // 3. Grade Holográfica (Radar Estelar)
    ctx.strokeStyle = 'rgba(64, 196, 255, 0.045)';
    ctx.lineWidth = 1;
    const gridSize = 64;
    for (let x = gridSize; x < width; x += gridSize) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke();
    }
    for (let y = gridSize; y < height; y += gridSize) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
    }

    // 4. Estrelas em Parallax com Brilho
    for (let s of stars) {
        const twinkle = 0.65 + 0.35 * Math.sin(now * 0.0032 + s.twinkle);
        ctx.globalAlpha = s.alpha * twinkle;
        ctx.fillStyle = s.tint;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2);
        ctx.fill();
    }
    ctx.globalAlpha = 1.0;

    // 5. Anel de Contenção (Campo de Força)
    ctx.save();
    const glowAlpha = 0.24 + borderGlow * 0.72;
    ctx.strokeStyle = `rgba(0, 229, 255, ${glowAlpha})`;
    ctx.lineWidth = 3 + borderGlow * 5;
    ctx.shadowColor = '#00e5ff';
    ctx.shadowBlur = 12 + borderGlow * 24;
    ctx.strokeRect(4, 4, width - 8, height - 8);
    ctx.restore();

    // 6. Buracos Negros (Lente Gravitacional + Disco de Acreção)
    for (let p of portals) {
        ctx.save();
        ctx.translate(p.x, p.y);

        // Halo gravitacional
        const halo = ctx.createRadialGradient(0, 0, p.r * 0.5, 0, 0, p.r * 1.9);
        halo.addColorStop(0, 'rgba(0,0,0,0.95)');
        halo.addColorStop(0.55, p.color + '44');
        halo.addColorStop(1, 'transparent');
        ctx.fillStyle = halo;
        ctx.beginPath(); ctx.arc(0, 0, p.r * 1.9, 0, Math.PI * 2); ctx.fill();

        // Disco de acreção 3D inclinado
        ctx.rotate(0.45);
        const diskGrad = ctx.createLinearGradient(-p.r * 1.6, 0, p.r * 1.6, 0);
        diskGrad.addColorStop(0, 'transparent');
        diskGrad.addColorStop(0.25, p.accent);
        diskGrad.addColorStop(0.5, '#ffffff');
        diskGrad.addColorStop(0.75, p.color);
        diskGrad.addColorStop(1, 'transparent');
        ctx.strokeStyle = diskGrad;
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.ellipse(0, 0, p.r * 1.55, p.r * 0.42, 0, 0, Math.PI * 2);
        ctx.stroke();

        // Horizonte de eventos escuro
        ctx.rotate(-0.45);
        const core = ctx.createRadialGradient(-3, -3, 2, 0, 0, p.r * 0.78);
        core.addColorStop(0, '#000000');
        core.addColorStop(0.8, '#05060e');
        core.addColorStop(1, p.accent);
        ctx.fillStyle = core;
        ctx.beginPath(); ctx.arc(0, 0, p.r * 0.76, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
    }

    // 7. Coletáveis 3D (Estrelas, Planetas com Anéis e Cristais de Plasma)
    for (let c of collectibles) {
        ctx.save();
        ctx.translate(c.x, c.y);

        if (c.type === 'STAR') {
            const aura = ctx.createRadialGradient(0, 0, 1, 0, 0, c.r * 2.1);
            aura.addColorStop(0, '#ffffff');
            aura.addColorStop(0.35, 'rgba(64, 196, 255, 0.85)');
            aura.addColorStop(1, 'transparent');
            ctx.fillStyle = aura;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 2.1, 0, Math.PI * 2); ctx.fill();

            ctx.rotate(now * 0.002 + c.angle);
            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            for (let i = 0; i < 8; i++) {
                const rad = i % 2 === 0 ? c.r * 1.15 : c.r * 0.36;
                const a = (i * Math.PI) / 4;
                if (i === 0) ctx.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
                else ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
            }
            ctx.closePath();
            ctx.fill();
        } else if (c.type === 'PLANET') {
            const pal = c.palette || planetPalettes[0];

            // Atmosfera externa
            const atmo = ctx.createRadialGradient(0, 0, c.r * 0.7, 0, 0, c.r * 1.65);
            atmo.addColorStop(0, pal.mid + '55');
            atmo.addColorStop(1, 'transparent');
            ctx.fillStyle = atmo;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 1.65, 0, Math.PI * 2); ctx.fill();

            ctx.save();
            ctx.rotate(0.42);
            // Metade traseira do anel
            ctx.strokeStyle = pal.ring;
            ctx.lineWidth = 3.2;
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.44, 0, Math.PI, Math.PI * 2);
            ctx.stroke();

            // Esfera planetária com sombreamento 3D
            ctx.rotate(-0.42);
            const sphere = ctx.createRadialGradient(-c.r * 0.35, -c.r * 0.35, c.r * 0.1, 0, 0, c.r);
            sphere.addColorStop(0, pal.light);
            sphere.addColorStop(0.55, pal.mid);
            sphere.addColorStop(1, pal.dark);
            ctx.fillStyle = sphere;
            ctx.beginPath(); ctx.arc(0, 0, c.r, 0, Math.PI * 2); ctx.fill();

            // Metade frontal do anel sobrepondo o planeta
            ctx.rotate(0.42);
            ctx.strokeStyle = pal.light;
            ctx.lineWidth = 3.2;
            ctx.beginPath();
            ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.44, 0, 0, Math.PI);
            ctx.stroke();
            ctx.restore();
        } else if (c.type === 'CRYSTAL') {
            const glow = ctx.createRadialGradient(0, 0, 2, 0, 0, c.r * 2.0);
            glow.addColorStop(0, 'rgba(234, 128, 252, 0.9)');
            glow.addColorStop(1, 'transparent');
            ctx.fillStyle = glow;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 2.0, 0, Math.PI * 2); ctx.fill();

            ctx.rotate(c.angle);
            const grad = ctx.createLinearGradient(-c.r, -c.r, c.r, c.r);
            grad.addColorStop(0, '#ffffff');
            grad.addColorStop(0.5, '#ea80fc');
            grad.addColorStop(1, '#651fff');
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.moveTo(0, -c.r * 1.35);
            ctx.lineTo(c.r * 0.85, 0);
            ctx.lineTo(0, c.r * 1.35);
            ctx.lineTo(-c.r * 0.85, 0);
            ctx.closePath();
            ctx.fill();
        }
        ctx.restore();
    }

    // 8. Asteroides com Crateras e Sombreamento 3D
    for (let a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);

        const rockGrad = ctx.createRadialGradient(-a.r * 0.35, -a.r * 0.35, 2, 0, 0, a.r * 1.1);
        rockGrad.addColorStop(0, '#b0bec5');
        rockGrad.addColorStop(0.55, '#455a64');
        rockGrad.addColorStop(1, '#102027');

        ctx.fillStyle = rockGrad;
        ctx.strokeStyle = '#78909c';
        ctx.lineWidth = 1.4;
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

        for (let cr of a.craters) {
            ctx.fillStyle = 'rgba(10, 18, 24, 0.45)';
            ctx.beginPath();
            ctx.arc(cr.dx, cr.dy, cr.cr, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }

    // 9. Cobra 3D com Sombra Projetada, Brilho Especular e Onda de Choque
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const t = i / snake.length;
        const radius = Math.max(4.5, snakeRadius * (1 - t * 0.52));
        const isPulse = pulseWave >= 0 && Math.abs(t - pulseWave) < 0.09;

        // Sombra projetada deslocada
        ctx.fillStyle = 'rgba(0, 0, 0, 0.38)';
        ctx.beginPath();
        ctx.arc(seg.x + 5, seg.y + 7, radius, 0, Math.PI * 2);
        ctx.fill();

        let hiColor = activeEffect === 'INVINCIBLE' ? '#fff59d' : (isPulse ? '#ffffff' : '#84ffff');
        let midColor = activeEffect === 'INVINCIBLE' ? '#ffb300' : (isPulse ? '#40c4ff' : '#00b8d4');
        let lowColor = activeEffect === 'INVINCIBLE' ? '#4e2600' : '#002f38';

        const segGrad = ctx.createRadialGradient(
            seg.x - radius * 0.35,
            seg.y - radius * 0.35,
            radius * 0.1,
            seg.x,
            seg.y,
            radius
        );
        segGrad.addColorStop(0, hiColor);
        segGrad.addColorStop(0.55, midColor);
        segGrad.addColorStop(1, lowColor);

        ctx.fillStyle = segGrad;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Cabeça e Olhos Estelares
    if (snake.length > 0) {
        const h = snake[0];
        ctx.save();
        ctx.translate(h.x, h.y);
        ctx.rotate(currentAngle);

        const eyeOffsetX = 4.5;
        const eyeOffsetY = 6.2;
        for (let side of [-1, 1]) {
            ctx.fillStyle = '#011627';
            ctx.beginPath();
            ctx.arc(eyeOffsetX, side * eyeOffsetY, 3.8, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.arc(eyeOffsetX + 1.1, side * eyeOffsetY - 0.8, 1.5, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }

    // 10. Partículas
    for (let p of particles) {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
    }
    ctx.globalAlpha = 1.0;

    // 11. Retículo Sutil de Mira (Mouse / Touch)
    if (gameState === 'PLAYING') {
        ctx.save();
        ctx.translate(targetPos.x, targetPos.y);
        ctx.strokeStyle = 'rgba(128, 222, 234, 0.45)';
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.arc(0, 0, 9, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = 'rgba(255, 255, 255, 0.75)';
        ctx.beginPath(); ctx.arc(0, 0, 2, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
    }
}
</script>
</body>
</html>
"""

components.html(game_html, height=860, scrolling=False)
