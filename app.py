import streamlit as st
import streamlit.components.v1 as components

# Configuração inicial da página Streamlit
st.set_page_config(
    page_title="Cobra Cósmica - Labirinto Galáctico",
    page_icon="🐍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilo CSS para remover margens e deixar o visual imersivo
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        header {visibility: hidden;}
        footer {visibility: hidden;}
        body {
            background-color: #050510;
            color: #ffffff;
        }
    </style>
""", unsafe_allow_html=True)

# Motor do Jogo (HTML5 Canvas + CSS + JS) embutido no arquivo único Python
game_code = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    * {
        box-sizing: border-box;
        margin: 0;
        padding: 0;
        user-select: none;
        -webkit-user-select: none;
    }
    body {
        background-color: #03030a;
        overflow: hidden;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100vh;
        width: 100vw;
        touch-action: none;
    }
    #hud {
        position: absolute;
        top: 15px;
        width: 90%;
        max-width: 800px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #fff;
        font-size: 1.2rem;
        font-weight: bold;
        z-index: 10;
        text-shadow: 0 0 10px #00f2ff;
        pointer-events: none;
    }
    .score-box {
        background: rgba(15, 15, 40, 0.7);
        padding: 8px 18px;
        border-radius: 20px;
        border: 1px solid rgba(0, 242, 255, 0.4);
        backdrop-filter: blur(4px);
    }
    canvas {
        display: block;
        border-radius: 12px;
        box-shadow: 0 0 30px rgba(100, 0, 255, 0.35), 0 0 10px rgba(0, 242, 255, 0.2);
        border: 1px solid rgba(138, 43, 226, 0.5);
        cursor: crosshair;
    }
    #gameOverModal {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: rgba(10, 10, 25, 0.92);
        border: 2px solid #ff0055;
        border-radius: 18px;
        padding: 35px 45px;
        text-align: center;
        color: white;
        box-shadow: 0 0 40px rgba(255, 0, 85, 0.5);
        display: none;
        z-index: 20;
        backdrop-filter: blur(8px);
    }
    #gameOverModal h1 {
        color: #ff0055;
        font-size: 2.2rem;
        margin-bottom: 10px;
        text-shadow: 0 0 12px #ff0055;
    }
    #gameOverModal p {
        font-size: 1.2rem;
        margin-bottom: 22px;
        color: #e0e0ff;
    }
    #restartBtn {
        background: linear-gradient(90deg, #00f2ff, #8a2be2);
        color: white;
        border: none;
        padding: 12px 30px;
        font-size: 1.1rem;
        font-weight: bold;
        border-radius: 25px;
        cursor: pointer;
        transition: transform 0.15s, box-shadow 0.15s;
        box-shadow: 0 0 15px rgba(0, 242, 255, 0.6);
    }
    #restartBtn:hover {
        transform: scale(1.06);
        box-shadow: 0 0 25px rgba(138, 43, 226, 0.9);
    }
</style>
</head>
<body>

<div id="hud">
    <div class="score-box">🍎 Pontos: <span id="score">0</span></div>
    <div class="score-box">🏆 Recorde: <span id="highScore">0</span></div>
</div>

<canvas id="gameCanvas"></canvas>

<div id="gameOverModal">
    <h1>FIM DE JOGO</h1>
    <p>Você colidiu com seu próprio corpo!<br>Pontuação Final: <strong id="finalScore">0</strong></p>
    <button id="restartBtn" onclick="resetGame()">Jogar Novamente</button>
</div>

<script>
    const canvas = document.getElementById('gameCanvas');
    const ctx = canvas.getContext('2d');
    const scoreEl = document.getElementById('score');
    const highScoreEl = document.getElementById('highScore');
    const finalScoreEl = document.getElementById('finalScore');
    const gameOverModal = document.getElementById('gameOverModal');

    // Tamanho responsivo da tela do jogo
    let width = Math.min(window.innerWidth - 20, 1100);
    let height = Math.min(window.innerHeight - 20, 720);
    canvas.width = width;
    canvas.height = height;

    // Memória e Armazenamento (Recorde salvo no navegador)
    let highScore = localStorage.getItem('cosmicSnakeHighScore') || 0;
    highScoreEl.innerText = highScore;

    // Configuração das Estrelas (Fundo de Galáxia)
    const stars = [];
    for (let i = 0; i < 160; i++) {
        stars.push({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: Math.random() * 1.8 + 0.3,
            alpha: Math.random(),
            speed: Math.random() * 0.02 + 0.005
        });
    }

    // Frutas Variadas
    const fruitTypes = [
        { emoji: '🍎', color: '#ff4d4d' },
        { emoji: '🍇', color: '#b84dff' },
        { emoji: '🍊', color: '#ff944d' },
        { emoji: '🍓', color: '#ff3385' },
        { emoji: '🥝', color: '#80ff4d' },
        { emoji: '🍒', color: '#ff1a53' },
        { emoji: '🍍', color: '#ffd11a' }
    ];

    // Variáveis do Jogo
    let snake = [];
    let targetX = width / 2;
    let targetY = height / 2;
    let speed = 2.0; // Velocidade inicial pequena
    let angle = 0;
    let score = 0;
    let targetLength = 14;
    let fruits = [];
    let isGameOver = false;
    let portalCooldown = 0;
    let blackHoleAngle = 0;

    // Definição dos dois Buracos Negros (Portais interligados)
    const blackHoles = [
        { x: width * 0.18, y: height * 0.32, radius: 34, color1: '#8a2be2', color2: '#00f2ff' },
        { x: width * 0.82, y: height * 0.68, radius: 34, color1: '#00f2ff', color2: '#ff007f' }
    ];

    function initGame() {
        snake = [];
        const startX = width / 2;
        const startY = height / 2;
        targetLength = 16;
        for (let i = 0; i < targetLength; i++) {
            snake.push({ x: startX - i * 4, y: startY });
        }
        targetX = startX + 100;
        targetY = startY;
        angle = 0;
        speed = 2.0; // Velocidade inicial baixa
        score = 0;
        isGameOver = false;
        portalCooldown = 0;
        scoreEl.innerText = score;
        gameOverModal.style.display = 'none';

        fruits = [];
        for (let i = 0; i < 4; i++) {
            spawnFruit();
        }
    }

    function spawnFruit() {
        const margin = 50;
        let fx, fy, tooClose;
        do {
            tooClose = false;
            fx = margin + Math.random() * (width - margin * 2);
            fy = margin + Math.random() * (height - margin * 2);
            // Evita nascer dentro dos buracos negros
            for (const bh of blackHoles) {
                if (Math.hypot(fx - bh.x, fy - bh.y) < bh.radius + 35) {
                    tooClose = true;
                }
            }
        } while (tooClose);

        const type = fruitTypes[Math.floor(Math.random() * fruitTypes.length)];
        fruits.push({
            x: fx,
            y: fy,
            emoji: type.emoji,
            color: type.color,
            radius: 14,
            pulse: Math.random() * Math.PI * 2
        });
    }

    // Entradas: Mouse (Desktop)
    canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect();
        targetX = e.clientX - rect.left;
        targetY = e.clientY - rect.top;
    });

    // Entradas: Touch (Mobile)
    function handleTouch(e) {
        e.preventDefault();
        if (e.touches.length > 0) {
            const rect = canvas.getBoundingClientRect();
            targetX = e.touches[0].clientX - rect.left;
            targetY = e.touches[0].clientY - rect.top;
        }
    }
    canvas.addEventListener('touchstart', handleTouch, { passive: false });
    canvas.addEventListener('touchmove', handleTouch, { passive: false });

    function drawGalaxyBackground() {
        // Gradiente espacial profundo
        const bgGrad = ctx.createRadialGradient(
            width / 2, height / 2, 50,
            width / 2, height / 2, Math.max(width, height) * 0.75
        );
        bgGrad.addColorStop(0, '#120b2e');
        bgGrad.addColorStop(0.45, '#08051a');
        bgGrad.addColorStop(1, '#020208');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, width, height);

        // Nebulosas suaves
        const neb1 = ctx.createRadialGradient(width * 0.25, height * 0.7, 10, width * 0.25, height * 0.7, 260);
        neb1.addColorStop(0, 'rgba(138, 43, 226, 0.12)');
        neb1.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = neb1;
        ctx.fillRect(0, 0, width, height);

        const neb2 = ctx.createRadialGradient(width * 0.75, height * 0.25, 10, width * 0.75, height * 0.25, 260);
        neb2.addColorStop(0, 'rgba(0, 242, 255, 0.09)');
        neb2.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = neb2;
        ctx.fillRect(0, 0, width, height);

        // Estrelas cintilantes
        for (const s of stars) {
            s.alpha += s.speed;
            const opacity = (Math.sin(s.alpha) + 1) / 2 * 0.8 + 0.2;
            ctx.beginPath();
            ctx.arc(s.x, s.y, s.radius, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(255, 255, 255, ${opacity})`;
            ctx.fill();
        }
    }

    function drawBlackHoles() {
        blackHoleAngle += 0.04;
        blackHoles.forEach((bh) => {
            ctx.save();
            ctx.translate(bh.x, bh.y);

            // Disco de acreção brilhante
            const aura = ctx.createRadialGradient(0, 0, bh.radius * 0.4, 0, 0, bh.radius * 1.65);
            aura.addColorStop(0, '#000000');
            aura.addColorStop(0.55, bh.color1);
            aura.addColorStop(0.8, bh.color2);
            aura.addColorStop(1, 'rgba(0,0,0,0)');

            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * 1.65, 0, Math.PI * 2);
            ctx.fillStyle = aura;
            ctx.fill();

            // Espiral rotativa de energia
            ctx.rotate(blackHoleAngle);
            for (let i = 0; i < 4; i++) {
                ctx.rotate(Math.PI / 2);
                ctx.beginPath();
                ctx.arc(10, 0, bh.radius * 0.85, 0, Math.PI * 0.7);
                ctx.strokeStyle = i % 2 === 0 ? bh.color2 : '#ffffff';
                ctx.lineWidth = 2.5;
                ctx.stroke();
            }

            // Horizonte de eventos (núcleo totalmente negro)
            ctx.beginPath();
            ctx.arc(0, 0, bh.radius * 0.58, 0, Math.PI * 2);
            ctx.fillStyle = '#000000';
            ctx.fill();

            ctx.restore();
        });
    }

    function drawFruits() {
        fruits.forEach(f => {
            f.pulse += 0.07;
            const scale = 1 + Math.sin(f.pulse) * 0.12;
            ctx.save();
            ctx.translate(f.x, f.y);
            ctx.scale(scale, scale);

            // Brilho ao redor da fruta
            ctx.shadowColor = f.color;
            ctx.shadowBlur = 15;
            ctx.font = '24px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(f.emoji, 0, 1);

            ctx.restore();
        });
    }

    function drawSnake() {
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const isHead = (i === 0);
            const ratio = 1 - i / snake.length;
            const radius = isHead ? 11 : Math.max(4, 10 * ratio);

            ctx.beginPath();
            ctx.arc(seg.x, seg.y, radius, 0, Math.PI * 2);

            if (isHead) {
                ctx.fillStyle = '#00f2ff';
                ctx.shadowColor = '#00f2ff';
                ctx.shadowBlur = 15;
            } else {
                const hue = (180 + i * 2.5) % 360;
                ctx.fillStyle = `hsl(${hue}, 90%, 60%)`;
                ctx.shadowBlur = 0;
            }
            ctx.fill();

            // Olhos na cabeça
            if (isHead) {
                ctx.shadowBlur = 0;
                const eyeOffset = 5;
                const ex1 = seg.x + Math.cos(angle - 0.6) * eyeOffset;
                const ey1 = seg.y + Math.sin(angle - 0.6) * eyeOffset;
                const ex2 = seg.x + Math.cos(angle + 0.6) * eyeOffset;
                const ey2 = seg.y + Math.sin(angle + 0.6) * eyeOffset;

                ctx.fillStyle = '#ffffff';
                ctx.beginPath(); ctx.arc(ex1, ey1, 2.5, 0, Math.PI * 2); ctx.fill();
                ctx.beginPath(); ctx.arc(ex2, ey2, 2.5, 0, Math.PI * 2); ctx.fill();

                ctx.fillStyle = '#000000';
                ctx.beginPath(); ctx.arc(ex1, ey1, 1.2, 0, Math.PI * 2); ctx.fill();
                ctx.beginPath(); ctx.arc(ex2, ey2, 1.2, 0, Math.PI * 2); ctx.fill();
            }
        }
    }

    function update() {
        if (isGameOver) return;

        if (portalCooldown > 0) portalCooldown--;

        const head = snake[0];
        const dx = targetX - head.x;
        const dy = targetY - head.y;
        const distToTarget = Math.hypot(dx, dy);

        // Atualiza ângulo suavemente em direção ao mouse/touch
        if (distToTarget > 6) {
            const desiredAngle = Math.atan2(dy, dx);
            let diff = desiredAngle - angle;
            while (diff < -Math.PI) diff += Math.PI * 2;
            while (diff > Math.PI) diff -= Math.PI * 2;
            angle += diff * 0.14;
        }

        let newX = head.x + Math.cos(angle) * speed;
        let newY = head.y + Math.sin(angle) * speed;

        // Tela aberta sem obstáculos (atravessa bordas voltando do outro lado)
        if (newX < 0) newX = width;
        if (newX > width) newX = 0;
        if (newY < 0) newY = height;
        if (newY > height) newY = 0;

        // Teletransporte entre os dois Buracos Negros
        if (portalCooldown === 0) {
            for (let i = 0; i < blackHoles.length; i++) {
                const bh = blackHoles[i];
                if (Math.hypot(newX - bh.x, newY - bh.y) < bh.radius * 0.85) {
                    const other = blackHoles[(i + 1) % 2];
                    newX = other.x + Math.cos(angle) * (other.radius + 14);
                    newY = other.y + Math.sin(angle) * (other.radius + 14);
                    portalCooldown = 35; // Impede loop imediato
                    break;
                }
            }
        }

        // Adiciona nova cabeça
        snake.unshift({ x: newX, y: newY });

        // Verifica se comeu alguma fruta
        for (let i = fruits.length - 1; i >= 0; i--) {
            const f = fruits[i];
            if (Math.hypot(newX - f.x, newY - f.y) < f.radius + 10) {
                fruits.splice(i, 1);
                spawnFruit();
                score += 1; // Cada fruta equivale a 1 ponto
                targetLength += 8; // Aumenta tamanho
                speed = Math.min(7.5, speed + 0.16); // Aumenta velocidade gradualmente
                scoreEl.innerText = score;

                if (score > highScore) {
                    highScore = score;
                    highScoreEl.innerText = highScore;
                    localStorage.setItem('cosmicSnakeHighScore', highScore);
                }
            }
        }

        // Mantém o tamanho exato da cobra
        while (snake.length > targetLength) {
            snake.pop();
        }

        // Verifica colisão com o próprio corpo (ignora o pescoço logo atrás da cabeça)
        if (snake.length > 22) {
            for (let i = 18; i < snake.length; i++) {
                const seg = snake[i];
                // Só checa colisão se o segmento não acabou de cruzar a borda ou portal
                const dist = Math.hypot(newX - seg.x, newY - seg.y);
                if (dist < 7.5) {
                    triggerGameOver();
                    break;
                }
            }
        }
    }

    function triggerGameOver() {
        isGameOver = true;
        finalScoreEl.innerText = score;
        gameOverModal.style.display = 'block';
    }

    function resetGame() {
        initGame();
    }

    function loop() {
        drawGalaxyBackground();
        drawBlackHoles();
        drawFruits();
        update();
        drawSnake();
        requestAnimationFrame(loop);
    }

    // Inicia o jogo
    initGame();
    loop();
</script>
</body>
</html>
"""

# Renderiza o jogo na tela do Streamlit
components.html(game_code, height=740, scrolling=False)
