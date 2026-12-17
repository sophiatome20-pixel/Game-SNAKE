import streamlit as st
import streamlit.components.v1 as components

# Configuração da página Streamlit (Armazenamento de layout)
st.set_page_config(
    page_title="Cosmic Snake - Galáxia",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# CSS para remover margens e deixar o visual imersivo
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        body {
            background-color: #05050a;
            color: white;
        }
    </style>
""", unsafe_allow_html=True)

# Motor do Jogo (HTML5 Canvas + JS embutido para rodar a 60 FPS no Streamlit)
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
        background: #020208;
        color: #fff;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        touch-action: none; /* Evita scroll no mobile */
    }
    #hud {
        width: 100%;
        max-width: 720px;
        display: flex;
        justify-content: space-between;
        padding: 10px 15px;
        background: rgba(15, 15, 30, 0.85);
        border: 1px solid rgba(100, 149, 237, 0.3);
        border-radius: 10px 10px 0 0;
        font-size: 1.1rem;
        font-weight: bold;
        text-shadow: 0 0 8px rgba(0, 212, 255, 0.6);
    }
    canvas {
        display: block;
        width: 100%;
        max-width: 720px;
        height: auto;
        aspect-ratio: 1 / 1;
        border: 1px solid rgba(100, 149, 237, 0.3);
        border-top: none;
        border-radius: 0 0 10px 10px;
        cursor: crosshair;
        box-shadow: 0 0 30px rgba(30, 60, 180, 0.4);
    }
    #game-over {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: rgba(5, 5, 20, 0.92);
        border: 2px solid #00d4ff;
        border-radius: 15px;
        padding: 30px 40px;
        text-align: center;
        display: none;
        box-shadow: 0 0 40px rgba(0, 212, 255, 0.5);
        z-index: 10;
    }
    #game-over h1 {
        color: #ff4757;
        margin-bottom: 10px;
        font-size: 2rem;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    #game-over p {
        font-size: 1.2rem;
        margin-bottom: 20px;
        color: #dfe4ea;
    }
    button {
        background: linear-gradient(135deg, #00d4ff, #090979);
        color: white;
        border: none;
        padding: 12px 30px;
        font-size: 1.1rem;
        font-weight: bold;
        border-radius: 25px;
        cursor: pointer;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    button:hover {
        transform: scale(1.05);
        box-shadow: 0 0 15px #00d4ff;
    }
</style>
</head>
<body>

<div id="hud">
    <div>Placar: <span id="score">0</span></div>
    <div>Recorde: <span id="highscore">0</span></div>
    <div>Velocidade: <span id="speed-display">1.0</span>x</div>
</div>

<canvas id="gameCanvas" width="720" height="720"></canvas>

<div id="game-over">
    <h1>Fim de Jogo</h1>
    <p>Sua pontuação: <span id="final-score">0</span></p>
    <button onclick="resetGame()">Reiniciar</button>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score');
const highscoreEl = document.getElementById('highscore');
const speedEl = document.getElementById('speed-display');
const gameOverScreen = document.getElementById('game-over');
const finalScoreEl = document.getElementById('final-score');

// --- ARMAZENAMENTO (LocalStorage para Recorde) ---
let highScore = localStorage.getItem('cosmicSnakeHighScore') || 0;
highscoreEl.innerText = highScore;

// --- MEMÓRIA E ESTADO DO JOGO ---
let snake = [];
let snakeLength = 18;
let segmentDistance = 6;
let speed = 2.0; // Velocidade inicial pequena
let angle = 0;
let targetAngle = 0;
let score = 0;
let isGameOver = false;
let teleportCooldown = 0;

// Ponteiro / Touch
let pointerX = canvas.width / 2 + 100;
let pointerY = canvas.height / 2;

// Frutas variadas
const fruitTypes = [
    { emoji: '🍎', color: '#ff4757', glow: 'rgba(255,71,87,0.7)' },
    { emoji: '🍓', color: '#ff6b81', glow: 'rgba(255,107,129,0.7)' },
    { emoji: '🍇', color: '#a55eea', glow: 'rgba(165,94,234,0.7)' },
    { emoji: '🍊', color: '#ffa502', glow: 'rgba(255,165,2,0.7)' },
    { emoji: '🥝', color: '#2ed573', glow: 'rgba(46,213,115,0.7)' },
    { emoji: '🍒', color: '#eb3b5a', glow: 'rgba(235,59,90,0.7)' }
];
let currentFruit = null;

// Buracos Negros (Portais)
const blackHoles = [
    { x: 140, y: 160, radius: 34, color: '#ff7f50', rotation: 0 },
    { x: 580, y: 560, radius: 34, color: '#00d4ff', rotation: 0 }
];

// --- DESIGN DE FUNDO (Galáxia, Estrelas e Planetas) ---
let stars = [];
for (let i = 0; i < 220; i++) {
    stars.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        r: Math.random() * 1.8 + 0.3,
        alpha: Math.random(),
        twinkleSpeed: Math.random() * 0.02 + 0.005
    });
}

function drawGalaxyBackground() {
    // Fundo profundo
    ctx.fillStyle = '#03030c';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Nebulosas
    const neb1 = ctx.createRadialGradient(200, 200, 20, 200, 200, 320);
    neb1.addColorStop(0, 'rgba(75, 0, 130, 0.25)');
    neb1.addColorStop(0.5, 'rgba(25, 25, 112, 0.12)');
    neb1.addColorStop(1, 'transparent');
    ctx.fillStyle = neb1;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    const neb2 = ctx.createRadialGradient(540, 480, 20, 540, 480, 300);
    neb2.addColorStop(0, 'rgba(0, 100, 180, 0.22)');
    neb2.addColorStop(0.6, 'rgba(138, 43, 226, 0.08)');
    neb2.addColorStop(1, 'transparent');
    ctx.fillStyle = neb2;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Estrelas cintilantes
    stars.forEach(s => {
        s.alpha += s.twinkleSpeed;
        const opacity = 0.3 + Math.abs(Math.sin(s.alpha)) * 0.7;
        ctx.fillStyle = `rgba(255, 255, 255, ${opacity})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
    });

    // Planeta 1 (Estilo Saturno com anéis)
    ctx.save();
    ctx.translate(580, 140);
    // Anel traseiro
    ctx.strokeStyle = 'rgba(210, 180, 140, 0.45)';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.ellipse(0, 0, 75, 18, -0.3, Math.PI, Math.PI * 2);
    ctx.stroke();
    // Corpo do planeta
    const p1Grad = ctx.createRadialGradient(-15, -15, 5, 0, 0, 42);
    p1Grad.addColorStop(0, '#f3d5a5');
    p1Grad.addColorStop(0.6, '#b07b4f');
    p1Grad.addColorStop(1, '#2a1a0e');
    ctx.fillStyle = p1Grad;
    ctx.beginPath();
    ctx.arc(0, 0, 42, 0, Math.PI * 2);
    ctx.fill();
    // Anel frontal
    ctx.strokeStyle = 'rgba(235, 205, 165, 0.75)';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.ellipse(0, 0, 75, 18, -0.3, 0, Math.PI);
    ctx.stroke();
    ctx.restore();

    // Planeta 2 (Gigante azulado)
    ctx.save();
    ctx.translate(120, 580);
    const p2Grad = ctx.createRadialGradient(-20, -20, 10, 0, 0, 55);
    p2Grad.addColorStop(0, '#54a0ff');
    p2Grad.addColorStop(0.5, '#2e86de');
    p2Grad.addColorStop(1, '#0a1931');
    ctx.fillStyle = p2Grad;
    ctx.beginPath();
    ctx.arc(0, 0, 55, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
}

function drawBlackHoles() {
    blackHoles.forEach(bh => {
        bh.rotation += 0.04;
        ctx.save();
        ctx.translate(bh.x, bh.y);

        // Disco de acreção giratório
        ctx.rotate(bh.rotation);
        const grad = ctx.createRadialGradient(0, 0, bh.radius * 0.4, 0, 0, bh.radius * 1.9);
        grad.addColorStop(0, '#000');
        grad.addColorStop(0.35, bh.color);
        grad.addColorStop(0.65, 'rgba(255, 255, 255, 0.2)');
        grad.addColorStop(1, 'transparent');

        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(0, 0, bh.radius * 1.9, 0, Math.PI * 2);
        ctx.fill();

        // Espiral de energia
        ctx.strokeStyle = 'rgba(255,255,255,0.6)';
        ctx.lineWidth = 2;
        for (let i = 0; i < 3; i++) {
            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * (1.1 + i * 0.22), i * 2, i * 2 + Math.PI * 0.9);
            ctx.stroke();
        }

        // Horizonte de eventos (centro negro)
        ctx.fillStyle = '#000000';
        ctx.beginPath();
        ctx.arc(0, 0, bh.radius * 0.65, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    });
}

// --- ENTRADAS (Mouse e Touch) ---
function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    pointerX = (clientX - rect.left) * scaleX;
    pointerY = (clientY - rect.top) * scaleY;
}

canvas.addEventListener('mousemove', (e) => {
    updatePointer(e.clientX, e.clientY);
});

canvas.addEventListener('touchmove', (e) => {
    e.preventDefault();
    const touch = e.touches[0];
    updatePointer(touch.clientX, touch.clientY);
}, { passive: false });

canvas.addEventListener('touchstart', (e) => {
    const touch = e.touches[0];
    updatePointer(touch.clientX, touch.clientY);
}, { passive: false });

// --- PROCESSOS (Lógica do Jogo) ---
function spawnFruit() {
    const type = fruitTypes[Math.floor(Math.random() * fruitTypes.length)];
    let fx, fy, valid = false;
    while (!valid) {
        fx = 50 + Math.random() * (canvas.width - 100);
        fy = 50 + Math.random() * (canvas.height - 100);
        valid = true;
        // Evitar nascer dentro dos buracos negros
        for (let bh of blackHoles) {
            if (Math.hypot(fx - bh.x, fy - bh.y) < bh.radius * 2.3) {
                valid = false;
            }
        }
    }
    currentFruit = { x: fx, y: fy, radius: 14, ...type };
}

function resetGame() {
    snake = [];
    const startX = canvas.width / 2;
    const startY = canvas.height / 2;
    snakeLength = 18;
    for (let i = 0; i < snakeLength; i++) {
        snake.push({ x: startX - i * segmentDistance, y: startY });
    }
    speed = 2.0;
    angle = 0;
    score = 0;
    teleportCooldown = 0;
    isGameOver = false;
    scoreEl.innerText = score;
    speedEl.innerText = (speed / 2).toFixed(1);
    gameOverScreen.style.display = 'none';
    spawnFruit();
}

function update() {
    if (isGameOver) return;

    const head = snake[0];
    if (teleportCooldown > 0) teleportCooldown--;

    // Direção suave rumo ao mouse/touch
    targetAngle = Math.atan2(pointerY - head.y, pointerX - head.x);
    let diff = targetAngle - angle;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    angle += diff * 0.12;

    // Nova posição da cabeça
    let newX = head.x + Math.cos(angle) * speed;
    let newY = head.y + Math.sin(angle) * speed;

    // Travessia infinita nas bordas (sem obstáculos)
    if (newX < 0) newX = canvas.width;
    if (newX > canvas.width) newX = 0;
    if (newY < 0) newY = canvas.height;
    if (newY > canvas.height) newY = 0;

    // Teleporte nos Buracos Negros
    if (teleportCooldown === 0) {
        for (let i = 0; i < blackHoles.length; i++) {
            const bh = blackHoles[i];
            if (Math.hypot(newX - bh.x, newY - bh.y) < bh.radius * 0.75) {
                const targetBH = blackHoles[1 - i];
                newX = targetBH.x + Math.cos(angle) * (targetBH.radius + 15);
                newY = targetBH.y + Math.sin(angle) * (targetBH.radius + 15);
                teleportCooldown = 30;
                break;
            }
        }
    }

    snake.unshift({ x: newX, y: newY });

    // Manter o tamanho da cobra
    while (snake.length > snakeLength) {
        snake.pop();
    }

    // Comer fruta
    if (currentFruit && Math.hypot(newX - currentFruit.x, newY - currentFruit.y) < currentFruit.radius + 10) {
        score += 1;
        snakeLength += 8; // Aumenta tamanho
        speed = Math.min(speed + 0.15, 7.5); // Aumenta velocidade
        scoreEl.innerText = score;
        speedEl.innerText = (speed / 2).toFixed(1);

        if (score > highScore) {
            highScore = score;
            localStorage.setItem('cosmicSnakeHighScore', highScore);
            highscoreEl.innerText = highScore;
        }
        spawnFruit();
    }

    // Colisão com o próprio corpo (ignora a cabeça e pescoço e evita falso positivo ao teleportar/atravessar tela)
    if (teleportCooldown === 0 && snake.length > 25) {
        for (let i = 22; i < snake.length; i++) {
            const seg = snake[i];
            const dist = Math.hypot(newX - seg.x, newY - seg.y);
            if (dist < 7) {
                endGame();
                break;
            }
        }
    }
}

function endGame() {
    isGameOver = true;
    finalScoreEl.innerText = score;
    gameOverScreen.style.display = 'block';
}

// --- SAÍDA (Renderização) ---
function drawFruit() {
    if (!currentFruit) return;
    ctx.save();
    ctx.shadowColor = currentFruit.glow;
    ctx.shadowBlur = 18;
    ctx.font = '26px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(currentFruit.emoji, currentFruit.x, currentFruit.y);
    ctx.restore();
}

function drawSnake() {
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        // Evita desenhar segmentos esticados na borda
        if (i < snake.length - 1) {
            const next = snake[i + 1];
            if (Math.hypot(seg.x - next.x, seg.y - next.y) > 40) continue;
        }

        const isHead = (i === 0);
        const radius = isHead ? 10 : Math.max(4, 9 - (i / snake.length) * 4);

        ctx.save();
        ctx.fillStyle = isHead ? '#00ffcc' : `hsl(${160 + i * 2}, 100%, 50%)`;
        if (isHead) {
            ctx.shadowColor = '#00ffcc';
            ctx.shadowBlur = 15;
        }
        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();

        // Olhos na cabeça
        if (isHead) {
            ctx.fillStyle = '#000';
            const eyeOffsetX = Math.cos(angle + 0.6) * 5;
            const eyeOffsetY = Math.sin(angle + 0.6) * 5;
            const eyeOffsetX2 = Math.cos(angle - 0.6) * 5;
            const eyeOffsetY2 = Math.sin(angle - 0.6) * 5;
            ctx.beginPath();
            ctx.arc(seg.x + eyeOffsetX, seg.y + eyeOffsetY, 2, 0, Math.PI * 2);
            ctx.arc(seg.x + eyeOffsetX2, seg.y + eyeOffsetY2, 2, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.restore();
    }
}

function gameLoop() {
    drawGalaxyBackground();
    drawBlackHoles();
    drawFruit();
    update();
    drawSnake();
    requestAnimationFrame(gameLoop);
}

// Iniciar o jogo
resetGame();
gameLoop();
</script>
</body>
</html>
"""

# Título minimalista acima do jogo
st.markdown("<h2 style='text-align: center; color: #00d4ff;'>🌌 Labirinto Cósmico das Cobrinhas</h2>", unsafe_allow_html=True)

# Renderiza o jogo em tela integrada
components.html(game_html, height=820, scrolling=False)
