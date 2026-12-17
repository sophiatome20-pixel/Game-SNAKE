import streamlit as st
import streamlit.components.v1 as components

# Configuração da página do Streamlit
st.set_page_config(
    page_title="Cobrinha Galáctica - Portais Negros",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilo CSS para limpar as margens do Streamlit e manter o foco no jogo
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        body {
            background-color: #050510;
            color: #ffffff;
        }
    </style>
""", unsafe_allow_html=True)

# Cabeçalho minimalista
st.markdown(
    "<h2 style='text-align: center; color: #a78bfa; font-family: sans-serif; margin-bottom: 0px;'>"
    "🌌 Labirinto Galáctico da Cobrinha"
    "</h2>"
    "<p style='text-align: center; color: #94a3b8; font-size: 0.9rem; margin-top: 4px;'>"
    "Mova o mouse (ou arraste o dedo no celular) para guiar a cobrinha • Os buracos negros teletransportam você!"
    "</p>",
    unsafe_allow_html=True
)

# Motor do Jogo (HTML5 Canvas + JS embutido no Streamlit)
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        box-sizing: border-box;
        user-select: none;
        -webkit-user-select: none;
    }
    body {
        margin: 0;
        padding: 0;
        overflow: hidden;
        background-color: #050510;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    #game-container {
        position: relative;
        width: 100%;
        max-width: 900px;
        height: 75vh;
        min-height: 450px;
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 0 40px rgba(139, 92, 246, 0.35), inset 0 0 20px rgba(0, 0, 0, 0.8);
        border: 2px solid rgba(167, 139, 250, 0.4);
        touch-action: none;
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: crosshair;
    }
    #hud {
        position: absolute;
        top: 15px;
        left: 20px;
        right: 20px;
        display: flex;
        justify-content: space-between;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(15, 23, 42, 0.7);
        backdrop-filter: blur(6px);
        padding: 8px 18px;
        border-radius: 12px;
        border: 1px solid rgba(167, 139, 250, 0.4);
        color: #fff;
        font-size: 1.1rem;
        font-weight: bold;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    }
    .hud-label {
        color: #c4b5fd;
        font-size: 0.85rem;
        text-transform: uppercase;
        margin-right: 6px;
    }
    #game-over-overlay {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(5, 5, 16, 0.82);
        backdrop-filter: blur(8px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        z-index: 20;
        text-align: center;
    }
    #game-over-overlay h1 {
        color: #f43f5e;
        font-size: 3rem;
        margin: 0 0 10px 0;
        text-shadow: 0 0 20px rgba(244, 63, 94, 0.6);
    }
    #game-over-overlay p {
        color: #e2e8f0;
        font-size: 1.3rem;
        margin: 5px 0 25px 0;
    }
    #restart-btn {
        background: linear-gradient(135deg, #7c3aed, #db2777);
        color: white;
        border: none;
        padding: 14px 36px;
        font-size: 1.2rem;
        font-weight: bold;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(124, 58, 237, 0.6);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    #restart-btn:hover {
        transform: scale(1.06);
        box-shadow: 0 0 35px rgba(219, 39, 119, 0.8);
    }
    #restart-btn:active {
        transform: scale(0.96);
    }
</style>
</head>
<body>

<div id="game-container">
    <div id="hud">
        <div class="hud-box"><span class="hud-label">Placar:</span><span id="score">0</span></div>
        <div class="hud-box"><span class="hud-label">Recorde:</span><span id="high-score">0</span></div>
    </div>
    <canvas id="gameCanvas"></canvas>
    <div id="game-over-overlay">
        <h1>FIM DE JOGO</h1>
        <p>Você colidiu com seu próprio rastro espacial!<br>Pontuação final: <strong id="final-score" style="color:#a78bfa;">0</strong></p>
        <button id="restart-btn">🔄 Reiniciar Jogo</button>
    </div>
</div>

<script>
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const container = document.getElementById('game-container');
    const scoreEl = document.getElementById('score');
    const highScoreEl = document.getElementById('high-score');
    const finalScoreEl = document.getElementById('final-score');
    const gameOverOverlay = document.getElementById('game-over-overlay');
    const restartBtn = document.getElementById('restart-btn');

    let width, height;

    // Variáveis de Armazenamento
    let highScore = parseInt(localStorage.getItem('galaxy_snake_highscore')) || 0;
    highScoreEl.textContent = highScore;

    // Estado do Jogo
    let score = 0;
    let gameOver = false;
    let animationId;
    let time = 0;

    // Configurações da Cobra
    let snake = [];
    let snakeLength = 25;       // Quantidade inicial de segmentos
    let baseSpeed = 2.0;        // Velocidade inicial pequena
    let speed = baseSpeed;
    let angle = 0;              // Direção atual em radianos
    let targetAngle = 0;        // Direção apontada pelo mouse/touch
    let segmentRadius = 9;
    let segmentSpacing = 5;
    let teleportCooldown = 0;   // Evita loop infinito entre os buracos negros

    // Frutas Variadas
    const FRUIT_TYPES = [
        { emoji: '🍎', color: '#ff4d4d', glow: 'rgba(255, 77, 77, 0.7)' },
        { emoji: '🍓', color: '#ff2e63', glow: 'rgba(255, 46, 99, 0.7)' },
        { emoji: '🍌', color: '#ffe600', glow: 'rgba(255, 230, 0, 0.7)' },
        { emoji: '🍇', color: '#a855f7', glow: 'rgba(168, 85, 247, 0.7)' },
        { emoji: '🍉', color: '#22c55e', glow: 'rgba(34, 197, 94, 0.7)' },
        { emoji: '🍊', color: '#fb923c', glow: 'rgba(251, 146, 60, 0.7)' },
        { emoji: '🍒', color: '#e11d48', glow: 'rgba(225, 29, 72, 0.7)' },
        { emoji: '🥝', color: '#84cc16', glow: 'rgba(132, 204, 22, 0.7)' }
    ];
    let fruit = { x: 0, y: 0, type: FRUIT_TYPES[0], radius: 14 };

    // Elementos da Galáxia
    let stars = [];
    let nebulae = [];
    let particles = [];

    // Dois Buracos Negros (Portais)
    let blackHoles = [
        { x: 0, y: 0, radius: 28, color1: '#7c3aed', color2: '#38bdf8' },
        { x: 0, y: 0, radius: 28, color1: '#db2777', color2: '#fb923c' }
    ];

    function resize() {
        width = container.clientWidth;
        height = container.clientHeight;
        canvas.width = width;
        canvas.height = height;

        // Posiciona os dois buracos negros em lados opostos da galáxia
        blackHoles[0].x = width * 0.20;
        blackHoles[0].y = height * 0.28;

        blackHoles[1].x = width * 0.80;
        blackHoles[1].y = height * 0.72;

        initGalaxy();
    }

    function initGalaxy() {
        stars = [];
        for (let i = 0; i < 160; i++) {
            stars.push({
                x: Math.random() * width,
                y: Math.random() * height,
                radius: Math.random() * 1.8 + 0.3,
                alpha: Math.random(),
                twinkleSpeed: Math.random() * 0.03 + 0.01,
                color: Math.random() > 0.8 ? '#c4b5fd' : (Math.random() > 0.5 ? '#bae6fd' : '#ffffff')
            });
        }

        nebulae = [
            { x: width * 0.25, y: height * 0.3, r: width * 0.35, color: 'rgba(88, 28, 135, 0.22)' },
            { x: width * 0.75, y: height * 0.7, r: width * 0.4, color: 'rgba(131, 24, 67, 0.20)' },
            { x: width * 0.5,  y: height * 0.5, r: width * 0.32, color: 'rgba(14, 116, 144, 0.16)' }
        ];
    }

    function spawnFruit() {
        const margin = 50;
        let valid = false;
        let fx, fy;

        while (!valid) {
            fx = margin + Math.random() * (width - margin * 2);
            fy = margin + Math.random() * (height - margin * 2);
            valid = true;

            // Evita nascer em cima dos buracos negros
            for (let bh of blackHoles) {
                const dist = Math.hypot(fx - bh.x, fy - bh.y);
                if (dist < bh.radius + 55) valid = false;
            }
        }

        fruit.x = fx;
        fruit.y = fy;
        fruit.type = FRUIT_TYPES[Math.floor(Math.random() * FRUIT_TYPES.length)];
    }

    function createParticles(x, y, color, count = 18) {
        for (let i = 0; i < count; i++) {
            const pAngle = Math.random() * Math.PI * 2;
            const pSpeed = Math.random() * 3.5 + 1;
            particles.push({
                x: x,
                y: y,
                vx: Math.cos(pAngle) * pSpeed,
                vy: Math.sin(pAngle) * pSpeed,
                radius: Math.random() * 3 + 1.5,
                color: color,
                life: 1.0,
                decay: Math.random() * 0.03 + 0.02
            });
        }
    }

    function initGame() {
        score = 0;
        scoreEl.textContent = score;
        gameOver = false;
        gameOverOverlay.style.display = 'none';

        speed = baseSpeed;
        snakeLength = 25;
        angle = 0;
        targetAngle = 0;
        teleportCooldown = 0;
        particles = [];

        // Cobra começa no centro da tela
        const startX = width / 2;
        const startY = height / 2;
        snake = [];
        for (let i = 0; i < snakeLength; i++) {
            snake.push({ x: startX - i * segmentSpacing, y: startY });
        }

        spawnFruit();
    }

    // Controles: Mouse e Touch (Mobile)
    function updatePointerTarget(clientX, clientY) {
        if (gameOver || snake.length === 0) return;
        const rect = canvas.getBoundingClientRect();
        const mouseX = clientX - rect.left;
        const mouseY = clientY - rect.top;

        const head = snake[0];
        const dx = mouseX - head.x;
        const dy = mouseY - head.y;

        if (Math.hypot(dx, dy) > 8) {
            targetAngle = Math.atan2(dy, dx);
        }
    }

    canvas.addEventListener('mousemove', (e) => {
        updatePointerTarget(e.clientX, e.clientY);
    });

    canvas.addEventListener('touchstart', (e) => {
        e.preventDefault();
        if (e.touches.length > 0) {
            updatePointerTarget(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    canvas.addEventListener('touchmove', (e) => {
        e.preventDefault();
        if (e.touches.length > 0) {
            updatePointerTarget(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    restartBtn.addEventListener('click', () => {
        initGame();
    });

    // Normaliza diferença angular para virar pelo caminho mais curto
    function normalizeAngle(a) {
        while (a > Math.PI) a -= Math.PI * 2;
        while (a < -Math.PI) a += Math.PI * 2;
        return a;
    }

    function update() {
        time += 0.03;
        if (gameOver) return;

        if (teleportCooldown > 0) teleportCooldown--;

        // Suavização da rotação em direção ao mouse/touch
        const diff = normalizeAngle(targetAngle - angle);
        angle += diff * 0.14;

        // Nova posição da cabeça
        const head = { ...snake[0] };
        head.x += Math.cos(angle) * speed;
        head.y += Math.sin(angle) * speed;

        // Tela aberta (wrap-around nas bordas sem obstáculos)
        if (head.x < 0) head.x = width;
        if (head.x > width) head.x = 0;
        if (head.y < 0) head.y = height;
        if (head.y > height) head.y = 0;

        // Teletransporte pelos Buracos Negros
        if (teleportCooldown === 0) {
            for (let i = 0; i < blackHoles.length; i++) {
                const bh = blackHoles[i];
                const dist = Math.hypot(head.x - bh.x, head.y - bh.y);
                if (dist < bh.radius) {
                    const targetBH = blackHoles[(i + 1) % 2];
                    createParticles(head.x, head.y, bh.color1, 22);
                    // Sai um pouco à frente do outro portal para não prender
                    head.x = targetBH.x + Math.cos(angle) * (targetBH.radius + 14);
                    head.y = targetBH.y + Math.sin(angle) * (targetBH.radius + 14);
                    createParticles(head.x, head.y, targetBH.color2, 22);
                    teleportCooldown = 35;
                    break;
                }
            }
        }

        // Atualiza corpo da cobra mantendo espaçamento uniforme
        snake.unshift(head);
        for (let i = 1; i < snake.length; i++) {
            const prev = snake[i - 1];
            const curr = snake[i];
            const dx = prev.x - curr.x;
            const dy = prev.y - curr.y;
            const dist = Math.hypot(dx, dy);

            // Evita esticar visualmente a tela toda durante teletransporte
            if (dist > 120) {
                curr.x = prev.x;
                curr.y = prev.y;
            } else if (dist > segmentSpacing) {
                const ratio = (dist - segmentSpacing) / dist;
                curr.x += dx * ratio;
                curr.y += dy * ratio;
            }
        }
        while (snake.length > snakeLength) {
            snake.pop();
        }

        // Colisão com a fruta
        const distFruit = Math.hypot(head.x - fruit.x, head.y - fruit.y);
        if (distFruit < segmentRadius + fruit.radius) {
            score += 1;
            scoreEl.textContent = score;
            if (score > highScore) {
                highScore = score;
                highScoreEl.textContent = highScore;
                localStorage.setItem('galaxy_snake_highscore', highScore);
            }

            // Aumenta o tamanho e a velocidade
            snakeLength += 10;
            speed += 0.14;

            createParticles(fruit.x, fruit.y, fruit.type.color, 20);
            spawnFruit();
        }

        // Auto-colisão (ignora os primeiros segmentos próximos à cabeça e durante teletransporte)
        if (teleportCooldown === 0 && snake.length > 22) {
            for (let i = 20; i < snake.length; i++) {
                const seg = snake[i];
                const distSelf = Math.hypot(head.x - seg.x, head.y - seg.y);
                if (distSelf < segmentRadius * 1.15) {
                    endGame();
                    break;
                }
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
    }

    function endGame() {
        gameOver = true;
        finalScoreEl.textContent = score;
        gameOverOverlay.style.display = 'flex';
        createParticles(snake[0].x, snake[0].y, '#f43f5e', 40);
    }

    function drawGalaxy() {
        // Fundo espacial profundo
        const bgGrad = ctx.createRadialGradient(width / 2, height / 2, 0, width / 2, height / 2, width * 0.8);
        bgGrad.addColorStop(0, '#0f0c29');
        bgGrad.addColorStop(0.5, '#09091f');
        bgGrad.addColorStop(1, '#020208');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, width, height);

        // Nebulosas coloridas
        for (let neb of nebulae) {
            const grad = ctx.createRadialGradient(neb.x, neb.y, 0, neb.x, neb.y, neb.r);
            grad.addColorStop(0, neb.color);
            grad.addColorStop(1, 'transparent');
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.arc(neb.x, neb.y, neb.r, 0, Math.PI * 2);
            ctx.fill();
        }

        // Estrelas cintilantes
        for (let star of stars) {
            star.alpha += star.twinkleSpeed;
            const opacity = 0.35 + Math.abs(Math.sin(star.alpha)) * 0.65;
            ctx.fillStyle = star.color;
            ctx.globalAlpha = opacity;
            ctx.beginPath();
            ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.globalAlpha = 1;
    }

    function drawBlackHoles() {
        for (let i = 0; i < blackHoles.length; i++) {
            const bh = blackHoles[i];
            ctx.save();
            ctx.translate(bh.x, bh.y);

            // Halo externo gravitacional
            const glowGrad = ctx.createRadialGradient(0, 0, bh.radius * 0.8, 0, 0, bh.radius * 2.2);
            glowGrad.addColorStop(0, bh.color1);
            glowGrad.addColorStop(0.5, bh.color2 + '55');
            glowGrad.addColorStop(1, 'transparent');
            ctx.fillStyle = glowGrad;
            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * 2.2, 0, Math.PI * 2);
            ctx.fill();

            // Disco de acreção giratório
            ctx.rotate(time * (i === 0 ? 1.8 : -1.8));
            for (let ring = 0; ring < 3; ring++) {
                ctx.beginPath();
                ctx.strokeStyle = ring % 2 === 0 ? bh.color1 : bh.color2;
                ctx.lineWidth = 3 - ring * 0.6;
                ctx.globalAlpha = 0.8 - ring * 0.2;
                ctx.ellipse(0, 0, bh.radius + 10 + ring * 6, bh.radius + 2 + ring * 3, ring * 0.8, 0, Math.PI * 2);
                ctx.stroke();
            }
            ctx.globalAlpha = 1;

            // Horizonte de eventos (centro negro absoluto)
            ctx.fillStyle = '#000000';
            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * 0.82, 0, Math.PI * 2);
            ctx.fill();

            // Borda brilhante do horizonte
            ctx.strokeStyle = '#ffffff';
            ctx.lineWidth = 1.5;
            ctx.globalAlpha = 0.7;
            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * 0.82, 0, Math.PI * 2);
            ctx.stroke();

            ctx.restore();
        }
    }

    function drawFruit() {
        const pulse = Math.sin(time * 3) * 2.5;
        ctx.save();
        ctx.translate(fruit.x, fruit.y);

        // Brilho da fruta
        const fGrad = ctx.createRadialGradient(0, 0, 2, 0, 0, fruit.radius * 2 + pulse);
        fGrad.addColorStop(0, fruit.type.glow);
        fGrad.addColorStop(1, 'transparent');
        ctx.fillStyle = fGrad;
        ctx.beginPath();
        ctx.arc(0, 0, fruit.radius * 2 + pulse, 0, Math.PI * 2);
        ctx.fill();

        // Emoji da fruta
        ctx.font = `${24 + pulse * 0.6}px serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(fruit.type.emoji, 0, 1);

        ctx.restore();
    }

    function drawSnake() {
        // Desenha da cauda para a cabeça
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const ratio = 1 - i / snake.length;
            const radius = segmentRadius * (0.45 + 0.55 * ratio);

            // Evita desenhar segmento se acabou de saltar pelo portal
            if (i > 0 && Math.hypot(seg.x - snake[i - 1].x, seg.y - snake[i - 1].y) > 80) {
                continue;
            }

            const hue = (240 + i * 3 + time * 25) % 360;
            ctx.fillStyle = i === 0 ? '#ffffff' : `hsl(${hue}, 90%, 60%)`;
            ctx.shadowColor = `hsl(${hue}, 100%, 55%)`;
            ctx.shadowBlur = i === 0 ? 18 : 8;

            ctx.beginPath();
            ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.shadowBlur = 0;

        // Olhos na cabeça
        if (snake.length > 0) {
            const head = snake[0];
            ctx.save();
            ctx.translate(head.x, head.y);
            ctx.rotate(angle);

            ctx.fillStyle = '#0f172a';
            ctx.beginPath();
            ctx.arc(4, -3.5, 2.2, 0, Math.PI * 2);
            ctx.arc(4, 3.5, 2.2, 0, Math.PI * 2);
            ctx.fill();

            ctx.restore();
        }
    }

    function drawParticles() {
        for (let p of particles) {
            ctx.globalAlpha = p.life;
            ctx.fillStyle = p.color;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
            ctx.fill();
        }
        ctx.globalAlpha = 1;
    }

    function loop() {
        update();
        drawGalaxy();
        drawBlackHoles();
        drawFruit();
        drawSnake();
        drawParticles();
        animationId = requestAnimationFrame(loop);
    }

    window.addEventListener('resize', resize);
    resize();
    initGame();
    loop();
</script>
</body>
</html>
"""

# Renderiza o jogo no Streamlit
components.html(game_html, height=620, scrolling=False)
