import streamlit as st
import streamlit.components.v1 as components

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Cobrinha Galáctica",
    page_icon="🌌",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilo CSS para limpar margens e deixar o fundo espacial
st.markdown("""
    <style>
        .stApp {
            background-color: #050510;
            color: #ffffff;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h2 style='text-align: center; color: #a78bfa; margin-bottom: 0;'>🌌 Cobrinha Galáctica</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #94a3b8; font-size: 0.9rem;'>Use o mouse ou arraste o dedo na tela para guiar. Os buracos negros são portais!</p>", unsafe_allow_html=True)

# Motor do Jogo (HTML5 Canvas + JS embutido)
game_html = """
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
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        overflow: hidden;
        touch-action: none;
    }
    #hud {
        width: 100%;
        max-width: 650px;
        display: flex;
        justify-content: space-between;
        padding: 10px 15px;
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(139, 92, 246, 0.4);
        border-radius: 12px 12px 0 0;
        color: #f8fafc;
        font-size: 16px;
        font-weight: bold;
        backdrop-filter: blur(5px);
    }
    .score-val { color: #38bdf8; }
    .high-val { color: #fbbf24; }
    #game-container {
        position: relative;
        width: 100%;
        max-width: 650px;
        border: 2px solid rgba(139, 92, 246, 0.6);
        border-top: none;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
        box-shadow: 0 0 30px rgba(139, 92, 246, 0.3);
    }
    canvas {
        display: block;
        width: 100%;
        height: auto;
        background: #030014;
        cursor: crosshair;
    }
    #overlay {
        position: absolute;
        top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(3, 0, 20, 0.82);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        backdrop-filter: blur(4px);
    }
    #overlay h1 {
        color: #f43f5e;
        font-size: 2.5rem;
        margin-bottom: 10px;
        text-shadow: 0 0 15px rgba(244, 63, 94, 0.8);
    }
    #overlay p {
        color: #e2e8f0;
        font-size: 1.2rem;
        margin-bottom: 25px;
    }
    #restart-btn {
        padding: 12px 32px;
        font-size: 1.1rem;
        font-weight: bold;
        color: #fff;
        background: linear-gradient(135deg, #8b5cf6, #ec4899);
        border: none;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 20px rgba(236, 72, 153, 0.5);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    #restart-btn:hover {
        transform: scale(1.05);
        box-shadow: 0 0 25px rgba(236, 72, 153, 0.8);
    }
    #restart-btn:active {
        transform: scale(0.95);
    }
</style>
</head>
<body>

<div id="hud">
    <div>Placar: <span id="score" class="score-val">0</span></div>
    <div>Recorde: <span id="highScore" class="high-val">0</span></div>
</div>

<div id="game-container">
    <canvas id="gameCanvas" width="650" height="450"></canvas>
    <div id="overlay">
        <h1>FIM DE JOGO</h1>
        <p>Você coletou <span id="finalScore" style="color:#38bdf8; font-weight:bold;">0</span> frutas cósmicas!</p>
        <button id="restart-btn">Reiniciar Missão</button>
    </div>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const highScoreEl = document.getElementById('highScore');
const overlay = document.getElementById('overlay');
const finalScoreEl = document.getElementById('finalScore');
const restartBtn = document.getElementById('restart-btn');

// Armazenamento (Recorde via localStorage)
let highScore = parseInt(localStorage.getItem('galacticSnakeHighScore')) || 0;
highScoreEl.innerText = highScore;

// Configurações e Estado (Memória)
const FRUITS = ['🍎', '🍓', '🍇', '🍉', '🍒', '🍍', '🥝', '🍑', '🥭', '🍌'];
let score = 0;
let gameOver = false;
let speed = 2.0; // Velocidade inicial pequena
let targetAngle = 0;
let currentAngle = 0;
let snake = [];
let snakeLength = 15; // Tamanho inicial em segmentos
let segmentSpacing = 5;
let headRadius = 9;
let portalCooldown = 0;
let time = 0;

// Posição do mouse / touch
let pointer = { x: canvas.width / 2 + 100, y: canvas.height / 2, active: false };

// Buracos Negros (Portais interligados)
const portals = [
    { x: 110, y: 120, radius: 26, color: '#a855f7' },
    { x: canvas.width - 110, y: canvas.height - 120, radius: 26, color: '#38bdf8' }
];

// Estrelas do fundo de galáxia
const stars = Array.from({ length: 120 }, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    r: Math.random() * 1.8 + 0.3,
    alpha: Math.random(),
    speed: Math.random() * 0.02 + 0.005
}));

// Nebulosas fixas para dar profundidade
const nebulae = [
    { x: 180, y: 300, r: 220, color: 'rgba(88, 28, 135, 0.25)' },
    { x: 500, y: 130, r: 250, color: 'rgba(14, 116, 144, 0.22)' },
    { x: 350, y: 240, r: 200, color: 'rgba(190, 24, 93, 0.15)' }
];

let fruit = { x: 0, y: 0, emoji: '🍎', pulse: 0 };

function spawnFruit() {
    let valid = false;
    while (!valid) {
        fruit.x = 40 + Math.random() * (canvas.width - 80);
        fruit.y = 40 + Math.random() * (canvas.height - 80);
        valid = true;
        // Evita nascer em cima dos buracos negros
        for (let p of portals) {
            if (Math.hypot(fruit.x - p.x, fruit.y - p.y) < p.radius + 35) {
                valid = false;
            }
        }
    }
    fruit.emoji = FRUITS[Math.floor(Math.random() * FRUITS.length)];
}

function initGame() {
    score = 0;
    speed = 2.0;
    snakeLength = 18;
    gameOver = false;
    portalCooldown = 0;
    currentAngle = 0;
    targetAngle = 0;
    scoreEl.innerText = score;
    overlay.style.display = 'none';

    snake = [];
    const startX = canvas.width / 2;
    const startY = canvas.height / 2;
    for (let i = 0; i < snakeLength * segmentSpacing; i++) {
        snake.push({ x: startX - i, y: startY });
    }
    pointer.x = startX + 100;
    pointer.y = startY;
    spawnFruit();
}

// Entradas: Mouse e Touch Screen
function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    pointer.x = (clientX - rect.left) * scaleX;
    pointer.y = (clientY - rect.top) * scaleY;
    pointer.active = true;
}

canvas.addEventListener('mousemove', (e) => updatePointer(e.clientX, e.clientY));
canvas.addEventListener('touchstart', (e) => {
    e.preventDefault();
    updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: false });
canvas.addEventListener('touchmove', (e) => {
    e.preventDefault();
    updatePointer(e.touches[0].clientX, e.touches[0].clientY);
}, { passive: false });

restartBtn.addEventListener('click', initGame);

// Renderização da Galáxia
function drawBackground() {
    ctx.fillStyle = '#030014';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Nebulosas
    for (let n of nebulae) {
        const grad = ctx.createRadialGradient(n.x, n.y, 10, n.x, n.y, n.r);
        grad.addColorStop(0, n.color);
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, canvas.width, canvas.height);
    }

    // Estrelas cintilantes
    for (let s of stars) {
        s.alpha += s.speed;
        const opacity = 0.3 + Math.abs(Math.sin(s.alpha)) * 0.7;
        ctx.fillStyle = `rgba(255, 255, 255, ${opacity})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
    }
}

// Renderização dos Buracos Negros (Portais)
function drawPortals() {
    portals.forEach((p, idx) => {
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(time * (idx === 0 ? 1.5 : -1.5));

        // Disco de acreção luminoso
        const grad = ctx.createRadialGradient(0, 0, p.radius * 0.4, 0, 0, p.radius * 1.6);
        grad.addColorStop(0, '#000000');
        grad.addColorStop(0.55, p.color);
        grad.addColorStop(0.8, 'rgba(255, 255, 255, 0.3)');
        grad.addColorStop(1, 'transparent');
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(0, 0, p.radius * 1.6, 0, Math.PI * 2);
        ctx.fill();

        // Arcos de energia girando
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.5;
        ctx.globalAlpha = 0.6;
        for (let i = 0; i < 3; i++) {
            ctx.beginPath();
            ctx.arc(0, 0, p.radius * 0.9 + i * 4, i * 2, i * 2 + 1.2);
            ctx.stroke();
        }

        // Horizonte de eventos (Centro negro)
        ctx.globalAlpha = 1;
        ctx.fillStyle = '#000000';
        ctx.beginPath();
        ctx.arc(0, 0, p.radius * 0.55, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    });
}

// Processo principal do jogo
function update() {
    if (gameOver) return;
    time += 0.03;
    if (portalCooldown > 0) portalCooldown--;

    let head = { x: snake[0].x, y: snake[0].y };

    // Calcula ângulo em direção ao mouse/touch
    const dx = pointer.x - head.x;
    const dy = pointer.y - head.y;
    if (Math.hypot(dx, dy) > 8) {
        targetAngle = Math.atan2(dy, dx);
        let diff = targetAngle - currentAngle;
        while (diff < -Math.PI) diff += Math.PI * 2;
        while (diff > Math.PI) diff -= Math.PI * 2;
        currentAngle += diff * 0.16; // Curva suave
    }

    head.x += Math.cos(currentAngle) * speed;
    head.y += Math.sin(currentAngle) * speed;

    // Atravessar bordas da tela (sem obstáculos)
    if (head.x < 0) head.x = canvas.width;
    if (head.x > canvas.width) head.x = 0;
    if (head.y < 0) head.y = canvas.height;
    if (head.y > canvas.height) head.y = 0;

    // Teletransporte pelos Buracos Negros
    if (portalCooldown === 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];
            if (Math.hypot(head.x - p.x, head.y - p.y) < p.radius * 0.75) {
                const targetPortal = portals[(i + 1) % portals.length];
                head.x = targetPortal.x + Math.cos(currentAngle) * (targetPortal.radius + 10);
                head.y = targetPortal.y + Math.sin(currentAngle) * (targetPortal.radius + 10);
                portalCooldown = 35; // Evita loop infinito no portal
                break;
            }
        }
    }

    // Atualiza memória do corpo
    snake.unshift(head);
    const maxHistory = Math.floor(snakeLength * segmentSpacing);
    while (snake.length > maxHistory) {
        snake.pop();
    }

    // Colisão com a fruta
    if (Math.hypot(head.x - fruit.x, head.y - fruit.y) < headRadius + 15) {
        score += 1;
        scoreEl.innerText = score;
        if (score > highScore) {
            highScore = score;
            highScoreEl.innerText = highScore;
            localStorage.setItem('galacticSnakeHighScore', highScore);
        }
        snakeLength += 4; // Aumenta tamanho
        speed = Math.min(speed + 0.14, 7.5); // Aumenta velocidade gradualmente
        spawnFruit();
    }

    // Colisão com ela mesma (Game Over)
    for (let i = 30; i < snake.length; i += 3) {
        const seg = snake[i];
        // Ignora teleporte de borda/portal para não dar falso positivo
        if (Math.hypot(head.x - seg.x, head.y - seg.y) < headRadius * 1.1) {
            triggerGameOver();
            break;
        }
    }
}

function triggerGameOver() {
    gameOver = true;
    finalScoreEl.innerText = score;
    overlay.style.display = 'flex';
}

// Saída gráfica: Fruta e Cobrinha
function draw() {
    drawBackground();
    drawPortals();

    // Desenha fruta com brilho
    fruit.pulse += 0.08;
    const fScale = 1 + Math.sin(fruit.pulse) * 0.12;
    ctx.save();
    ctx.translate(fruit.x, fruit.y);
    ctx.scale(fScale, fScale);
    ctx.font = '24px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.shadowColor = '#fbbf24';
    ctx.shadowBlur = 15;
    ctx.fillText(fruit.emoji, 0, 0);
    ctx.restore();

    // Desenha o corpo da cobrinha (da cauda para a cabeça)
    for (let i = snake.length - 1; i >= 0; i -= 3) {
        const seg = snake[i];
        // Evita desenhar segmentos esticados na hora do portal
        if (i > 0 && Math.hypot(seg.x - snake[i - 1].x, seg.y - snake[i - 1].y) > 40) {
            continue;
        }
        const ratio = i / snake.length;
        const radius = headRadius * (1 - ratio * 0.45);
        const hue = 190 + ratio * 110; // Gradiente ciano -> roxo neon
        ctx.fillStyle = `hsl(${hue}, 90%, 60%)`;
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();
    }

    // Olhos na cabeça da cobrinha
    const head = snake[0];
    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(currentAngle);
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(4, -3.5, 2.6, 0, Math.PI * 2);
    ctx.arc(4, 3.5, 2.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#000000';
    ctx.beginPath();
    ctx.arc(5, -3.5, 1.3, 0, Math.PI * 2);
    ctx.arc(5, 3.5, 1.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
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
components.html(game_html, height=540, scrolling=False)
