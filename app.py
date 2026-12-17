import streamlit as st
import streamlit.components.v1 as components

# Configuração da página (Armazenamento/Estado visual do Streamlit)
st.set_page_config(
    page_title="Jogo da Cobrinha - Mouse & Touch",
    page_icon="🐍",
    layout="centered"
)

st.title("🐍 Labirinto das Cobrinhas")
st.markdown("Use o **mouse** (Desktop) ou **deslize o dedo** (Mobile) para guiar a cobrinha.")

# Código do Jogo encapsulado (HTML5 Canvas + JS) para funcionar 
# perfeitamente em Desktop e Mobile dentro do Streamlit sem bugs de Pygame.
game_html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            padding: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            background-color: #0e1117;
            color: #ffffff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow: hidden;
            touch-action: none; /* Impede a tela de rolar no mobile ao jogar */
        }
        #hud {
            display: flex;
            justify-content: space-between;
            width: 100%;
            max-width: 500px;
            padding: 10px 5px;
            font-size: 18px;
            font-weight: bold;
        }
        #canvas-container {
            position: relative;
            width: 100%;
            max-width: 500px;
        }
        canvas {
            background-color: #1a1f2c;
            border: 3px solid #00d26a;
            border-radius: 10px;
            width: 100%;
            height: auto;
            display: block;
            box-shadow: 0 4px 15px rgba(0, 210, 106, 0.2);
        }
        #game-over-overlay {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(14, 17, 23, 0.85);
            border-radius: 10px;
            display: none;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
        }
        #game-over-overlay h1 {
            color: #ff4b4b;
            margin-bottom: 10px;
            font-size: 32px;
        }
        #game-over-overlay p {
            font-size: 20px;
            margin-bottom: 20px;
        }
        button {
            background-color: #00d26a;
            color: #0e1117;
            border: none;
            padding: 12px 28px;
            font-size: 18px;
            font-weight: bold;
            border-radius: 8px;
            cursor: pointer;
            transition: transform 0.1s, background-color 0.2s;
        }
        button:hover {
            background-color: #00b359;
            transform: scale(1.05);
        }
        button:active {
            transform: scale(0.95);
        }
    </style>
</head>
<body>

    <div id="hud">
        <div>Placar: <span id="score">0</span></div>
        <div>Recorde: <span id="high-score">0</span></div>
        <div>Velocidade: <span id="speed-display">1.0x</span></div>
    </div>

    <div id="canvas-container">
        <canvas id="gameCanvas" width="500" height="500"></canvas>
        
        <div id="game-over-overlay">
            <h1>Fim de Jogo!</h1>
            <p>Pontuação final: <span id="final-score">0</span></p>
            <button onclick="resetGame()">Reiniciar Jogo</button>
        </div>
    </div>

    <script>
        const canvas = document.getElementById("gameCanvas");
        const ctx = canvas.getContext("2d");

        // --- ARMAZENAMENTO (Memória Local do Navegador) ---
        let highScore = localStorage.getItem("snakeHighScore") || 0;
        document.getElementById("high-score").innerText = highScore;

        // --- CONFIGURAÇÕES E MEMÓRIA DO JOGO ---
        const fruitsList = ["🍎", "🍌", "🍇", "🍓", "🍉", "🍊", "🍍", "🍒"];
        const segmentRadius = 10;
        const fruitRadius = 14;
        
        let snake = [];
        let snakeLength = 15; // Tamanho inicial
        let speed = 2.0;      // Velocidade inicial baixa
        let angle = 0;        // Direção atual em radianos
        let targetPos = { x: canvas.width / 2 + 50, y: canvas.height / 2 };
        let score = 0;
        let isGameOver = false;
        let fruit = {};
        let animationId;

        // --- ENTRADAS (Mouse e Touch) ---
        function updateTarget(clientX, clientY) {
            const rect = canvas.getBoundingClientRect();
            const scaleX = canvas.width / rect.width;
            const scaleY = canvas.height / rect.height;
            targetPos.x = (clientX - rect.left) * scaleX;
            targetPos.y = (clientY - rect.top) * scaleY;
        }

        // Desktop: Mouse
        canvas.addEventListener("mousemove", (e) => {
            if (!isGameOver) updateTarget(e.clientX, e.clientY);
        });

        // Mobile: Touch
        canvas.addEventListener("touchmove", (e) => {
            e.preventDefault();
            if (!isGameOver && e.touches.length > 0) {
                updateTarget(e.touches[0].clientX, e.touches[0].clientY);
            }
        }, { passive: false });

        canvas.addEventListener("touchstart", (e) => {
            if (!isGameOver && e.touches.length > 0) {
                updateTarget(e.touches[0].clientX, e.touches[0].clientY);
            }
        }, { passive: false });

        // --- PROCESSOS ---
        function spawnFruit() {
            const margin = 30;
            fruit = {
                x: Math.random() * (canvas.width - margin * 2) + margin,
                y: Math.random() * (canvas.height - margin * 2) + margin,
                emoji: fruitsList[Math.floor(Math.random() * fruitsList.length)]
            };
        }

        function resetGame() {
            isGameOver = false;
            score = 0;
            speed = 2.0;
            snakeLength = 15;
            snake = [];
            
            const startX = canvas.width / 2;
            const startY = canvas.height / 2;
            for (let i = 0; i < snakeLength; i++) {
                snake.push({ x: startX - i * 2, y: startY });
            }
            
            targetPos = { x: startX + 100, y: startY };
            spawnFruit();
            
            document.getElementById("score").innerText = score;
            document.getElementById("speed-display").innerText = "1.0x";
            document.getElementById("game-over-overlay").style.display = "none";
            
            if (animationId) cancelAnimationFrame(animationId);
            gameLoop();
        }

        function triggerGameOver() {
            isGameOver = true;
            if (score > highScore) {
                highScore = score;
                localStorage.setItem("snakeHighScore", highScore);
                document.getElementById("high-score").innerText = highScore;
            }
            document.getElementById("final-score").innerText = score;
            document.getElementById("game-over-overlay").style.display = "flex";
        }

        function update() {
            if (isGameOver) return;

            const head = snake[0];
            
            // Calcula ângulo suavizado em direção ao mouse/touch
            const dx = targetPos.x - head.x;
            const dy = targetPos.y - head.y;
            const distanceToTarget = Math.hypot(dx, dy);

            if (distanceToTarget > 5) {
                angle = Math.atan2(dy, dx);
            }

            // Nova posição da cabeça
            let newX = head.x + Math.cos(angle) * speed;
            let newY = head.y + Math.sin(angle) * speed;

            // Sem obstáculos nas bordas (Wrap-around: atravessa a parede e sai do outro lado)
            if (newX < 0) newX = canvas.width;
            if (newX > canvas.width) newX = 0;
            if (newY < 0) newY = canvas.height;
            if (newY > canvas.height) newY = 0;

            snake.unshift({ x: newX, y: newY });

            // Mantém o tamanho atual da cobrinha
            while (snake.length > snakeLength) {
                snake.pop();
            }

            // Verifica colisão com a fruta
            const distToFruit = Math.hypot(newX - fruit.x, newY - fruit.y);
            if (distToFruit < segmentRadius + fruitRadius) {
                score += 1;
                snakeLength += 8; // Aumenta o tamanho
                speed += 0.25;    // Aumenta a velocidade
                
                document.getElementById("score").innerText = score;
                document.getElementById("speed-display").innerText = (speed / 2).toFixed(1) + "x";
                spawnFruit();
            }

            // Verifica colisão com ela mesma (ignora os primeiros segmentos do "pescoço")
            const safeNeck = Math.floor(25 / speed) + 12;
            for (let i = safeNeck; i < snake.length; i++) {
                const seg = snake[i];
                const distToSelf = Math.hypot(newX - seg.x, newY - seg.y);
                // Evita falso positivo quando a cobra faz wrap-around nas bordas
                if (distToSelf < segmentRadius * 0.9) {
                    triggerGameOver();
                    return;
                }
            }
        }

        // --- SAÍDA (Renderização) ---
        function draw() {
            // Limpa a tela
            ctx.fillStyle = "#1a1f2c";
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Desenha a fruta (Emoji variado)
            ctx.font = "24px Arial";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(fruit.emoji, fruit.x, fruit.y);

            // Desenha a cobrinha (do rabo para a cabeça)
            for (let i = snake.length - 1; i >= 0; i--) {
                const seg = snake[i];
                ctx.beginPath();
                ctx.arc(seg.x, seg.y, i === 0 ? segmentRadius + 2 : segmentRadius, 0, Math.PI * 2);
                
                // Gradiente de cor da cabeça para a cauda
                if (i === 0) {
                    ctx.fillStyle = "#00ff88"; // Cabeça mais brilhante
                } else {
                    const shade = Math.max(80, 210 - i * 1.2);
                    ctx.fillStyle = `rgb(0, ${shade}, 100)`;
                }
                ctx.fill();
                ctx.closePath();
            }

            // Olhos na cabeça para dar noção de direção
            const head = snake[0];
            const eyeOffset = 5;
            const eyeAngle1 = angle + Math.PI / 4;
            const eyeAngle2 = angle - Math.PI / 4;

            ctx.fillStyle = "#000";
            ctx.beginPath();
            ctx.arc(head.x + Math.cos(eyeAngle1) * eyeOffset, head.y + Math.sin(eyeAngle1) * eyeOffset, 2.2, 0, Math.PI * 2);
            ctx.arc(head.x + Math.cos(eyeAngle2) * eyeOffset, head.y + Math.sin(eyeAngle2) * eyeOffset, 2.2, 0, Math.PI * 2);
            ctx.fill();
        }

        function gameLoop() {
            update();
            draw();
            if (!isGameOver) {
                animationId = requestAnimationFrame(gameLoop);
            }
        }

        // Inicia o jogo automaticamente
        resetGame();
    </script>
</body>
</html>
"""

# Renderiza o jogo no Streamlit
components.html(game_html, height=580)
