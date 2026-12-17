import streamlit as st
import streamlit.components.v1 as components

# Configuração da página para ocupar a tela inteira sem margens laterais
st.set_page_config(
    page_title="Cobrinha Galáctica - Portal dos Buracos Negros",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS para remover padding, header e footer do Streamlit (experiência Fullscreen real)
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding: 0rem !important;
            margin: 0rem !important;
            max-width: 100% !important;
        }
        iframe {
            display: block;
            border: none;
            width: 100vw;
            height: 100vh;
        }
    </style>
""", unsafe_allow_html=True)

# Motor do Jogo (HTML5 Canvas + CSS + JS) encapsulado em uma única string Python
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
        body, html {
            width: 100%;
            height: 100%;
            overflow: hidden;
            background-color: #03010a;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        canvas {
            display: block;
            width: 100vw;
            height: 100vh;
        }
        /* Placar Superior */
        #hud {
            position: absolute;
            top: 20px;
            left: 25px;
            color: #ffffff;
            font-size: 24px;
            font-weight: bold;
            text-shadow: 0 0 12px rgba(0, 255, 200, 0.8);
            pointer-events: none;
            z-index: 10;
            display: flex;
            gap: 25px;
        }
        .hud-badge {
            background: rgba(10, 10, 30, 0.65);
            padding: 8px 18px;
            border-radius: 20px;
            border: 1px solid rgba(0, 255, 204, 0.4);
            backdrop-filter: blur(4px);
        }
        /* Tela de Fim de Jogo */
        #game-over-screen {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(3, 1, 15, 0.82);
            backdrop-filter: blur(6px);
            display: none;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 20;
            color: white;
            text-align: center;
        }
        #game-over-screen h1 {
            font-size: 56px;
            color: #ff4757;
            text-shadow: 0 0 25px #ff4757;
            margin-bottom: 10px;
            letter-spacing: 3px;
        }
        #final-score {
            font-size: 28px;
            color: #00ffcc;
            margin-bottom: 30px;
        }
        #restart-btn {
            padding: 16px 42px;
            font-size: 22px;
            font-weight: bold;
            color: #03010a;
            background: linear-gradient(45deg, #00ffcc, #00b8ff);
            border: none;
            border-radius: 30px;
            cursor: pointer;
            box-shadow: 0 0 25px rgba(0, 255, 204, 0.6);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        #restart-btn:hover {
            transform: scale(1.08);
            box-shadow: 0 0 35px rgba(0, 255, 204, 0.9);
        }
        #restart-btn:active {
            transform: scale(0.95);
        }
    </style>
</head>
<body>

    <!-- SAÍDA: Placar -->
    <div id="hud">
        <div class="hud-badge">Placar: <span id="score-val">0</span></div>
        <div class="hud-badge">Recorde: <span id="high-score-val">0</span></div>
    </div>

    <!-- SAÍDA: Tela de Fim de Jogo -->
    <div id="game-over-screen">
        <h1>FIM DE JOGO</h1>
        <div id="final-score">Pontuação Final: 0</div>
        <button id="restart-btn" onclick="resetGame()">REINICIAR</button>
    </div>

    <canvas id="gameCanvas"></canvas>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const scoreEl = document.getElementById('score-val');
const highScoreEl = document.getElementById('high-score-val');
const gameOverScreen = document.getElementById('game-over-screen');
const finalScoreEl = document.getElementById('final-score');

let width, height;

// ==========================================
// MEMÓRIA & ARMAZENAMENTO
// ==========================================
let snake = [];
let targetAngle = 0;
let currentAngle = 0;
let speed = 2.6;          // Velocidade inicial baixa
let baseSpeed = 2.6;
let score = 0;
let highScore = localStorage.getItem('galactic_snake_highscore') || 0;
highScoreEl.innerText = highScore;

let isGameOver = false;
let segmentDistance = 11;
let snakeRadius = 11;
let teleportCooldown = 0; // Evita loop infinito entre os buracos negros

// Elementos do cenário (Galáxia)
let stars = [];
let planets = [];
let nebulae = [];
let blackHoles = [];

// Variedade de frutas espaciais
const fruitTypes = [
    { emoji: '🍎', color: '#ff4757' },
    { emoji: '🍓', color: '#ff6b81' },
    { emoji: '🍇', color: '#a55eea' },
    { emoji: '🍊', color: '#ffa502' },
    { emoji: '🍋', color: '#eccc68' },
    { emoji: '🍉', color: '#2ed573' },
    { emoji: '🍒', color: '#ff3838' },
    { emoji: '🍍', color: '#ffd32a' }
];
let fruit = { x: 0, y: 0, radius: 16, type: fruitTypes[0], pulse: 0 };

// ==========================================
// INICIALIZAÇÃO E REDIMENSIONAMENTO
// ==========================================
function resize() {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
    initGalaxy();
}

function initGalaxy() {
    // 1. Estrelas com efeito cintilante
    stars = [];
    for (let i = 0; i < 240; i++) {
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            r: Math.random() * 2 + 0.4,
            alpha: Math.random(),
            speed: Math.random() * 0.02 + 0.005
        });
    }

    // 2. Nebulosas suaves para profundidade
    nebulae = [
        { x: width * 0.25, y: height * 0.3, r: Math.max(width, height) * 0.35, color: 'rgba(88, 28, 135, 0.16)' },
        { x: width * 0.78, y: height * 0.7, r: Math.max(width, height) * 0.38, color: 'rgba(15, 76, 129, 0.18)' },
        { x: width * 0.5, y: height * 0.5, r: Math.max(width, height) * 0.3, color: 'rgba(0, 180, 160, 0.06)' }
    ];

    // 3. Planetas detalhados no fundo (sem colisão)
    planets = [
        { x: width * 0.16, y: height * 0.22, r: 58, c1: '#ff9a9e', c2: '#6a11cb', hasRings: true, angle: 0.4 },
        { x: width * 0.84, y: height * 0.26, r: 38, c1: '#00f2fe', c2: '#09203f', hasRings: false, angle: 0 },
        { x: width * 0.74, y: height * 0.80, r: 72, c1: '#f6d365', c2: '#9c27b0', hasRings: true, angle: -0.35 }
    ];

    // 4. Dois Buracos Negros (Portais interligados)
    blackHoles = [
        { x: width * 0.20, y: height * 0.72, r: 36, rotation: 0, colorInner: '#000000', colorRing: '#ff7b00', colorGlow: '#ff2e63' },
        { x: width * 0.80, y: height * 0.32, r: 36, rotation: 0, colorInner: '#000000', colorRing: '#00e5ff', colorGlow: '#7b2cbf' }
    ];
}

function spawnFruit() {
    const margin = 70;
    let valid = false;
    while (!valid) {
        fruit.x = margin + Math.random() * (width - margin * 2);
        fruit.y = margin + Math.random() * (height - margin * 2);
        valid = true;

        // Evita nascer dentro dos buracos negros
        for (let bh of blackHoles) {
            const dist = Math.hypot(fruit.x - bh.x, fruit.y - bh.y);
            if (dist < bh.r + 65) valid = false;
        }
    }
    fruit.type = fruitTypes[Math.floor(Math.random() * fruitTypes.length)];
}

function resetGame() {
    isGameOver = false;
    score = 0;
    speed = baseSpeed;
    teleportCooldown = 0;
    scoreEl.innerText = score;
    gameOverScreen.style.display = 'none';

    snake = [];
    const startX = width / 2;
    const startY = height / 2;
    currentAngle = 0;
    targetAngle = 0;

    // Tamanho inicial da cobrinha
    for (let i = 0; i < 16; i++) {
        snake.push({ x: startX - i * segmentDistance, y: startY });
    }
    spawnFruit();
}

// ==========================================
// ENTRADAS: Mouse e Touch Screen
// ==========================================
function updateTarget(clientX, clientY) {
    if (snake.length === 0 || isGameOver) return;
    const head = snake[0];
    const dx = clientX - head.x;
    const dy = clientY - head.y;
    if (Math.hypot(dx, dy) > 10) {
        targetAngle = Math.atan2(dy, dx);
    }
}

window.addEventListener('mousemove', (e) => {
    updateTarget(e.clientX, e.clientY);
});

window.addEventListener('touchstart', (e) => {
    if (e.touches.length > 0) {
        updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: false });

window.addEventListener('touchmove', (e) => {
    e.preventDefault();
    if (e.touches.length > 0) {
        updateTarget(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: false });

window.addEventListener('resize', resize);

// ==========================================
// PROCESSOS: Física, Colisão e Portais
// ==========================================
function normalizeAngle(angle) {
    while (angle > Math.PI) angle -= Math.PI * 2;
    while (angle < -Math.PI) angle += Math.PI * 2;
    return angle;
}

function update() {
    if (isGameOver) return;

    // Suavização da rotação em direção ao mouse/toque
    let diff = normalizeAngle(targetAngle - currentAngle);
    currentAngle += diff * 0.14;

    const head = snake[0];
    let nextX = head.x + Math.cos(currentAngle) * speed;
    let nextY = head.y + Math.sin(currentAngle) * speed;

    // Teleporte pelas bordas da tela (sem obstáculos nas paredes)
    if (nextX < -snakeRadius) nextX = width + snakeRadius;
    if (nextX > width + snakeRadius) nextX = -snakeRadius;
    if (nextY < -snakeRadius) nextY = height + snakeRadius;
    if (nextY > height + snakeRadius) nextY = -snakeRadius;

    // Teleporte pelos Buracos Negros (Um como porta para o outro)
    if (teleportCooldown > 0) {
        teleportCooldown--;
    } else {
        for (let i = 0; i < blackHoles.length; i++) {
            const bh = blackHoles[i];
            const dist = Math.hypot(nextX - bh.x, nextY - bh.y);
            if (dist < bh.r * 0.85) {
                const targetBh = blackHoles[(i + 1) % blackHoles.length];
                // Sai do outro buraco negro mantendo a direção
                nextX = targetBh.x + Math.cos(currentAngle) * (targetBh.r + 18);
                nextY = targetBh.y + Math.sin(currentAngle) * (targetBh.r + 18);
                teleportCooldown = 25;
                break;
            }
        }
    }

    // Move a cabeça
    head.x = nextX;
    head.y = nextY;

    // Atualiza o corpo mantendo espaçamento fluido (ignora saltos de teleporte)
    for (let i = 1; i < snake.length; i++) {
        const prev = snake[i - 1];
        const curr = snake[i];
        const dx = prev.x - curr.x;
        const dy = prev.y - curr.y;
        const dist = Math.hypot(dx, dy);

        // Se a distância for muito grande, houve teleporte (portal ou borda)
        if (dist > 120) {
            curr.x = prev.x;
            curr.y = prev.y;
        } else if (dist > segmentDistance) {
            const angle = Math.atan2(dy, dx);
            curr.x = prev.x - Math.cos(angle) * segmentDistance;
            curr.y = prev.y - Math.sin(angle) * segmentDistance;
        }
    }

    // Colisão com a fruta (Come -> Aumenta Tamanho + Velocidade + Placar)
    const distFruit = Math.hypot(head.x - fruit.x, head.y - fruit.y);
    if (distFruit < snakeRadius + fruit.radius + 4) {
        score += 1;
        scoreEl.innerText = score;
        if (score > highScore) {
            highScore = score;
            highScoreEl.innerText = highScore;
            localStorage.setItem('galactic_snake_highscore', highScore);
        }

        // Aumenta velocidade progressivamente
        speed = Math.min(speed + 0.14, 11.5);

        // Aumenta o tamanho da cobrinha
        const tail = snake[snake.length - 1];
        for (let k = 0; k < 4; k++) {
            snake.push({ x: tail.x, y: tail.y });
        }
        spawnFruit();
    }

    // Colisão com ela mesma (Fim de Jogo)
    for (let i = 14; i < snake.length; i++) {
        const seg = snake[i];
        const distSelf = Math.hypot(head.x - seg.x, head.y - seg.y);
        if (distSelf < snakeRadius * 1.15) {
            triggerGameOver();
            break;
        }
    }

    // Animações do cenário
    fruit.pulse += 0.08;
    blackHoles.forEach(bh => bh.rotation += 0.045);
}

function triggerGameOver() {
    isGameOver = true;
    finalScoreEl.innerText = `Pontuação Final: ${score}`;
    gameOverScreen.style.display = 'flex';
}

// ==========================================
// RENDERIZAÇÃO: Galáxia, Portais, Fruta e Cobra
// ==========================================
function drawGalaxy() {
    // Fundo espacial profundo
    const bgGrad = ctx.createRadialGradient(width / 2, height / 2, 50, width / 2, height / 2, Math.max(width, height));
    bgGrad.addColorStop(0, '#0f0c29');
    bgGrad.addColorStop(0.5, '#070417');
    bgGrad.addColorStop(1, '#020108');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, width, height);

    // Nebulosas
    for (let neb of nebulae) {
        const g = ctx.createRadialGradient(neb.x, neb.y, 10, neb.x, neb.y, neb.r);
        g.addColorStop(0, neb.color);
        g.addColorStop(1, 'transparent');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(neb.x, neb.y, neb.r, 0, Math.PI * 2);
        ctx.fill();
    }

    // Estrelas cintilantes
    for (let s of stars) {
        s.alpha += s.speed;
        if (s.alpha > 1 || s.alpha < 0.2) s.speed = -s.speed;
        ctx.fillStyle = `rgba(255, 255, 255, ${s.alpha})`;
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
        ctx.fill();
    }

    // Planetas detalhados
    for (let p of planets) {
        ctx.save();
        ctx.translate(p.x, p.y);

        // Anel traseiro
        if (p.hasRings) {
            ctx.save();
            ctx.rotate(p.angle);
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.25)';
            ctx.lineWidth = 8;
            ctx.beginPath();
            ctx.ellipse(0, 0, p.r * 1.75, p.r * 0.42, 0, Math.PI, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
        }

        // Esfera do planeta com sombreamento 3D
        const pGrad = ctx.createRadialGradient(-p.r * 0.3, -p.r * 0.3, p.r * 0.1, 0, 0, p.r);
        pGrad.addColorStop(0, p.c1);
        pGrad.addColorStop(1, p.c2);
        ctx.fillStyle = pGrad;
        ctx.beginPath();
        ctx.arc(0, 0, p.r, 0, Math.PI * 2);
        ctx.fill();

        // Anel frontal
        if (p.hasRings) {
            ctx.save();
            ctx.rotate(p.angle);
            ctx.strokeStyle = 'rgba(255, 220, 180, 0.45)';
            ctx.lineWidth = 7;
            ctx.beginPath();
            ctx.ellipse(0, 0, p.r * 1.75, p.r * 0.42, 0, 0, Math.PI);
            ctx.stroke();
            ctx.restore();
        }

        ctx.restore();
    }
}

function drawBlackHoles() {
    for (let bh of blackHoles) {
        ctx.save();
        ctx.translate(bh.x, bh.y);

        // Brilho externo / Horizonte de eventos
        const glow = ctx.createRadialGradient(0, 0, bh.r * 0.5, 0, 0, bh.r * 2.1);
        glow.addColorStop(0, bh.colorRing);
        glow.addColorStop(0.5, bh.colorGlow + '66');
        glow.addColorStop(1, 'transparent');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(0, 0, bh.r * 2.1, 0, Math.PI * 2);
        ctx.fill();

        // Disco de acreção rotativo
        ctx.save();
        ctx.rotate(bh.rotation);
        for (let i = 0; i < 4; i++) {
            ctx.rotate(Math.PI / 2);
            ctx.strokeStyle = i % 2 === 0 ? bh.colorRing : bh.colorGlow;
            ctx.lineWidth = 4;
            ctx.beginPath();
            ctx.arc(0, 0, bh.r * 1.18, 0, Math.PI * 0.75);
            ctx.stroke();
        }
        ctx.restore();

        // Núcleo negro absoluto
        ctx.fillStyle = bh.colorInner;
        ctx.beginPath();
        ctx.arc(0, 0, bh.r * 0.85, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    }
}

function drawFruit() {
    const scale = 1 + Math.sin(fruit.pulse) * 0.12;
    ctx.save();
    ctx.translate(fruit.x, fruit.y);

    // Halo brilhante da fruta
    const fGlow = ctx.createRadialGradient(0, 0, 4, 0, 0, fruit.radius * 1.9);
    fGlow.addColorStop(0, fruit.type.color + 'aa');
    fGlow.addColorStop(1, 'transparent');
    ctx.fillStyle = fGlow;
    ctx.beginPath();
    ctx.arc(0, 0, fruit.radius * 1.9, 0, Math.PI * 2);
    ctx.fill();

    // Emoji da fruta variada
    ctx.scale(scale, scale);
    ctx.font = '28px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(fruit.type.emoji, 0, 2);

    ctx.restore();
}

function drawSnake() {
    // Desenha da cauda para a cabeça
    for (let i = snake.length - 1; i >= 0; i--) {
        const seg = snake[i];
        const ratio = i / snake.length;
        const radius = snakeRadius * (1 - ratio * 0.42);

        ctx.fillStyle = i === 0 ? '#ffffff' : `hsl(${165 + i * 2.5}, 100%, ${60 - ratio * 25}%)`;
        ctx.shadowColor = i === 0 ? '#00ffcc' : 'transparent';
        ctx.shadowBlur = i === 0 ? 15 : 0;

        ctx.beginPath();
        ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
        ctx.fill();
    }
    ctx.shadowBlur = 0;

    // Olhos na cabeça direcionados para o movimento
    if (snake.length > 0) {
        const head = snake[0];
        ctx.save();
        ctx.translate(head.x, head.y);
        ctx.rotate(currentAngle);
        ctx.fillStyle = '#03010a';
        ctx.beginPath();
        ctx.arc(4, -4.5, 2.6, 0, Math.PI * 2);
        ctx.arc(4, 4.5, 2.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }
}

function loop() {
    update();
    drawGalaxy();
    drawBlackHoles();
    drawFruit();
    drawSnake();
    requestAnimationFrame(loop);
}

// Iniciar sistema
resize();
resetGame();
loop();
</script>
</body>
</html>
"""

# Renderiza o jogo em tela cheia dentro do Streamlit
components.html(GAME_HTML, height=900, scrolling=False)
