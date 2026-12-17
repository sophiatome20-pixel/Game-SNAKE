import streamlit as st
import streamlit.components.v1 as components

# Configuração da página Streamlit
st.set_page_config(
    page_title="Cosmic Serpent 3D",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilo CSS para remover margens extras do Streamlit e imergir no espaço
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
            max-width: 100%;
        }
        header {visibility: hidden;}
        footer {visibility: hidden;}
        body {
            background-color: #02030a;
            color: #e0f7ff;
            overflow: hidden;
        }
        .stApp {
            background-color: #02030a;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Aplicação do Jogo em HTML5/Canvas/JS 3D-Fake (Shaders/Lighting/Parallax/Particles)
GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
        touch-action: none;
    }
    body {
        background: #02030a;
        display: flex;
        justify-content: center;
        align-items: center;
        height: 92vh;
        width: 100%;
        overflow: hidden;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    #game-container {
        position: relative;
        width: 100%;
        height: 100%;
        max-width: 1200px;
        max-height: 750px;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 0 40px rgba(0, 212, 255, 0.15);
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
    }
    /* HUD Superior */
    #hud {
        position: absolute;
        top: 16px;
        left: 20px;
        right: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(6, 12, 32, 0.65);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(0, 240, 255, 0.3);
        padding: 8px 18px;
        border-radius: 8px;
        color: #fff;
        font-weight: 600;
        letter-spacing: 1px;
        text-shadow: 0 0 8px rgba(0, 240, 255, 0.6);
        box-shadow: 0 4px 15px rgba(0,0,0,0.5);
    }
    .hud-value {
        color: #00f0ff;
        font-size: 1.25rem;
        margin-left: 6px;
    }
    #status-effects {
        display: flex;
        gap: 10px;
    }
    .badge {
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: bold;
        text-transform: uppercase;
        animation: pulse 1s infinite alternate;
    }
    .badge-slow {
        background: rgba(0, 180, 255, 0.25);
        border: 1px solid #00b4ff;
        color: #7ee2ff;
    }
    .badge-invincible {
        background: rgba(255, 190, 0, 0.25);
        border: 1px solid #ffbe00;
        color: #ffe270;
    }
    @keyframes pulse {
        from { opacity: 0.7; transform: scale(0.98); }
        to { opacity: 1; transform: scale(1.03); }
    }
    /* Tela de Game Over */
    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(2, 4, 14, 0.78);
        backdrop-filter: blur(6px);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        z-index: 20;
        color: #fff;
        text-align: center;
    }
    #overlay h1 {
        font-size: 3rem;
        letter-spacing: 4px;
        color: #ff4d6d;
        text-shadow: 0 0 20px rgba(255, 77, 109, 0.8);
        margin-bottom: 10px;
    }
    #overlay p {
        font-size: 1.3rem;
        color: #c8e6ff;
        margin-bottom: 25px;
    }
    #restart-btn {
        background: linear-gradient(135deg, #00c6ff, #0072ff);
        color: white;
        border: none;
        padding: 14px 36px;
        font-size: 1.15rem;
        font-weight: bold;
        letter-spacing: 1.5px;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(0, 198, 255, 0.5);
        transition: all 0.2s ease;
    }
    #restart-btn:hover {
        transform: scale(1.06);
        box-shadow: 0 0 35px rgba(0, 198, 255, 0.85);
    }
</style>
</head>
<body>
<div id="game-container">
    <div id="hud">
        <div class="hud-box">PLACAR: <span id="score" class="hud-value">0</span></div>
        <div id="status-effects"></div>
        <div class="hud-box">RECORDE: <span id="highscore" class="hud-value">0</span></div>
    </div>
    <canvas id="gameCanvas"></canvas>
    <div id="overlay">
        <h1>FIM DE JOGO</h1>
        <p id="final-score">Pontuação Final: 0</p>
        <button id="restart-btn">REINICIAR MISSÃO</button>
    </div>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const highscoreEl = document.getElementById('highscore');
const statusEl = document.getElementById('status-effects');
const overlay = document.getElementById('overlay');
const finalScoreEl = document.getElementById('final-score');
const restartBtn = document.getElementById('restart-btn');

// Armazenamento Local (Recorde)
let highScore = localStorage.getItem('cosmicSnakeHighScore') ? parseInt(localStorage.getItem('cosmicSnakeHighScore')) : 0;
highscoreEl.innerText = highScore;

// Dimensões responsivas
let W, H;
function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    W = canvas.width = rect.width;
    H = canvas.height = rect.height;
}
window.addEventListener('resize', resize);
resize();

// Estado do Jogo
let gameOver = false;
let score = 0;
let baseSpeed = 2.6;
let currentSpeed = baseSpeed;
let pointer = { x: W / 2 + 100, y: H / 2 };
let cameraOffset = { x: 0, y: 0 };

// Efeitos Temporários
let slowMoTimer = 0;
let invincibleTimer = 0;

// Cobra (segmentos contínuos com física suave)
let snake = [];
let targetLength = 22;
const segmentSpacing = 6;
let snakeAngle = 0;
let pulseWaves = []; // Ondas de choque de brilho que percorrem o corpo

// Cenário: Estrelas Parallax e Nebulosas
const stars = [];
const nebulae = [
    { x: 0.2, y: 0.3, r: 280, color: 'rgba(110, 40, 200, 0.14)' },
    { x: 0.8, y: 0.25, r: 320, color: 'rgba(0, 110, 220, 0.13)' },
    { x: 0.5, y: 0.75, r: 300, color: 'rgba(200, 30, 140, 0.11)' }
];

for (let i = 0; i < 180; i++) {
    stars.push({
        x: Math.random() * 2000,
        y: Math.random() * 1400,
        size: Math.random() * 2.2 + 0.4,
        depth: Math.random() * 0.6 + 0.15,
        alpha: Math.random() * 0.7 + 0.3,
        twinkle: Math.random() * 0.03 + 0.005
    });
}

// Coletáveis, Portais, Asteroides e Partículas
let collectibles = [];
let portals = [];
let asteroids = [];
let particles = [];
let wallSparks = [];

// Inicialização
function initGame() {
    gameOver = false;
    score = 0;
    scoreEl.innerText = score;
    baseSpeed = 2.6;
    currentSpeed = baseSpeed;
    slowMoTimer = 0;
    invincibleTimer = 0;
    overlay.style.display = 'none';

    snake = [];
    targetLength = 22;
    const startX = W / 2;
    const startY = H / 2;
    snakeAngle = 0;
    pointer = { x: startX + 120, y: startY };

    for (let i = 0; i < targetLength; i++) {
        snake.push({ x: startX - i * segmentSpacing, y: startY });
    }

    collectibles = [];
    asteroids = [];
    particles = [];
    pulseWaves = [];
    wallSparks = [];

    // Criar par de Buracos Negros (Portais)
    portals = [
        { x: W * 0.22, y: H * 0.28, r: 22, angle: 0, color: '#a855f7' },
        { x: W * 0.78, y: H * 0.72, r: 22, angle: 0, color: '#06b6d4' }
    ];
    portalCooldown = 0;

    // Spawn inicial de itens
    for (let i = 0; i < 4; i++) spawnCollectible();
}

let portalCooldown = 0;

// Gerar itens variados
function spawnCollectible() {
    const rand = Math.random();
    let type = 'star'; // Comum (1 pt)
    let points = 1;
    let radius = 10;

    if (rand > 0.88) {
        type = 'crystal'; // Núcleo de plasma (2 pts + bônus)
        points = 2;
        radius = 14;
    } else if (rand > 0.65) {
        type = 'planet'; // Planeta com anel (3 pts)
        points = 3;
        radius = 16;
    }

    const margin = 60;
    let x = margin + Math.random() * (W - margin * 2);
    let y = margin + Math.random() * (H - margin * 2);

    collectibles.push({
        x, y, type, points, radius,
        phase: Math.random() * Math.PI * 2,
        bonus: Math.random() > 0.5 ? 'slow' : 'invincible'
    });
}

// Gerar Asteroides conforme evolução do placar
function spawnAsteroid() {
    const side = Math.floor(Math.random() * 4);
    let x, y, vx, vy;
    const speed = 0.35 + Math.random() * 0.45;
    if (side === 0) { x = -30; y = Math.random() * H; vx = speed; vy = (Math.random() - 0.5) * speed; }
    else if (side === 1) { x = W + 30; y = Math.random() * H; vx = -speed; vy = (Math.random() - 0.5) * speed; }
    else if (side === 2) { x = Math.random() * W; y = -30; vx = (Math.random() - 0.5) * speed; vy = speed; }
    else { x = Math.random() * W; y = H + 30; vx = (Math.random() - 0.5) * speed; vy = -speed; }

    asteroids.push({
        x, y, vx, vy,
        r: 16 + Math.random() * 14,
        rot: Math.random() * Math.PI * 2,
        rotSpeed: (Math.random() - 0.5) * 0.02
    });
}

// Partículas de explosão/onda de choque
function createParticles(x, y, color, count = 18) {
    for (let i = 0; i < count; i++) {
        const angle = Math.random() * Math.PI * 2;
        const speed = 1.5 + Math.random() * 4;
        particles.push({
            x, y,
            vx: Math.cos(angle) * speed,
            vy: Math.sin(angle) * speed,
            life: 1,
            decay: 0.02 + Math.random() * 0.03,
            color,
            size: 2 + Math.random() * 3.5
        });
    }
}

// Entradas: Mouse e Touch
function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = clientX - rect.left;
    pointer.y = clientY - rect.top;
}

canvas.addEventListener('mousemove', e => updatePointer(e.clientX, e.clientY));
canvas.addEventListener('touchstart', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });
canvas.addEventListener('touchmove', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: true });

restartBtn.addEventListener('click', initGame);

// Loop de Atualização Lógica
function update() {
    if (gameOver) return;

    // Efeitos temporários
    if (slowMoTimer > 0) slowMoTimer--;
    if (invincibleTimer > 0) invincibleTimer--;
    if (portalCooldown > 0) portalCooldown--;

    // Velocidade dinâmica
    const speedMultiplier = slowMoTimer > 0 ? 0.55 : 1.0;
    currentSpeed = (baseSpeed + Math.min(score * 0.06, 4.2)) * speedMultiplier;

    // Direção suave até o ponteiro/touch
    const head = snake[0];
    const dx = pointer.x - head.x;
    const dy = pointer.y - head.y;
    const desiredAngle = Math.atan2(dy, dx);

    let angleDiff = desiredAngle - snakeAngle;
    while (angleDiff > Math.PI) angleDiff -= Math.PI * 2;
    while (angleDiff < -Math.PI) angleDiff += Math.PI * 2;
    snakeAngle += angleDiff * 0.14;

    // Novo ponto da cabeça
    let newX = head.x + Math.cos(snakeAngle) * currentSpeed;
    let newY = head.y + Math.sin(snakeAngle) * currentSpeed;

    // Deslocamento Parallax
    cameraOffset.x -= Math.cos(snakeAngle) * currentSpeed * 0.2;
    cameraOffset.y -= Math.sin(snakeAngle) * currentSpeed * 0.2;

    // Anel de Contenção (Faíscas nas bordas + rebate suave)
    const borderMargin = 14;
    if (newX < borderMargin) {
        newX = borderMargin;
        createParticles(newX, newY, '#00f0ff', 4);
    } else if (newX > W - borderMargin) {
        newX = W - borderMargin;
        createParticles(newX, newY, '#00f0ff', 4);
    }
    if (newY < borderMargin) {
        newY = borderMargin;
        createParticles(newX, newY, '#00f0ff', 4);
    } else if (newY > H - borderMargin) {
        newY = H - borderMargin;
        createParticles(newX, newY, '#00f0ff', 4);
    }

    // Colisão com Buracos Negros (Portais)
    if (portalCooldown === 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            const dist = Math.hypot(newX - p.x, newY - p.y);
            if (dist < p.r + 8) {
                const other = portals[(i + 1) % portals.length];
                newX = other.x + Math.cos(snakeAngle) * (other.r + 14);
                newY = other.y + Math.sin(snakeAngle) * (other.r + 14);
                portalCooldown = 35;
                createParticles(p.x, p.y, p.color, 20);
                createParticles(other.x, other.y, other.color, 20);
                break;
            }
        }
    }

    snake.unshift({ x: newX, y: newY });
    while (snake.length > targetLength) {
        snake.pop();
    }

    // Onda de choque de brilho percorrendo o corpo
    for (let i = pulseWaves.length - 1; i >= 0; i--) {
        pulseWaves[i].pos += 1.4;
        if (pulseWaves[i].pos > snake.length + 10) pulseWaves.splice(i, 1);
    }

    // Colisão com Coletáveis
    for (let i = collectibles.length - 1; i >= 0; i--) {
        const c = collectibles[i];
        c.phase += 0.05;
        const dist = Math.hypot(head.x - c.x, head.y - c.y);
        if (dist < c.radius + 14) {
            score += c.points;
            scoreEl.innerText = score;
            if (score > highScore) {
                highScore = score;
                highscoreEl.innerText = highScore;
                localStorage.setItem('cosmicSnakeHighScore', highScore);
            }
            targetLength += 4 * c.points;
            pulseWaves.push({ pos: 0, color: c.type === 'crystal' ? '#ffbe00' : (c.type === 'planet' ? '#ff70a6' : '#00f0ff') });
            createParticles(c.x, c.y, c.type === 'crystal' ? '#ffbe00' : '#00f0ff', 22);

            if (c.type === 'crystal') {
                if (c.bonus === 'slow') slowMoTimer = 300;
                else invincibleTimer = 300;
            }

            collectibles.splice(i, 1);
            spawnCollectible();

            // Desbloquear asteroides a partir de 6 pontos
            if (score >= 6 && asteroids.length < Math.min(Math.floor(score / 6), 5)) {
                spawnAsteroid();
            }
        }
    }

    // Colisão consigo mesma (exceto se invencível)
    if (invincibleTimer === 0 && snake.length > 32) {
        for (let i = 26; i < snake.length; i += 2) {
            const seg = snake[i];
            if (Math.hypot(head.x - seg.x, head.y - seg.y) < 10) {
                triggerGameOver();
                break;
            }
        }
    }

    // Atualizar Asteroides
    for (let i = asteroids.length - 1; i >= 0; i--) {
        const a = asteroids[i];
        a.x += a.vx;
        a.y += a.vy;
        a.rot += a.rotSpeed;

        if (invincibleTimer === 0 && Math.hypot(head.x - a.x, head.y - a.y) < a.r + 8) {
            triggerGameOver();
        }
        if (a.x < -60 || a.x > W + 60 || a.y < -60 || a.y > H + 60) {
            asteroids.splice(i, 1);
            spawnAsteroid();
        }
    }

    // Atualizar partículas
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.x += p.vx;
        p.y += p.vy;
        p.life -= p.decay;
        if (p.life <= 0) particles.splice(i, 1);
    }

    // Atualizar badges de efeitos no HUD
    let badges = '';
    if (slowMoTimer > 0) badges += `<div class="badge badge-slow">Câmera Lenta (${Math.ceil(slowMoTimer / 60)}s)</div>`;
    if (invincibleTimer > 0) badges += `<div class="badge badge-invincible">Invencível (${Math.ceil(invincibleTimer / 60)}s)</div>`;
    statusEl.innerHTML = badges;
}

function triggerGameOver() {
    gameOver = true;
    createParticles(snake[0].x, snake[0].y, '#ff4d6d', 40);
    finalScoreEl.innerText = `Pontuação Final: ${score}`;
    overlay.style.display = 'flex';
}

// Renderização 3D Detalhada
function draw() {
    // Fundo azul-marinho espacial profundo
    const bgGrad = ctx.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, Math.max(W, H));
    bgGrad.addColorStop(0, '#070b24');
    bgGrad.addColorStop(1, '#010208');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Nebulosas suaves e translúcidas
    for (const n of nebulae) {
        const nx = n.x * W + (cameraOffset.x * 0.05) % 80;
        const ny = n.y * H + (cameraOffset.y * 0.05) % 80;
        const ng = ctx.createRadialGradient(nx, ny, 10, nx, ny, n.r);
        ng.addColorStop(0, n.color);
        ng.addColorStop(1, 'transparent');
        ctx.fillStyle = ng;
        ctx.beginPath();
        ctx.arc(nx, ny, n.r, 0, Math.PI * 2);
        ctx.fill();
    }

    // Estrelas com Parallax
    for (const s of stars) {
        s.alpha += Math.sin(Date.now() * s.twinkle) * 0.01;
        let sx = (s.x + cameraOffset.x * s.depth) % W;
        let sy = (s.y + cameraOffset.y * s.depth) % H;
        if (sx < 0) sx += W;
        if (sy < 0) sy += H;
        ctx.fillStyle = `rgba(220, 240, 255, ${Math.max(0.15, Math.min(1, s.alpha))})`;
        ctx.beginPath();
        ctx.arc(sx, sy, s.size, 0, Math.PI * 2);
        ctx.fill();
    }

    // Grade Holográfica (Mapa Estelar)
    ctx.strokeStyle = 'rgba(0, 240, 255, 0.06)';
    ctx.lineWidth = 1;
    const gridSize = 60;
    const offX = (cameraOffset.x * 0.25) % gridSize;
    const offY = (cameraOffset.y * 0.25) % gridSize;
    for (let x = offX; x < W; x += gridSize) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = offY; y < H; y += gridSize) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }

    // Anel de Contenção (Bordas em campo de força)
    ctx.strokeStyle = 'rgba(0, 220, 255, 0.45)';
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, W - 4, H - 4);

    // Portais / Buracos Negros
    for (const p of portals) {
        p.angle += 0.04;
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.angle);
        const pg = ctx.createRadialGradient(0, 0, 5, 0, 0, p.r * 1.8);
        pg.addColorStop(0, '#000');
        pg.addColorStop(0.5, p.color);
        pg.addColorStop(1, 'transparent');
        ctx.fillStyle = pg;
        ctx.beginPath();
        ctx.arc(0, 0, p.r * 1.8, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.setLineDash([8, 6]);
        ctx.beginPath();
        ctx.arc(0, 0, p.r, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
    }

    // Asteroides 3D
    for (const a of asteroids) {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rot);
        const ag = ctx.createRadialGradient(-a.r * 0.3, -a.r * 0.3, 2, 0, 0, a.r);
        ag.addColorStop(0, '#9aa5b4');
        ag.addColorStop(0.6, '#4b5563');
        ag.addColorStop(1, '#1f2937');
        ctx.fillStyle = ag;
        ctx.beginPath();
        ctx.arc(0, 0, a.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,255,255,0.2)';
        ctx.lineWidth = 1.5;
        ctx.stroke();
        ctx.restore();
    }

    // Coletáveis (Estrela, Planeta com anel, Cristal de Plasma)
    for (const c of collectibles) {
        const pulse = Math.sin(c.phase) * 2.5;
        ctx.save();
        ctx.translate(c.x, c.y);

        if (c.type === 'star') {
            const sg = ctx.createRadialGradient(0, 0, 1, 0, 0, c.radius + pulse + 6);
            sg.addColorStop(0, '#fff');
            sg.addColorStop(0.4, '#00f0ff');
            sg.addColorStop(1, 'transparent');
            ctx.fillStyle = sg;
            ctx.beginPath();
            ctx.arc(0, 0, c.radius + pulse + 6, 0, Math.PI * 2);
            ctx.fill();
        } else if (c.type === 'planet') {
            // Anel do planeta
            ctx.save();
            ctx.rotate(-0.4);
            ctx.strokeStyle = 'rgba(255, 190, 220, 0.7)';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.ellipse(0, 0, c.radius * 1.6, c.radius * 0.45, 0, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
            // Esfera 3D
            const plg = ctx.createRadialGradient(-4, -4, 2, 0, 0, c.radius);
            plg.addColorStop(0, '#ffd6e0');
            plg.addColorStop(0.5, '#ff4d94');
            plg.addColorStop(1, '#3d0028');
            ctx.fillStyle = plg;
            ctx.beginPath();
            ctx.arc(0, 0, c.radius, 0, Math.PI * 2);
            ctx.fill();
        } else {
            // Cristal de Energia / Núcleo de Plasma
            ctx.rotate(c.phase * 0.5);
            const cg = ctx.createRadialGradient(0, 0, 2, 0, 0, c.radius + pulse + 8);
            cg.addColorStop(0, '#ffffff');
            cg.addColorStop(0.4, '#ffbe00');
            cg.addColorStop(1, 'transparent');
            ctx.fillStyle = cg;
            ctx.beginPath();
            ctx.arc(0, 0, c.radius + pulse + 8, 0, Math.PI * 2);
            ctx.fill();

            ctx.fillStyle = '#fff5c2';
            ctx.beginPath();
            ctx.moveTo(0, -c.radius);
            ctx.lineTo(c.radius * 0.8, 0);
            ctx.lineTo(0, c.radius);
            ctx.lineTo(-c.radius * 0.8, 0);
            ctx.closePath();
            ctx.fill();
        }
        ctx.restore();
    }

    // Cobra 3D com iluminação volumétrica e onda de choque
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const ratio = i / snake.length;
        const radius = Math.max(4, (1 - ratio * 0.55) * 13);

        // Checar se uma onda de choque está passando neste segmento
        let waveColor = null;
        for (const w of pulseWaves) {
            if (Math.abs(i - w.pos) < 5) {
                waveColor = w.color;
                break;
            }
        }

        const sg = ctx.createRadialGradient(seg.x - radius * 0.3, seg.y - radius * 0.3, 1, seg.x, seg.y, radius);
        if (waveColor) {
            sg.addColorStop(0, '#ffffff');
            sg.addColorStop(0.5, waveColor);
            sg.addColorStop(1, '#002244');
        } else if (invincibleTimer > 0) {
            sg.addColorStop(0, '#fff7cc');
            sg.addColorStop(0.5, '#ffbe00');
            sg.addColorStop(1, '#663c00');
        } else {
            sg.addColorStop(0, '#b3f5ff');
            sg.addColorStop(0.45, '#00aaff');
            sg.addColorStop(1, '#002255');
        }

        ctx.fillStyle = sg;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();

        // Olhos brilhantes na cabeça
        if (i === 0) {
            ctx.save();
            ctx.translate(seg.x, seg.y);
            ctx.rotate(snakeAngle);
            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.arc(5, -5, 3, 0, Math.PI * 2);
            ctx.arc(5, 5, 3, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }
    }

    // Partículas
    for (const p of particles) {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
    }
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

# Renderiza o jogo no Streamlit
components.html(GAME_HTML, height=760, scrolling=False)
