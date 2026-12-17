# app.py
# Cosmic Snake 3D - Edição Realista (Single-File para GitHub / Streamlit)
# Como executar: pip install streamlit && streamlit run app.py

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Cosmic Snake 3D - Realistic Edition",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        .block-container {
            padding: 0.25rem 0.5rem 0rem 0.5rem;
            max-width: 100%;
        }
        header, footer, #MainMenu { visibility: hidden; }
        body, .stApp { background-color: #010205; color: #e0f7fa; }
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
        background-color: #010205;
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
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
        border-radius: 14px;
        box-shadow: 0 0 60px rgba(0, 180, 255, 0.14), inset 0 0 30px rgba(0,0,0,0.9);
        touch-action: none;
        cursor: crosshair;
    }
    #hud {
        position: absolute;
        top: 18px;
        left: 26px;
        right: 26px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(6, 12, 26, 0.58);
        border: 1px solid rgba(100, 220, 255, 0.28);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        padding: 10px 20px;
        border-radius: 12px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.55);
        display: flex;
        align-items: center;
        gap: 18px;
    }
    .score-label { font-size: 0.7rem; color: #80deea; text-transform: uppercase; letter-spacing: 1.5px; opacity: 0.85; }
    .score-value { font-size: 1.6rem; font-weight: 800; color: #fff; text-shadow: 0 0 12px rgba(0, 229, 255, 0.7); font-variant-numeric: tabular-nums; }
    #powerup-badge {
        display: none;
        background: linear-gradient(90deg, rgba(170, 0, 255, 0.35), rgba(0, 229, 255, 0.25));
        border: 1px solid rgba(234, 128, 252, 0.7);
        color: #fff;
        padding: 8px 18px;
        border-radius: 24px;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.5px;
        box-shadow: 0 0 20px rgba(213, 0, 249, 0.4);
        animation: pulse 0.9s infinite alternate;
    }
    @keyframes pulse { from { transform: scale(0.98); opacity: 0.85; } to { transform: scale(1.03); opacity: 1; } }

    #overlay {
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at center, rgba(5, 10, 25, 0.75) 0%, rgba(1, 2, 6, 0.92) 100%);
        backdrop-filter: blur(8px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        text-align: center;
        border-radius: 14px;
    }
    #overlay h1 {
        font-size: 3.2rem;
        font-weight: 900;
        background: linear-gradient(120deg, #e0f7fa 0%, #00e5ff 40%, #d500f9 80%, #ffab40 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 12px;
        letter-spacing: 3px;
        filter: drop-shadow(0 0 25px rgba(0, 229, 255, 0.35));
    }
    #overlay p {
        color: #b0bec5;
        font-size: 1.05rem;
        max-width: 500px;
        margin-bottom: 26px;
        line-height: 1.6;
    }
    .legend {
        display: flex;
        gap: 20px;
        margin-bottom: 30px;
        font-size: 0.88rem;
        color: #cfd8dc;
        flex-wrap: wrap;
        justify-content: center;
        background: rgba(255,255,255,0.03);
        padding: 12px 24px;
        border-radius: 30px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .legend-item { display: flex; align-items: center; gap: 8px; }
    .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }

    button {
        background: linear-gradient(135deg, #00b0ff 0%, #651fff 100%);
        color: #fff;
        border: 1px solid rgba(255,255,255,0.25);
        padding: 15px 46px;
        font-size: 1.1rem;
        font-weight: 800;
        border-radius: 32px;
        cursor: pointer;
        box-shadow: 0 0 30px rgba(0, 176, 255, 0.45), inset 0 1px 0 rgba(255,255,255,0.3);
        letter-spacing: 1.5px;
        transition: all 0.2s ease;
        text-transform: uppercase;
    }
    button:hover {
        transform: translateY(-2px) scale(1.04);
        box-shadow: 0 0 42px rgba(101, 31, 255, 0.8);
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
            <div style="border-left: 1px solid rgba(255,255,255,0.12); padding-left: 18px;">
                <div class="score-label">Recorde</div>
                <div class="score-value" id="highscore" style="color: #ffd54f; text-shadow: 0 0 12px rgba(255,213,79,0.5);">0</div>
            </div>
        </div>
        <div id="powerup-badge">⚡ Energia</div>
        <div class="hud-box">
            <div>
                <div class="score-label">Setor</div>
                <div class="score-value" id="level" style="color: #ea80fc; text-shadow: 0 0 12px rgba(234,128,252,0.5);">1</div>
            </div>
        </div>
    </div>

    <div id="overlay">
        <h1 id="overlay-title">COSMIC SNAKE 3D</h1>
        <p id="overlay-desc">
            Guie a serpente estelar com o <b>mouse</b> ou <b>toque na tela</b>.<br>
            Absorva estrelas, planetas com anéis e núcleos de plasma. Use os buracos negros para saltar pelo espaço e desvie dos asteroides.
        </p>
        <div class="legend">
            <div class="legend-item"><span class="dot" style="background:#fff; box-shadow:0 0 10px #40c4ff;"></span> Estrela (+1)</div>
            <div class="legend-item"><span class="dot" style="background:linear-gradient(135deg,#ffe082,#e65100); box-shadow:0 0 10px #ff9100;"></span> Planeta (+3)</div>
            <div class="legend-item"><span class="dot" style="background:#ea80fc; box-shadow:0 0 10px #d500f9;"></span> Núcleo de Plasma (Bônus)</div>
            <div class="legend-item"><span class="dot" style="background:#000; border:2px solid #ffab40; box-shadow:0 0 8px #ff6d00;"></span> Buraco Negro</div>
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
    height = Math.min(window.innerHeight * 0.92, 860);
    canvas.width = width;
    canvas.height = height;
}
window.addEventListener('resize', resize);
resize();

// Estado
let gameState = 'MENU';
let score = 0;
let level = 1;
let lastTime = 0;
let pulseWave = -1;
let activeEffect = null;
let effectTimer = 0;

// Cobra
let snake = [];
let snakeLength = 155;
let headPos = { x: 0, y: 0 };
let targetPos = { x: 0, y: 0 };
let currentAngle = 0;
let baseSpeed = 160;
let speed = 160;
const snakeRadius = 11.5;
let portalCooldown = 0;

// Cenário
const stars = [];
const nebulae = [];
const particles = [];
const sparks = [];
let collectibles = [];
let portals = [];
let asteroids = [];
let borderGlow = 0;
let borderTouchPos = { x: 0, y: 0 };

function initUniverse() {
    stars.length = 0;
    const starTints = ['#ffffff', '#e3f2fd', '#fff3e0', '#e8eaf6', '#f3e5f5'];
    for (let i = 0; i < 280; i++) {
        const isBright = Math.random() > 0.92;
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            z: isBright ? Math.random() * 1.2 + 1.8 : Math.random() * 1.8 + 0.3,
            size: isBright ? Math.random() * 2.4 + 1.6 : Math.random() * 1.6 + 0.3,
            alpha: isBright ? 0.95 : Math.random() * 0.65 + 0.2,
            color: starTints[Math.floor(Math.random() * starTints.length)],
            bright: isBright,
            twinkle: Math.random() * Math.PI * 2
        });
    }

    nebulae.length = 0;
    const palettes = [
        ['rgba(98, 0, 234, 0.16)', 'rgba(170, 0, 255, 0.05)'],
        ['rgba(0, 145, 234, 0.14)', 'rgba(0, 229, 255, 0.04)'],
        ['rgba(197, 17, 98, 0.11)', 'rgba(255, 64, 129, 0.03)'],
        ['rgba(26, 35, 126, 0.22)', 'rgba(48, 79, 254, 0.05)']
    ];
    for (let i = 0; i < 8; i++) {
        const pal = palettes[i % palettes.length];
        nebulae.push({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 260 + 180,
            c1: pal[0],
            c2: pal[1],
            z: Math.random() * 0.25 + 0.08
        });
    }
}

function initPortals() {
    portals = [
        { x: width * 0.22, y: height * 0.28, r: 30, inner: '#000000', ring1: '#ffab40', ring2: '#ff3d00', glow: 'rgba(255, 109, 0, 0.35)' },
        { x: width * 0.78, y: height * 0.72, r: 30, inner: '#000000', ring1: '#40c4ff', ring2: '#d500f9', glow: 'rgba(0, 229, 255, 0.35)' }
    ];
}

function spawnCollectible() {
    const rand = Math.random();
    let type = 'STAR', points = 1, r = 11;
    let planetPalette = null;

    if (rand > 0.84) {
        type = 'CRYSTAL'; points = 2; r = 14;
    } else if (rand > 0.58) {
        type = 'PLANET'; points = 3; r = 16;
        const pColors = [
            { light: '#ffe0b2', mid: '#f57c00', dark: '#2e1000', ring: 'rgba(255, 224, 178, 0.72)', atm: 'rgba(255, 183, 77, 0.35)' },
            { light: '#b3e5fc', mid: '#0288d1', dark: '#001529', ring: 'rgba(179, 229, 252, 0.65)', atm: 'rgba(79, 195, 247, 0.4)' },
            { light: '#f8bbd0', mid: '#c2185b', dark: '#240010', ring: 'rgba(244, 143, 177, 0.6)', atm: 'rgba(240, 98, 146, 0.32)' }
        ];
        planetPalette = pColors[Math.floor(Math.random() * pColors.length)];
    }

    let x, y, valid, attempts = 0;
    do {
        valid = true;
        x = Math.random() * (width - 110) + 55;
        y = Math.random() * (height - 110) + 55;
        for (let p of portals) if (Math.hypot(x - p.x, y - p.y) < 85) valid = false;
        attempts++;
    } while (!valid && attempts < 20);

    collectibles.push({
        x, y, r, type, points, planetPalette,
        angle: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 1.8
    });
}

function spawnAsteroid() {
    const edge = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const spd = 28 + Math.random() * 38;
    if (edge === 0) { x = -35; y = Math.random() * height; vx = spd; vy = (Math.random() - 0.5) * 26; }
    else if (edge === 1) { x = width + 35; y = Math.random() * height; vx = -spd; vy = (Math.random() - 0.5) * 26; }
    else if (edge === 2) { x = Math.random() * width; y = -35; vx = (Math.random() - 0.5) * 26; vy = spd; }
    else { x = Math.random() * width; y = height + 35; vx = (Math.random() - 0.5) * 26; vy = -spd; }

    const r = Math.random() * 14 + 16;
    const vertices = Array.from({ length: 10 }, () => 0.78 + Math.random() * 0.38);
    const craters = Array.from({ length: 4 }, () => ({
        ox: (Math.random() - 0.5) * r * 0.85,
        oy: (Math.random() - 0.5) * r * 0.85,
        cr: Math.random() * (r * 0.25) + 2.5
    }));

    asteroids.push({
        x, y, vx, vy, r, vertices, craters,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 1.1
    });
}

function createParticles(x, y, color, count = 20, speedMult = 1) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const spd = (Math.random() * 140 + 40) * speedMult;
        particles.push({
            x, y,
            vx: Math.cos(angle) * spd,
            vy: Math.sin(angle) * spd,
            life: 1.0,
            color,
            size: Math.random() * 3.5 + 1.2
        });
    }
}

function createWallSparks(x, y) {
    for (let i = 0; i < 8; i++) {
        const angle = Math.random() * Math.PI * 2;
        const spd = Math.random() * 180 + 60;
        sparks.push({
            x, y,
            vx: Math.cos(angle) * spd,
            vy: Math.sin(angle) * spd,
            life: 0.7 + Math.random() * 0.3,
            color: i % 2 === 0 ? '#00e5ff' : '#ffffff'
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
    snakeLength = 160;
    snake = [];
    for (let i = 0; i < 32; i++) snake.push({ x: headPos.x - i * 5, y: headPos.y });

    collectibles = [];
    asteroids = [];
    particles.length = 0;
    sparks.length = 0;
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
canvas.addEventListener('mousemove', (e) => { if (gameState === 'PLAYING') updateTarget(e.clientX, e.clientY); });
canvas.addEventListener('touchmove', (e) => {
    e.preventDefault();
    if (gameState === 'PLAYING' && e.touches.length > 0) updateTarget(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: false });
canvas.addEventListener('touchstart', (e) => {
    if (gameState === 'PLAYING' && e.touches.length > 0) updateTarget(e.touches[0].clientX, e.touches[0].clientY);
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
    overlayDesc.innerHTML = `${reason}<br><br><b style="color:#40c4ff; font-size:1.4rem;">Pontuação Final: ${score}</b>`;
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

    // Anel de Contenção com faíscas
    const margin = 16;
    let nearWall = false;
    if (headPos.x < margin) { headPos.x = margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.x > width - margin) { headPos.x = width - margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.y < margin) { headPos.y = margin; currentAngle = -currentAngle; nearWall = true; }
    if (headPos.y > height - margin) { headPos.y = height - margin; currentAngle = -currentAngle; nearWall = true; }
    if (nearWall) {
        borderGlow = 1.0;
        borderTouchPos = { x: headPos.x, y: headPos.y };
        createWallSparks(headPos.x, headPos.y);
    }
    borderGlow = Math.max(0, borderGlow - dt * 2.2);

    // Corpo
    snake.unshift({ x: headPos.x, y: headPos.y });
    let totalDist = 0;
    for (let i = 0; i < snake.length - 1; i++) {
        totalDist += Math.hypot(snake[i].x - snake[i+1].x, snake[i].y - snake[i+1].y);
        if (totalDist > snakeLength) { snake.splice(i + 1); break; }
    }

    // Buracos Negros
    if (portalCooldown > 0) portalCooldown -= dt;
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(headPos.x - p.x, headPos.y - p.y) < p.r) {
                const tp = portals[(i + 1) % portals.length];
                headPos.x = tp.x + Math.cos(currentAngle) * (tp.r + 14);
                headPos.y = tp.y + Math.sin(currentAngle) * (tp.r + 14);
                portalCooldown = 1.25;
                createParticles(p.x, p.y, p.ring1, 26, 1.3);
                createParticles(tp.x, tp.y, tp.ring1, 26, 1.3);
                break;
            }
        }
    }

    // Auto-colisão
    if (activeEffect !== 'INVINCIBLE' && snake.length > 26) {
        for (let i = 24; i < snake.length; i++) {
            if (Math.hypot(snake[i].x - snake[i-1].x, snake[i].y - snake[i-1].y) > 80) continue;
            if (Math.hypot(headPos.x - snake[i].x, headPos.y - snake[i].y) < snakeRadius * 1.1) {
                createParticles(headPos.x, headPos.y, '#ff1744', 35, 1.4);
                triggerGameOver('Você colidiu com seu próprio rastro estelar.');
                return;
            }
        }
    }

    // Coleta
    for (let i = collectibles.length - 1; i >= 0; i--) {
        const c = collectibles[i];
        c.angle += c.rotSpeed * dt;
        if (Math.hypot(headPos.x - c.x, headPos.y - c.y) < snakeRadius + c.r + 5) {
            score += c.points;
            scoreEl.innerText = score;
            snakeLength += c.points * 19;
            baseSpeed = Math.min(350, baseSpeed + 3.5);
            pulseWave = 0;

            if (c.type === 'CRYSTAL') {
                const isSlow = Math.random() > 0.5;
                activeEffect = isSlow ? 'SLOW' : 'INVINCIBLE';
                effectTimer = 6.5;
                powerupBadge.innerText = isSlow ? '⏳ Distorção Temporal (Câmera Lenta)' : '🛡️ Escudo de Plasma (Invencível)';
                powerupBadge.style.display = 'block';
                createParticles(c.x, c.y, '#ea80fc', 28, 1.3);
            } else if (c.type === 'PLANET') {
                createParticles(c.x, c.y, c.planetPalette.light, 26, 1.2);
            } else {
                createParticles(c.x, c.y, '#40c4ff', 18, 1.0);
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
    if (level >= 2 && asteroids.length < Math.min(level, 6) && Math.random() < dt * 0.4) spawnAsteroid();
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const a = asteroids[i];
        a.x += a.vx * dt;
        a.y += a.vy * dt;
        a.rot += a.rotSpeed * dt;
        if (a.x < -70 || a.x > width + 70 || a.y < -70 || a.y > height + 70) {
            asteroids.splice(i, 1);
            continue;
        }
        if (activeEffect !== 'INVINCIBLE' && Math.hypot(headPos.x - a.x, headPos.y - a.y) < snakeRadius + a.r - 4) {
            createParticles(headPos.x, headPos.y, '#ff7043', 40, 1.6);
            triggerGameOver('Impacto fatal com um asteroide.');
            return;
        }
    }

    if (pulseWave >= 0) {
        pulseWave += dt * 4.2;
        if (pulseWave > 1.2) pulseWave = -1;
    }

    // Parallax
    const mx = Math.cos(currentAngle) * speed * dt;
    const my = Math.sin(currentAngle) * speed * dt;
    for (let s of stars) {
        s.x -= mx * 0.08 * s.z; s.y -= my * 0.08 * s.z;
        if (s.x < 0) s.x += width; if (s.x > width) s.x -= width;
        if (s.y < 0) s.y += height; if (s.y > height) s.y -= height;
    }
    for (let n of nebulae) {
        n.x -= mx * 0.03 * n.z; n.y -= my * 0.03 * n.z;
        if (n.x < -n.radius) n.x += width + n.radius * 2;
        if (n.x > width + n.radius) n.x -= width + n.radius * 2;
        if (n.y < -n.radius) n.y += height + n.radius * 2;
        if (n.y > height + n.radius) n.y -= height + n.radius * 2;
    }

    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy *= 0.96; p.life -= dt * 1.7;
        if (p.life <= 0) particles.splice(i, 1);
    }
    for (let i = sparks.length - 1; i >= 0; i--) {
        const sp = sparks[i];
        sp.x += sp.vx * dt; sp.y += sp.vy * dt; sp.life -= dt * 2.8;
        if (sp.life <= 0) sparks.splice(i, 1);
    }
}

function render(now) {
    // 1. Vácuo Cósmico Profundo
    const bg = ctx.createRadialGradient(width*0.45, height*0.4, 40, width/2, height/2, width * 0.9);
    bg.addColorStop(0, '#070d1f');
    bg.addColorStop(0.5, '#03050e');
    bg.addColorStop(1, '#010104');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, width, height);

    // 2. Nebulosas Volumétricas
    for (let n of nebulae) {
        const g = ctx.createRadialGradient(n.x, n.y, 10, n.x, n.y, n.radius);
        g.addColorStop(0, n.c1);
        g.addColorStop(0.5, n.c2);
        g.addColorStop(1, 'transparent');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2); ctx.fill();
    }

    // 3. Grade Holográfica (Radar Estelar)
    ctx.strokeStyle = 'rgba(0, 210, 255, 0.04)';
    ctx.lineWidth = 1;
    const gs = 64;
    for (let x = 0; x < width; x += gs) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke(); }
    for (let y = 0; y < height; y += gs) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke(); }

    // 4. Estrelas com Difração
    for (let s of stars) {
        const tw = 0.72 + 0.28 * Math.sin(now * 0.0025 + s.twinkle);
        ctx.globalAlpha = s.alpha * tw;
        ctx.fillStyle = s.color;
        ctx.beginPath(); ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2); ctx.fill();
        if (s.bright) {
            ctx.strokeStyle = s.color;
            ctx.lineWidth = 0.8;
            const len = s.size * 3.8;
            ctx.beginPath(); ctx.moveTo(s.x - len, s.y); ctx.lineTo(s.x + len, s.y); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(s.x, s.y - len); ctx.lineTo(s.x, s.y + len); ctx.stroke();
        }
    }
    ctx.globalAlpha = 1;

    // 5. Anel de Contenção (Campo de Força com Energia)
    ctx.strokeStyle = borderGlow > 0.05 ? `rgba(0, 229, 255, ${0.35 + borderGlow * 0.65})` : 'rgba(0, 229, 255, 0.18)';
    ctx.lineWidth = 3 + borderGlow * 4;
    ctx.strokeRect(2, 2, width - 4, height - 4);
    if (borderGlow > 0.05) {
        const wg = ctx.createRadialGradient(borderTouchPos.x, borderTouchPos.y, 4, borderTouchPos.x, borderTouchPos.y, 120);
        wg.addColorStop(0, `rgba(0, 229, 255, ${borderGlow * 0.55})`);
        wg.addColorStop(1, 'transparent');
        ctx.fillStyle = wg;
        ctx.fillRect(0, 0, width, height);
    }

    // 6. Buracos Negros (Estilo Interestelar)
    for (let p of portals) {
        ctx.save();
        ctx.translate(p.x, p.y);

        // Glow gravitacional externo
        const gOut = ctx.createRadialGradient(0, 0, p.r * 0.6, 0, 0, p.r * 2.2);
        gOut.addColorStop(0, p.glow);
        gOut.addColorStop(1, 'transparent');
        ctx.fillStyle = gOut;
        ctx.beginPath(); ctx.arc(0, 0, p.r * 2.2, 0, Math.PI * 2); ctx.fill();

        // Disco de acreção inclinado
        ctx.save();
        ctx.rotate(-0.28);
        const disk = ctx.createLinearGradient(-p.r*2.1, 0, p.r*2.1, 0);
        disk.addColorStop(0, 'transparent');
        disk.addColorStop(0.25, p.ring2);
        disk.addColorStop(0.5, '#ffffff');
        disk.addColorStop(0.75, p.ring1);
        disk.addColorStop(1, 'transparent');
        ctx.strokeStyle = disk;
        ctx.lineWidth = 6;
        ctx.beginPath(); ctx.ellipse(0, 0, p.r * 1.9, p.r * 0.42, 0, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();

        // Horizonte de eventos (Negro absoluto + anel de fótons)
        ctx.fillStyle = '#000000';
        ctx.beginPath(); ctx.arc(0, 0, p.r * 0.88, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = p.ring1;
        ctx.lineWidth = 2.2;
        ctx.beginPath(); ctx.arc(0, 0, p.r * 0.9, 0, Math.PI * 2); ctx.stroke();

        // Arco giratório interno
        ctx.rotate(now * 0.0022);
        ctx.strokeStyle = p.ring2;
        ctx.lineWidth = 1.6;
        ctx.setLineDash([14, 12]);
        ctx.beginPath(); ctx.arc(0, 0, p.r * 1.08, 0, Math.PI * 2); ctx.stroke();
        ctx.restore();
    }

    // 7. Coletáveis Realistas
    for (let c of collectibles) {
        ctx.save();
        ctx.translate(c.x, c.y);
        if (c.type === 'STAR') {
            const g = ctx.createRadialGradient(0, 0, 1, 0, 0, c.r * 2.1);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.3, '#80d8ff');
            g.addColorStop(1, 'transparent');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 2.1, 0, Math.PI * 2); ctx.fill();
            ctx.fillStyle = '#fff';
            ctx.beginPath(); ctx.arc(0, 0, 3.8, 0, Math.PI * 2); ctx.fill();
        } else if (c.type === 'PLANET') {
            const pal = c.planetPalette;
            // Atmosfera
            const atm = ctx.createRadialGradient(0, 0, c.r * 0.7, 0, 0, c.r * 1.45);
            atm.addColorStop(0, pal.atm);
            atm.addColorStop(1, 'transparent');
            ctx.fillStyle = atm;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 1.45, 0, Math.PI * 2); ctx.fill();

            // Metade traseira do anel
            ctx.save();
            ctx.rotate(0.35);
            ctx.strokeStyle = pal.ring;
            ctx.lineWidth = 4;
            ctx.beginPath(); ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.45, 0, Math.PI, Math.PI * 2); ctx.stroke();
            ctx.restore();

            // Esfera 3D com iluminação direcional e terminador
            const g = ctx.createRadialGradient(-c.r*0.35, -c.r*0.35, 1.5, 0, 0, c.r);
            g.addColorStop(0, pal.light);
            g.addColorStop(0.55, pal.mid);
            g.addColorStop(1, pal.dark);
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 0.95, 0, Math.PI * 2); ctx.fill();

            // Metade frontal do anel
            ctx.save();
            ctx.rotate(0.35);
            ctx.strokeStyle = pal.ring;
            ctx.lineWidth = 4;
            ctx.beginPath(); ctx.ellipse(0, 0, c.r * 1.85, c.r * 0.45, 0, 0, Math.PI); ctx.stroke();
            ctx.restore();
        } else if (c.type === 'CRYSTAL') {
            ctx.rotate(c.angle);
            const g = ctx.createRadialGradient(0, 0, 2, 0, 0, c.r * 1.8);
            g.addColorStop(0, 'rgba(255,255,255,0.95)');
            g.addColorStop(0.4, 'rgba(213, 0, 249, 0.65)');
            g.addColorStop(1, 'transparent');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 1.8, 0, Math.PI * 2); ctx.fill();

            // Facetas 3D
            ctx.fillStyle = '#e040fb';
            ctx.beginPath();
            ctx.moveTo(0, -c.r * 1.25); ctx.lineTo(c.r * 0.85, 0); ctx.lineTo(0, c.r * 1.25); ctx.lineTo(-c.r * 0.85, 0);
            ctx.closePath(); ctx.fill();
            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.moveTo(0, -c.r * 1.25); ctx.lineTo(c.r * 0.42, -c.r * 0.1); ctx.lineTo(0, c.r * 0.2); ctx.lineTo(-c.r * 0.42, -c.r * 0.1);
            ctx.closePath(); ctx.fill();
        }
        ctx.restore();
    }

    // 8. Asteroides com Crateras e Relevo
    for (let a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        const g = ctx.createRadialGradient(-a.r*0.35, -a.r*0.35, 2, 0, 0, a.r);
        g.addColorStop(0, '#b0bec5');
        g.addColorStop(0.45, '#546e7a');
        g.addColorStop(1, '#101518');
        ctx.fillStyle = g;
        ctx.strokeStyle = 'rgba(255,255,255,0.18)';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        for (let i = 0; i < a.vertices.length; i++) {
            const ang = (i / a.vertices.length) * Math.PI * 2;
            const rad = a.r * a.vertices[i];
            if (i === 0) ctx.moveTo(Math.cos(ang)*rad, Math.sin(ang)*rad);
            else ctx.lineTo(Math.cos(ang)*rad, Math.sin(ang)*rad);
        }
        ctx.closePath(); ctx.fill(); ctx.stroke();

        // Crateras sombreadas
        for (let cr of a.craters) {
            ctx.fillStyle = 'rgba(0,0,0,0.42)';
            ctx.beginPath(); ctx.arc(cr.ox, cr.oy, cr.cr, 0, Math.PI * 2); ctx.fill();
            ctx.strokeStyle = 'rgba(255,255,255,0.12)';
            ctx.lineWidth = 0.8;
            ctx.stroke();
        }
        ctx.restore();
    }

    // 9. Cobra 3D com Aura, Reflexo Especular e Onda de Choque
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const t = i / snake.length;
        const r = snakeRadius * (1 - t * 0.48);
        const isPulse = (pulseWave >= 0 && Math.abs(t - pulseWave) < 0.085);

        let core = activeEffect === 'INVINCIBLE' ? '#ffea00' : (isPulse ? '#ffffff' : '#00e5ff');
        let mid = activeEffect === 'INVINCIBLE' ? '#ff9100' : (isPulse ? '#80d8ff' : '#006064');
        let dark = '#00171a';

        // Aura suave nos segmentos da frente
        if (i < 16 || isPulse) {
            ctx.fillStyle = isPulse ? 'rgba(255,255,255,0.22)' : (activeEffect === 'INVINCIBLE' ? 'rgba(255,234,0,0.16)' : 'rgba(0,229,255,0.11)');
            ctx.beginPath(); ctx.arc(seg.x, seg.y, r * 1.9, 0, Math.PI * 2); ctx.fill();
        }

        // Corpo com gradiente 3D e luz especular
        const g = ctx.createRadialGradient(seg.x - r*0.32, seg.y - r*0.32, r*0.08, seg.x, seg.y, r);
        g.addColorStop(0, '#ffffff');
        g.addColorStop(0.28, core);
        g.addColorStop(0.75, mid);
        g.addColorStop(1, dark);
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(seg.x, seg.y, r, 0, Math.PI * 2); ctx.fill();
    }

    // Cabeça Esculpida com Sensores Luminosos
    if (snake.length > 0) {
        const h = snake[0];
        ctx.save();
        ctx.translate(h.x, h.y);
        ctx.rotate(currentAngle);
        ctx.fillStyle = '#e0f7fa';
        ctx.shadowColor = activeEffect === 'INVINCIBLE' ? '#ffea00' : '#00e5ff';
        ctx.shadowBlur = 12;
        ctx.beginPath(); ctx.arc(4.5, -4.5, 2.8, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(4.5, 4.5, 2.8, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
    }

    // 10. Partículas e Faíscas do Campo de Força
    for (let p of particles) {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2); ctx.fill();
    }
    for (let sp of sparks) {
        ctx.globalAlpha = Math.max(0, sp.life);
        ctx.strokeStyle = sp.color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(sp.x, sp.y);
        ctx.lineTo(sp.x - sp.vx * 0.04, sp.y - sp.vy * 0.04);
        ctx.stroke();
    }
    ctx.globalAlpha = 1;
}
</script>
</body>
</html>
"""

components.html(game_html, height=880, scrolling=False)
