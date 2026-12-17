# app.py
# Jogo: Cosmic Snake Labirinto 3D
# Arquitetura: Streamlit (Container/UI) + Motor Gráfico HTML5 Canvas 3D/Parallax (60 FPS, Mouse/Touch)
# Como executar localmente: pip install streamlit && streamlit run app.py

import streamlit as st
import streamlit.components.v1 as components

# Configuração da Página (Armazenamento/Estado da janela)
st.set_page_config(
    page_title="Cosmic Snake 3D - Labirinto do Universo",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS para remover margens e deixar o visual imersivo em tela cheia
st.markdown("""
    <style>
        .block-container {
            padding-top: 0.5rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
            max-width: 100%;
        }
        header, footer, #MainMenu { visibility: hidden; }
        body { background-color: #03040a; color: #e0f7fa; }
        .stApp { background-color: #03040a; }
    </style>
""", unsafe_allow_html=True)

# Motor do Jogo em Single-File (HTML + CSS + JS embutido no Streamlit)
# Inclui:
# - Entradas: Mouse e Touch (Mobile)
# - Processos: Física de vetor contínuo, colisão, portais (Buracos Negros), Asteroides, Power-ups
# - Memória: Vetores de segmento, pool de partículas, estrelas em parallax, high score (localStorage)
# - Armazenamento: Recorde salvo no navegador
# - Saída: Renderização 3D ilusória com iluminação dinâmica, nebulosas e radar holográfico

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
        background-color: #020308;
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        color: #fff;
    }
    #game-container {
        position: relative;
        width: 100vw;
        height: 92vh;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    canvas {
        display: block;
        border-radius: 12px;
        box-shadow: 0 0 40px rgba(0, 229, 255, 0.15);
        touch-action: none;
        cursor: crosshair;
    }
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
        background: rgba(5, 12, 28, 0.65);
        border: 1px solid rgba(0, 229, 255, 0.35);
        backdrop-filter: blur(8px);
        padding: 10px 18px;
        border-radius: 10px;
        box-shadow: 0 0 15px rgba(0, 229, 255, 0.1);
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .score-label { font-size: 0.75rem; color: #80deea; text-transform: uppercase; letter-spacing: 1px; }
    .score-value { font-size: 1.5rem; font-weight: 700; color: #fff; text-shadow: 0 0 10px #00e5ff; }
    #powerup-badge {
        display: none;
        background: rgba(213, 0, 249, 0.25);
        border: 1px solid #ea80fc;
        color: #f3e5f5;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        text-shadow: 0 0 8px #d500f9;
        animation: pulse 1s infinite alternate;
    }
    @keyframes pulse { from { opacity: 0.7; } to { opacity: 1; } }

    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 12, 0.82);
        backdrop-filter: blur(6px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        text-align: center;
        border-radius: 12px;
        transition: opacity 0.3s ease;
    }
    #overlay h1 {
        font-size: 3rem;
        background: linear-gradient(90deg, #00e5ff, #d500f9, #ffea00);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
        letter-spacing: 2px;
        text-shadow: 0 0 30px rgba(0, 229, 255, 0.3);
    }
    #overlay p {
        color: #b0bec5;
        font-size: 1.05rem;
        max-width: 480px;
        margin-bottom: 24px;
        line-height: 1.5;
    }
    .legend {
        display: flex;
        gap: 18px;
        margin-bottom: 28px;
        font-size: 0.85rem;
        color: #cfd8dc;
        flex-wrap: wrap;
        justify-content: center;
    }
    .legend-item { display: flex; align-items: center; gap: 6px; }
    .dot { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }

    button {
        background: linear-gradient(135deg, #00b0ff, #651fff);
        color: white;
        border: none;
        padding: 14px 40px;
        font-size: 1.15rem;
        font-weight: 700;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(0, 176, 255, 0.5);
        letter-spacing: 1px;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
        text-transform: uppercase;
    }
    button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 35px rgba(101, 31, 255, 0.8);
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
            <div style="border-left: 1px solid rgba(255,255,255,0.15); padding-left: 15px;">
                <div class="score-label">Recorde</div>
                <div class="score-value" id="highscore" style="color: #ffea00;">0</div>
            </div>
        </div>
        <div id="powerup-badge">⚡ Nível de Energia</div>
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
            Controle a serpente estelar com o <b>mouse</b> ou <b>toque na tela</b>.<br>
            Colete elementos cósmicos, atravesse buracos negros e desvie dos asteroides e do seu próprio rastro.
        </p>
        <div class="legend">
            <div class="legend-item"><span class="dot" style="background:#fff; box-shadow:0 0 8px #00e5ff;"></span> Estrela (+1)</div>
            <div class="legend-item"><span class="dot" style="background:#ff9100; box-shadow:0 0 8px #ff9100;"></span> Planeta (+3)</div>
            <div class="legend-item"><span class="dot" style="background:#ea80fc; box-shadow:0 0 8px #d500f9;"></span> Cristal de Plasma (Bônus)</div>
            <div class="legend-item"><span class="dot" style="background:#000; border:2px solid #00e5ff;"></span> Portal</div>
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

// Armazenamento (Recorde local)
let highScore = parseInt(localStorage.getItem('cosmicSnakeHighScore')) || 0;
highscoreEl.innerText = highScore;

// Dimensões responsivas
let width, height;
function resize() {
    width = Math.min(window.innerWidth - 20, 1400);
    height = Math.min(window.innerHeight * 0.90, 820);
    canvas.width = width;
    canvas.height = height;
}
window.addEventListener('resize', resize);
resize();

// Variáveis de Estado (Memória)
let gameState = 'MENU'; // MENU, PLAYING, GAMEOVER
let score = 0;
let level = 1;
let animFrameId;
let lastTime = 0;
let pulseWave = -1; // Onda de choque ao comer
let pulseProgress = 0;

// Efeitos temporários
let activeEffect = null; // 'SLOW' ou 'INVINCIBLE'
let effectTimer = 0;

// Cobra (Posições contínuas em 2D com ilusão 3D)
let snake = [];
let snakeLength = 140; // Comprimento em pixels
let headPos = { x: 0, y: 0 };
let targetPos = { x: 0, y: 0 };
let currentAngle = 0;
let baseSpeed = 160; // px/s (lenta no início)
let speed = 160;
const snakeRadius = 11;
let portalCooldown = 0;

// Cenário e Atmosfera (Parallax)
const stars = [];
const nebulae = [];
const particles = [];
let collectibles = [];
let portals = [];
let asteroids = [];
let borderGlow = 0;

// Inicializar Fundo (Estrelas em camadas + Nebulosas)
function initUniverse() {
    stars.length = 0;
    for (let i = 0; i < 200; i++) {
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            z: Math.random() * 2 + 0.5, // Profundidade (parallax)
            size: Math.random() * 2.2 + 0.4,
            alpha: Math.random() * 0.8 + 0.2,
            twinkle: Math.random() * Math.PI * 2
        });
    }
    nebulae.length = 0;
    const colors = ['rgba(124, 77, 255, 0.14)', 'rgba(0, 184, 212, 0.12)', 'rgba(213, 0, 249, 0.11)', 'rgba(41, 98, 255, 0.10)'];
    for (let i = 0; i < 6; i++) {
        nebulae.push({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 220 + 160,
            color: colors[i % colors.length]
        });
    }
}

// Criar Buracos Negros (Par de Portais)
function initPortals() {
    portals = [
        { x: width * 0.22, y: height * 0.28, r: 28, color: '#00e5ff' },
        { x: width * 0.78, y: height * 0.72, r: 28, color: '#d500f9' }
    ];
}

// Criar Itens Coletáveis
function spawnCollectible() {
    const rand = Math.random();
    let type = 'STAR'; // Comum (+1)
    let points = 1;
    let r = 10;

    if (rand > 0.84) {
        type = 'CRYSTAL'; // Núcleo de plasma (bônus)
        points = 2;
        r = 13;
    } else if (rand > 0.60) {
        type = 'PLANET'; // Planeta com anéis (+3)
        points = 3;
        r = 15;
    }

    let x, y, valid;
    let attempts = 0;
    do {
        valid = true;
        x = Math.random() * (width - 100) + 50;
        y = Math.random() * (height - 100) + 50;
        // Evitar portais
        for (let p of portals) {
            if (Math.hypot(x - p.x, y - p.y) < 75) valid = false;
        }
        attempts++;
    } while (!valid && attempts < 20);

    collectibles.push({
        x, y, r, type, points,
        angle: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 2
    });
}

// Criar Asteroides nas fases mais avançadas
function spawnAsteroid() {
    const edge = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const speedAst = 30 + Math.random() * 35;
    if (edge === 0) { x = -30; y = Math.random() * height; vx = speedAst; vy = (Math.random() - 0.5) * 30; }
    else if (edge === 1) { x = width + 30; y = Math.random() * height; vx = -speedAst; vy = (Math.random() - 0.5) * 30; }
    else if (edge === 2) { x = Math.random() * width; y = -30; vx = (Math.random() - 0.5) * 30; vy = speedAst; }
    else { x = Math.random() * width; y = height + 30; vx = (Math.random() - 0.5) * 30; vy = -speedAst; }

    asteroids.push({
        x, y, vx, vy,
        r: Math.random() * 14 + 14,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 1.5,
        vertices: Array.from({length: 8}, () => 0.75 + Math.random() * 0.45)
    });
}

// Sistema de Partículas (Feedback Visual)
function createParticles(x, y, color, count = 18) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const spd = Math.random() * 140 + 40;
        particles.push({
            x, y,
            vx: Math.cos(angle) * spd,
            vy: Math.sin(angle) * spd,
            life: 1.0,
            color,
            size: Math.random() * 3.5 + 1.5
        });
    }
}

// Resetar Jogo
function resetGame() {
    score = 0;
    level = 1;
    scoreEl.innerText = score;
    levelEl.innerText = level;
    activeEffect = null;
    effectTimer = 0;
    powerupBadge.style.display = 'none';

    headPos = { x: width / 2, y: height / 2 };
    targetPos = { x: width / 2 + 100, y: height / 2 };
    currentAngle = 0;
    baseSpeed = 160;
    speed = 160;
    snakeLength = 150;
    snake = [];
    for (let i = 0; i < 30; i++) {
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

// Entradas: Mouse e Touch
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

// Fim de Jogo
function triggerGameOver(reason) {
    gameState = 'GAMEOVER';
    if (score > highScore) {
        highScore = score;
        localStorage.setItem('cosmicSnakeHighScore', highScore);
        highscoreEl.innerText = highScore;
    }
    overlayTitle.innerText = 'FIM DE JOGO';
    overlayDesc.innerHTML = `${reason}<br><br><b style="color:#00e5ff; font-size:1.3rem;">Pontuação Final: ${score}</b>`;
    startBtn.innerText = 'Reiniciar Missão';
    overlay.style.display = 'flex';
}

// Loop Principal (Processos + Saída)
function gameLoop(now) {
    if (gameState !== 'PLAYING') return;
    const dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;

    update(dt);
    render(now);

    animFrameId = requestAnimationFrame(gameLoop);
}

function update(dt) {
    // 1. Efeitos Temporários
    if (activeEffect) {
        effectTimer -= dt;
        if (effectTimer <= 0) {
            activeEffect = null;
            powerupBadge.style.display = 'none';
        }
    }

    // 2. Direção e Movimento Suave (seguindo Mouse/Touch)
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

    // 3. Anel de Contenção (Campo de Força nas Bordas)
    const margin = 16;
    let nearWall = false;
    if (headPos.x < margin) { headPos.x = margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.x > width - margin) { headPos.x = width - margin; currentAngle = Math.PI - currentAngle; nearWall = true; }
    if (headPos.y < margin) { headPos.y = margin; currentAngle = -currentAngle; nearWall = true; }
    if (headPos.y > height - margin) { headPos.y = height - margin; currentAngle = -currentAngle; nearWall = true; }
    if (nearWall) {
        borderGlow = 1.0;
        createParticles(headPos.x, headPos.y, '#00e5ff', 6);
    }
    borderGlow = Math.max(0, borderGlow - dt * 2.5);

    // 4. Atualizar Corpo da Cobra
    snake.unshift({ x: headPos.x, y: headPos.y });
    let totalDist = 0;
    for (let i = 0; i < snake.length - 1; i++) {
        const segDist = Math.hypot(snake[i].x - snake[i+1].x, snake[i].y - snake[i+1].y);
        totalDist += segDist;
        if (totalDist > snakeLength) {
            snake.splice(i + 1);
            break;
        }
    }

    // 5. Buracos Negros (Teleporte mantendo impulso)
    if (portalCooldown > 0) portalCooldown -= dt;
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(headPos.x - p.x, headPos.y - p.y) < p.r) {
                const targetPortal = portals[(i + 1) % portals.length];
                headPos.x = targetPortal.x + Math.cos(currentAngle) * (targetPortal.r + 12);
                headPos.y = targetPortal.y + Math.sin(currentAngle) * (targetPortal.r + 12);
                portalCooldown = 1.2;
                createParticles(p.x, p.y, p.color, 20);
                createParticles(targetPortal.x, targetPortal.y, targetPortal.color, 20);
                break;
            }
        }
    }

    // 6. Colisão com ela mesma (ignora os primeiros segmentos próximos à cabeça)
    if (activeEffect !== 'INVINCIBLE' && snake.length > 26) {
        for (let i = 24; i < snake.length; i++) {
            // Ignorar segmentos imediatamente após um teleporte
            const dJump = Math.hypot(snake[i].x - snake[i-1].x, snake[i].y - snake[i-1].y);
            if (dJump > 80) continue;

            if (Math.hypot(headPos.x - snake[i].x, headPos.y - snake[i].y) < snakeRadius * 1.15) {
                createParticles(headPos.x, headPos.y, '#ff1744', 30);
                triggerGameOver('Você colidiu com seu próprio rastro estelar!');
                return;
            }
        }
    }

    // 7. Coleta de Itens
    for (let i = collectibles.length - 1; i >= 0; i--) {
        const c = collectibles[i];
        c.angle += c.rotSpeed * dt;
        if (Math.hypot(headPos.x - c.x, headPos.y - c.y) < snakeRadius + c.r + 4) {
            score += c.points;
            scoreEl.innerText = score;
            snakeLength += c.points * 18;
            baseSpeed = Math.min(340, baseSpeed + 3.5);

            // Onda de choque percorrendo o corpo
            pulseWave = 0;

            if (c.type === 'CRYSTAL') {
                const isSlow = Math.random() > 0.5;
                activeEffect = isSlow ? 'SLOW' : 'INVINCIBLE';
                effectTimer = 6.0;
                powerupBadge.innerText = isSlow ? '⏳ Câmera Lenta Ativa' : '🛡️ Invencibilidade Ativa';
                powerupBadge.style.display = 'block';
                createParticles(c.x, c.y, '#ea80fc', 25);
            } else if (c.type === 'PLANET') {
                createParticles(c.x, c.y, '#ff9100', 22);
            } else {
                createParticles(c.x, c.y, '#00e5ff', 15);
            }

            collectibles.splice(i, 1);
            spawnCollectible();

            // Progressão de Fase e Asteroides
            const newLevel = Math.floor(score / 10) + 1;
            if (newLevel > level) {
                level = newLevel;
                levelEl.innerText = level;
                if (level >= 2) spawnAsteroid();
            }
        }
    }

    // 8. Atualizar Asteroides (Fases Avançadas)
    if (level >= 2 && asteroids.length < Math.min(level, 6) && Math.random() < dt * 0.4) {
        spawnAsteroid();
    }
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const a = asteroids[i];
        a.x += a.vx * dt;
        a.y += a.vy * dt;
        a.rot += a.rotSpeed * dt;
        if (a.x < -60 || a.x > width + 60 || a.y < -60 || a.y > height + 60) {
            asteroids.splice(i, 1);
            continue;
        }
        if (activeEffect !== 'INVINCIBLE' && Math.hypot(headPos.x - a.x, headPos.y - a.y) < snakeRadius + a.r - 3) {
            createParticles(headPos.x, headPos.y, '#ff5722', 35);
            triggerGameOver('Colisão direta com um asteroide errante!');
            return;
        }
    }

    // 9. Onda de Brilho na Cobra
    if (pulseWave >= 0) {
        pulseWave += dt * 4.5;
        if (pulseWave > 1.2) pulseWave = -1;
    }

    // 10. Parallax das Estrelas
    const moveX = Math.cos(currentAngle) * speed * dt;
    const moveY = Math.sin(currentAngle) * speed * dt;
    for (let s of stars) {
        s.x -= moveX * 0.08 * s.z;
        s.y -= moveY * 0.08 * s.z;
        if (s.x < 0) s.x += width;
        if (s.x > width) s.x -= width;
        if (s.y < 0) s.y += height;
        if (s.y > height) s.y -= height;
    }

    // 11. Partículas
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.life -= dt * 1.8;
        if (p.life <= 0) particles.splice(i, 1);
    }
}

function render(now) {
    // Fundo Cósmico Profundo
    const bgGrad = ctx.createRadialGradient(width/2, height/2, 50, width/2, height/2, width * 0.8);
    bgGrad.addColorStop(0, '#070b1a');
    bgGrad.addColorStop(1, '#010206');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, width, height);

    // Nebulosas Suaves
    for (let n of nebulae) {
        const grad = ctx.createRadialGradient(n.x, n.y, 10, n.x, n.y, n.radius);
        grad.addColorStop(0, n.color);
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Grade Holográfica (Radar Estelar Sutil)
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.045)';
    ctx.lineWidth = 1;
    const gridSize = 60;
    for (let x = 0; x < width; x += gridSize) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke();
    }
    for (let y = 0; y < height; y += gridSize) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
    }

    // Estrelas em Parallax
    for (let s of stars) {
        const twinkle = 0.7 + 0.3 * Math.sin(now * 0.003 + s.twinkle);
        ctx.fillStyle = `rgba(255, 255, 255, ${s.alpha * twinkle})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2);
        ctx.fill();
    }

    // Anel de Contenção (Campo de Força)
    ctx.strokeStyle = borderGlow > 0.1
        ? `rgba(0, 229, 255, ${0.4 + borderGlow * 0.6})`
        : 'rgba(0, 229, 255, 0.25)';
    ctx.lineWidth = 4 + borderGlow * 4;
    ctx.strokeRect(2, 2, width - 4, height - 4);

    // Buracos Negros (Portais)
    for (let p of portals) {
        const grad = ctx.createRadialGradient(p.x, p.y, 4, p.x, p.y, p.r * 1.45);
        grad.addColorStop(0, '#000000');
        grad.addColorStop(0.55, '#090910');
        grad.addColorStop(0.75, p.color);
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r * 1.45, 0, Math.PI * 2);
        ctx.fill();

        // Anel de acreção girando
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(now * 0.002);
        ctx.strokeStyle = p.color;
        ctx.lineWidth = 2;
        ctx.setLineDash([12, 10]);
        ctx.beginPath();
        ctx.arc(0, 0, p.r * 0.95, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
    }

    // Itens Coletáveis 3D
    for (let c of collectibles) {
        ctx.save();
        ctx.translate(c.x, c.y);
        if (c.type === 'STAR') {
            const g = ctx.createRadialGradient(0, 0, 1, 0, 0, c.r * 1.5);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.4, '#00e5ff');
            g.addColorStop(1, 'transparent');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 1.5, 0, Math.PI * 2); ctx.fill();
        } else if (c.type === 'PLANET') {
            // Anel atrás
            ctx.rotate(0.4);
            ctx.strokeStyle = 'rgba(255, 209, 128, 0.75)';
            ctx.lineWidth = 3;
            ctx.beginPath(); ctx.ellipse(0, 0, c.r * 1.7, c.r * 0.45, 0, 0, Math.PI * 2); ctx.stroke();
            // Esfera 3D com sombreamento
            const g = ctx.createRadialGradient(-4, -4, 2, 0, 0, c.r);
            g.addColorStop(0, '#ffe0b2');
            g.addColorStop(0.6, '#ff9100');
            g.addColorStop(1, '#5d2600');
            ctx.fillStyle = g;
            ctx.beginPath(); ctx.arc(0, 0, c.r * 0.95, 0, Math.PI * 2); ctx.fill();
        } else if (c.type === 'CRYSTAL') {
            ctx.rotate(c.angle);
            const g = ctx.createRadialGradient(0, 0, 2, 0, 0, c.r * 1.6);
            g.addColorStop(0, '#ffffff');
            g.addColorStop(0.5, '#ea80fc');
            g.addColorStop(1, 'transparent');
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
    }

    // Asteroides 3D
    for (let a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        const g = ctx.createRadialGradient(-a.r*0.3, -a.r*0.3, 2, 0, 0, a.r);
        g.addColorStop(0, '#9e9e9e');
        g.addColorStop(0.6, '#424242');
        g.addColorStop(1, '#1a1a1a');
        ctx.fillStyle = g;
        ctx.strokeStyle = '#616161';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let i = 0; i < a.vertices.length; i++) {
            const ang = (i / a.vertices.length) * Math.PI * 2;
            const rad = a.r * a.vertices[i];
            if (i === 0) ctx.moveTo(Math.cos(ang)*rad, Math.sin(ang)*rad);
            else ctx.lineTo(Math.cos(ang)*rad, Math.sin(ang)*rad);
        }
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.restore();
    }

    // Cobra 3D com Iluminação e Onda de Choque
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const t = i / snake.length;
        const radius = snakeRadius * (1 - t * 0.45);

        // Verificar se a onda de brilho está neste segmento
        let isPulse = false;
        if (pulseWave >= 0 && Math.abs(t - pulseWave) < 0.08) isPulse = true;

        let baseColor = activeEffect === 'INVINCIBLE' ? '#ffea00' : (isPulse ? '#ffffff' : '#00e5ff');
        let darkColor = activeEffect === 'INVINCIBLE' ? '#f57f17' : '#00363a';

        const g = ctx.createRadialGradient(seg.x - radius*0.3, seg.y - radius*0.3, radius*0.1, seg.x, seg.y, radius);
        g.addColorStop(0, isPulse ? '#ffffff' : baseColor);
        g.addColorStop(0.7, baseColor);
        g.addColorStop(1, darkColor);

        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Olhos Estelares da Cobra
    if (snake.length > 0) {
        const h = snake[0];
        const ex1 = h.x + Math.cos(currentAngle + 0.55) * 6;
        const ey1 = h.y + Math.sin(currentAngle + 0.55) * 6;
        const ex2 = h.x + Math.cos(currentAngle - 0.55) * 6;
        const ey2 = h.y + Math.sin(currentAngle - 0.55) * 6;
        ctx.fillStyle = '#fff';
        ctx.beginPath(); ctx.arc(ex1, ey1, 2.8, 0, Math.PI*2); ctx.fill();
        ctx.beginPath(); ctx.arc(ex2, ey2, 2.8, 0, Math.PI*2); ctx.fill();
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

# Renderiza o jogo em tela cheia dentro do Streamlit
components.html(game_html, height=840, scrolling=False)
