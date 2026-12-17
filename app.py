import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# 1. CONFIGURAÇÃO E ARMAZENAMENTO / MEMÓRIA (STREAMLIT)
# ==============================================================================
st.set_page_config(
    page_title="Cosmic Serpent - Labirinto Espacial",
    page_icon="🌌",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Memória de sessão para controle de estado no servidor (útil para extensões futuras como ranking)
if "high_score" not in st.session_state:
    st.session_state.high_score = 0

# Estilização limpa para dar foco total ao jogo (Tema Espacial)
st.markdown("""
    <style>
        .stApp {
            background-color: #03050a;
            color: #e0f2fe;
        }
        header, footer {visibility: hidden;}
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            max-width: 900px;
        }
        h1 {
            text-align: center;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(90deg, #38bdf8, #c084fc, #f472b6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.2rem;
            letter-spacing: 2px;
        }
        p.subtitle {
            text-align: center;
            color: #94a3b8;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1>COSMIC SERPENT</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Controle com o <b>Mouse</b> (PC) ou <b>Touch</b> (Mobile) • Desvie dos asteroides e da própria cauda</p>", unsafe_allow_html=True)

# ==============================================================================
# 2. MOTOR DO JOGO: ENTRADAS -> PROCESSOS -> SAÍDA (CANVAS 2D DE ALTA PRECISÃO)
# ==============================================================================
GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body {
        background: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        overflow: hidden;
    }
    #game-container {
        position: relative;
        width: 100%;
        max-width: 820px;
        aspect-ratio: 4 / 3;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 0 40px rgba(56, 189, 248, 0.2), inset 0 0 20px rgba(0, 0, 0, 0.9);
        background: #02040a;
        touch-action: none; /* Impede scroll no mobile ao arrastar */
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
        top: 14px;
        left: 18px;
        right: 18px;
        display: flex;
        justify-content: space-between;
        pointer-events: none;
        z-index: 10;
    }
    .hud-box {
        background: rgba(5, 12, 28, 0.65);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 6px 14px;
        border-radius: 8px;
        color: #e0f2fe;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 0.8px;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.15);
    }
    .hud-box span { color: #38bdf8; font-size: 16px; margin-left: 6px; }
    #powerup-badge {
        position: absolute;
        top: 56px;
        left: 50%;
        transform: translateX(-50%);
        padding: 4px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        display: none;
        pointer-events: none;
        z-index: 10;
        box-shadow: 0 0 15px currentColor;
    }
    /* Tela de Fim de Jogo */
    #game-over {
        position: absolute;
        inset: 0;
        background: rgba(2, 5, 14, 0.82);
        backdrop-filter: blur(8px);
        display: none;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        z-index: 20;
        color: #fff;
        text-align: center;
    }
    #game-over h2 {
        font-size: 42px;
        letter-spacing: 4px;
        margin-bottom: 10px;
        background: linear-gradient(90deg, #f43f5e, #fb923c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 25px rgba(244, 63, 94, 0.4);
    }
    #final-stats {
        font-size: 18px;
        color: #cbd5e1;
        margin-bottom: 24px;
    }
    #final-stats b { color: #38bdf8; }
    #restart-btn {
        background: linear-gradient(135deg, #0ea5e9, #8b5cf6);
        color: white;
        border: none;
        padding: 12px 32px;
        font-size: 16px;
        font-weight: bold;
        letter-spacing: 1.5px;
        border-radius: 30px;
        cursor: pointer;
        box-shadow: 0 0 25px rgba(14, 165, 233, 0.5);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    #restart-btn:hover {
        transform: scale(1.06);
        box-shadow: 0 0 35px rgba(139, 92, 246, 0.8);
    }
</style>
</head>
<body>

<div id="game-container">
    <canvas id="canvas" width="820" height="615"></canvas>
    
    <div id="hud">
        <div class="hud-box">PLACAR <span id="score">0</span></div>
        <div class="hud-box">RECORDE <span id="highscore">0</span></div>
    </div>
    <div id="powerup-badge"></div>

    <div id="game-over">
        <h2>FIM DE JOGO</h2>
        <div id="final-stats">Placar Final: <b id="final-score">0</b> &nbsp;|&nbsp; Recorde: <b id="final-high">0</b></div>
        <button id="restart-btn">REINICIAR MISSÃO</button>
    </div>
</div>

<script>
(() => {
    const canvas = document.getElementById('canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;

    const scoreEl = document.getElementById('score');
    const highEl = document.getElementById('highscore');
    const powerupBadge = document.getElementById('powerup-badge');
    const gameOverScreen = document.getElementById('game-over');
    const finalScoreEl = document.getElementById('final-score');
    const finalHighEl = document.getElementById('final-high');
    const restartBtn = document.getElementById('restart-btn');

    // =========================================================================
    // ARMAZENAMENTO LOCAL (PERSISTÊNCIA DE RECORDE)
    // =========================================================================
    let highScore = parseInt(localStorage.getItem('cosmic_serpent_highscore') || '0', 10);
    highEl.textContent = highScore;

    // =========================================================================
    // ESTADO E VARIÁVEIS DO JOGO
    // =========================================================================
    let score = 0;
    let isGameOver = false;
    let animFrame = 0;

    // Cobra (Movimento contínuo suave por ângulo)
    let snake = [];
    let snakeAngle = 0;
    let targetAngle = 0;
    let baseSpeed = 2.0; // Velocidade inicial lenta e confortável
    let currentSpeed = baseSpeed;
    let snakeRadius = 9;
    let targetLength = 140; // Comprimento em pixels
    const segmentSpacing = 4;

    // Efeitos Visuais na Cobra (Onda de choque ao comer)
    let energyPulses = []; // { progress: 0..1, color: '#fff' }

    // Bônus Temporários
    let activePowerup = null; // 'slowmo' | 'invincible' | null
    let powerupTimer = 0;

    // Entidades
    let items = [];
    let particles = [];
    let asteroids = [];
    let blackHoles = []; // Par de portais
    let teleportCooldown = 0;

    // Camadas de Parallax e Nebulosas
    let stars = [];
    let nebulae = [];
    let cameraOffset = { x: 0, y: 0 };

    // Entrada (Mouse / Touch)
    let pointer = { x: W / 2 + 100, y: H / 2, active: false };

    // =========================================================================
    // INICIALIZAÇÃO DO UNIVERSO (FUNDO, NEBULOSAS, ESTRELAS)
    // =========================================================================
    function initUniverse() {
        stars = [];
        for (let i = 0; i < 160; i++) {
            const layer = Math.random(); // Profundidade (parallax)
            stars.push({
                x: Math.random() * W,
                y: Math.random() * H,
                r: layer < 0.6 ? Math.random() * 1.1 + 0.3 : Math.random() * 1.8 + 0.8,
                speed: 0.12 + layer * 0.45,
                alpha: 0.3 + Math.random() * 0.7,
                twinkleSpeed: 0.02 + Math.random() * 0.04,
                phase: Math.random() * Math.PI * 2
            });
        }
        nebulae = [
            { x: W * 0.25, y: H * 0.3, r: 240, color: 'rgba(88, 28, 135, 0.16)' },   // Roxa
            { x: W * 0.75, y: H * 0.7, r: 260, color: 'rgba(30, 64, 175, 0.16)' },   // Azul
            { x: W * 0.6,  y: H * 0.25, r: 190, color: 'rgba(190, 24, 93, 0.11)' }   // Magenta
        ];
    }

    function initGame() {
        score = 0;
        isGameOver = false;
        scoreEl.textContent = score;
        gameOverScreen.style.display = 'none';

        snake = [];
        const startX = W / 2;
        const startY = H / 2;
        for (let i = 0; i < 40; i++) {
            snake.push({ x: startX - i * segmentSpacing, y: startY });
        }
        snakeAngle = 0;
        targetAngle = 0;
        baseSpeed = 2.0;
        currentSpeed = baseSpeed;
        targetLength = 40;

        energyPulses = [];
        particles = [];
        items = [];
        asteroids = [];
        blackHoles = [];
        activePowerup = null;
        powerupTimer = 0;
        teleportCooldown = 0;
        powerupBadge.style.display = 'none';

        // Gera primeiros coletáveis (tela aberta sem obstáculos no início)
        spawnItem('star');
        spawnItem('star');
        spawnItem('planet');
    }

    // =========================================================================
    // ENTRADAS: MOUSE E TOUCH (MOBILE)
    // =========================================================================
    function updatePointer(clientX, clientY) {
        const rect = canvas.getBoundingClientRect();
        const scaleX = W / rect.width;
        const scaleY = H / rect.height;
        pointer.x = (clientX - rect.left) * scaleX;
        pointer.y = (clientY - rect.top) * scaleY;
        pointer.active = true;
    }

    canvas.addEventListener('mousemove', (e) => updatePointer(e.clientX, e.clientY));
    canvas.addEventListener('touchstart', (e) => {
        if (e.touches.length > 0) {
            e.preventDefault();
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });
    canvas.addEventListener('touchmove', (e) => {
        if (e.touches.length > 0) {
            e.preventDefault();
            updatePointer(e.touches[0].clientX, e.touches[0].clientY);
        }
    }, { passive: false });

    restartBtn.addEventListener('click', initGame);

    // =========================================================================
    // PROCESSO: GERAÇÃO DE ITENS, BURACOS NEGROS E ASTEROIDES
    // =========================================================================
    function randomPos(margin = 60) {
        return {
            x: margin + Math.random() * (W - margin * 2),
            y: margin + Math.random() * (H - margin * 2)
        };
    }

    function spawnItem(forcedType = null) {
        let type = forcedType;
        if (!type) {
            const r = Math.random();
            if (r < 0.60) type = 'star';         // Comum (+1 pt)
            else if (r < 0.85) type = 'planet';  // Raro (+3 pts)
            else type = 'crystal';               // Especial (Bônus + 2 pts)
        }
        const pos = randomPos(55);
        items.push({
            x: pos.x,
            y: pos.y,
            type: type,
            r: type === 'planet' ? 12 : (type === 'crystal' ? 11 : 8),
            pulse: Math.random() * Math.PI * 2,
            rotation: Math.random() * Math.PI * 2,
            power: Math.random() < 0.5 ? 'slowmo' : 'invincible'
        });
    }

    function spawnBlackHoles() {
        const p1 = randomPos(95);
        let p2 = randomPos(95);
        while (Math.hypot(p1.x - p2.x, p1.y - p2.y) < 280) {
            p2 = randomPos(95);
        }
        blackHoles = [
            { x: p1.x, y: p1.y, r: 22, angle: 0, color: '#a855f7' },
            { x: p2.x, y: p2.y, r: 22, angle: 0, color: '#06b6d4' }
        ];
    }

    function spawnAsteroid() {
        const pos = randomPos(70);
        // Evita nascer em cima da cabeça da cobra
        if (snake.length > 0 && Math.hypot(pos.x - snake[0].x, pos.y - snake[0].y) < 120) return;

        const r = 16 + Math.random() * 14;
        const points = [];
        const verts = 9;
        for (let i = 0; i < verts; i++) {
            const ang = (i / verts) * Math.PI * 2;
            const dist = r * (0.78 + Math.random() * 0.32);
            points.push({ x: Math.cos(ang) * dist, y: Math.sin(ang) * dist });
        }
        asteroids.push({
            x: pos.x,
            y: pos.y,
            r: r,
            vx: (Math.random() - 0.5) * 0.45,
            vy: (Math.random() - 0.5) * 0.45,
            rot: 0,
            rotSpeed: (Math.random() - 0.5) * 0.012,
            points: points
        });
    }

    function createExplosion(x, y, color, count = 18) {
        for (let i = 0; i < count; i++) {
            const ang = Math.random() * Math.PI * 2;
            const spd = 1 + Math.random() * 3.5;
            particles.push({
                x: x,
                y: y,
                vx: Math.cos(ang) * spd,
                vy: Math.sin(ang) * spd,
                life: 1.0,
                decay: 0.02 + Math.random() * 0.025,
                size: 1.5 + Math.random() * 2.5,
                color: color
            });
        }
    }

    function triggerGameOver() {
        isGameOver = true;
        createExplosion(snake[0].x, snake[0].y, '#f43f5e', 36);
        if (score > highScore) {
            highScore = score;
            localStorage.setItem('cosmic_serpent_highscore', highScore);
            highEl.textContent = highScore;
        }
        finalScoreEl.textContent = score;
        finalHighEl.textContent = highScore;
        gameOverScreen.style.display = 'flex';
    }

    // =========================================================================
    // LOOP DE ATUALIZAÇÃO (FÍSICA, COLISÕES E REGRAS)
    // =========================================================================
    function update() {
        if (isGameOver) return;
        animFrame++;

        // Controle do ângulo suave em direção ao ponteiro
        const head = snake[0];
        if (pointer.active) {
            targetAngle = Math.atan2(pointer.y - head.y, pointer.x - head.x);
        }
        let diff = targetAngle - snakeAngle;
        while (diff < -Math.PI) diff += Math.PI * 2;
        while (diff > Math.PI) diff -= Math.PI * 2;
        snakeAngle += diff * 0.11; // Curva fluida

        // Velocidade com bônus de câmera lenta
        if (powerupTimer > 0) {
            powerupTimer--;
            if (powerupTimer <= 0) {
                activePowerup = null;
                powerupBadge.style.display = 'none';
            }
        }
        const speedMult = activePowerup === 'slowmo' ? 0.52 : 1.0;
        currentSpeed = Math.min(baseSpeed + score * 0.045, 5.6) * speedMult;

        // Parallax sutil baseado na direção da cobra
        cameraOffset.x -= Math.cos(snakeAngle) * currentSpeed * 0.25;
        cameraOffset.y -= Math.sin(snakeAngle) * currentSpeed * 0.25;

        // Movimenta cabeça
        let nx = head.x + Math.cos(snakeAngle) * currentSpeed;
        let ny = head.y + Math.sin(snakeAngle) * currentSpeed;

        // Anel de Contenção (rebate/faísca suavemente nas bordas se invencível, ou encerra? Vamos deixar rebater com faísca para manter o foco na colisão com ela mesma e asteroides!)
        const borderMargin = 14;
        if (nx < borderMargin) {
            nx = borderMargin;
            snakeAngle = Math.PI - snakeAngle;
            createExplosion(nx, ny, '#38bdf8', 8);
        } else if (nx > W - borderMargin) {
            nx = W - borderMargin;
            snakeAngle = Math.PI - snakeAngle;
            createExplosion(nx, ny, '#38bdf8', 8);
        }
        if (ny < borderMargin) {
            ny = borderMargin;
            snakeAngle = -snakeAngle;
            createExplosion(nx, ny, '#38bdf8', 8);
        } else if (ny > H - borderMargin) {
            ny = H - borderMargin;
            snakeAngle = -snakeAngle;
            createExplosion(nx, ny, '#38bdf8', 8);
        }

        // Buracos Negros (Portais)
        if (teleportCooldown > 0) teleportCooldown--;
        if (blackHoles.length === 2 && teleportCooldown === 0) {
            for (let i = 0; i < 2; i++) {
                const bh = blackHoles[i];
                if (Math.hypot(nx - bh.x, ny - bh.y) < bh.r - 2) {
                    const exit = blackHoles[1 - i];
                    nx = exit.x + Math.cos(snakeAngle) * (exit.r + 12);
                    ny = exit.y + Math.sin(snakeAngle) * (exit.r + 12);
                    teleportCooldown = 45;
                    createExplosion(bh.x, bh.y, bh.color, 20);
                    createExplosion(exit.x, exit.y, exit.color, 20);
                    break;
                }
            }
        }

        // Atualiza corpo da cobra mantendo espaçamento uniforme
        snake.unshift({ x: nx, y: ny });
        if (snake.length > targetLength) {
            snake.pop();
        }

        // Ondas de choque percorrendo o corpo da cobra
        for (let i = energyPulses.length - 1; i >= 0; i--) {
            energyPulses[i].progress += 0.032;
            if (energyPulses[i].progress > 1) energyPulses.splice(i, 1);
        }

        // Colisão com Coletáveis
        for (let i = items.length - 1; i >= 0; i--) {
            const it = items[i];
            it.pulse += 0.07;
            it.rotation += 0.025;
            if (Math.hypot(nx - it.x, ny - it.y) < snakeRadius + it.r + 2) {
                let pts = 1;
                let pulseColor = '#fef08a';
                if (it.type === 'planet') {
                    pts = 3;
                    pulseColor = '#38bdf8';
                } else if (it.type === 'crystal') {
                    pts = 2;
                    pulseColor = it.power === 'slowmo' ? '#22d3ee' : '#f472b6';
                    activePowerup = it.power;
                    powerupTimer = 360; // ~6 segundos
                    powerupBadge.style.display = 'block';
                    powerupBadge.style.color = pulseColor;
                    powerupBadge.style.border = `1px solid ${pulseColor}`;
                    powerupBadge.style.background = 'rgba(5,12,28,0.85)';
                    powerupBadge.textContent = it.power === 'slowmo' ? '⏳ CÂMERA LENTA ATIVA' : '🛡 INVENCIBILIDADE ATIVA';
                }

                score += pts;
                scoreEl.textContent = score;
                targetLength += pts * 5;
                energyPulses.push({ progress: 0, color: pulseColor });
                createExplosion(it.x, it.y, pulseColor, 20);
                items.splice(i, 1);
                spawnItem();

                // Progressão do Universo: Desbloqueia Portais e Asteroides conforme o placar cresce
                if (score >= 4 && blackHoles.length === 0) {
                    spawnBlackHoles();
                }
                if (score >= 8 && asteroids.length < Math.min(Math.floor(score / 6), 5)) {
                    spawnAsteroid();
                }
            }
        }

        // Atualiza Asteroides e Colisão
        for (const ast of asteroids) {
            ast.x += ast.vx * (activePowerup === 'slowmo' ? 0.5 : 1);
            ast.y += ast.vy * (activePowerup === 'slowmo' ? 0.5 : 1);
            ast.rot += ast.rotSpeed;

            if (ast.x < ast.r + 14 || ast.x > W - ast.r - 14) ast.vx *= -1;
            if (ast.y < ast.r + 14 || ast.y > H - ast.r - 14) ast.vy *= -1;

            if (activePowerup !== 'invincible') {
                if (Math.hypot(nx - ast.x, ny - ast.y) < ast.r + snakeRadius - 4) {
                    triggerGameOver();
                    return;
                }
            }
        }

        // Colisão com a própria cauda (ignorando os primeiros segmentos próximos à cabeça)
        if (activePowerup !== 'invincible' && snake.length > 26) {
            for (let i = 24; i < snake.length; i += 2) {
                const seg = snake[i];
                if (Math.hypot(nx - seg.x, ny - seg.y) < snakeRadius * 1.15) {
                    triggerGameOver();
                    return;
                }
            }
        }

        // Atualiza Partículas
        for (let i = particles.length - 1; i >= 0; i--) {
            const p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.life -= p.decay;
            if (p.life <= 0) particles.splice(i, 1);
        }
    }

    // =========================================================================
    // SAÍDA: RENDERIZAÇÃO REALISTA E DETALHADA
    // =========================================================================
    function drawBackground() {
        // Fundo espacial profundo
        const bgGrad = ctx.createRadialGradient(W / 2, H / 2, 50, W / 2, H / 2, W * 0.75);
        bgGrad.addColorStop(0, '#070f26');
        bgGrad.addColorStop(1, '#02040a');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, W, H);

        // Nebulosas translúcidas
        for (const neb of nebulae) {
            const nx = (neb.x + cameraOffset.x * 0.1 + W) % W;
            const ny = (neb.y + cameraOffset.y * 0.1 + H) % H;
            const g = ctx.createRadialGradient(nx, ny, 10, nx, ny, neb.r);
            g.addColorStop(0, neb.color);
            g.addColorStop(1, 'rgba(0,0,0,0)');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(nx, ny, neb.r, 0, Math.PI * 2);
            ctx.fill();
        }

        // Grade holográfica sutil (Radar estelar)
        ctx.strokeStyle = 'rgba(56, 189, 248, 0.065)';
        ctx.lineWidth = 1;
        const gridSize = 48;
        const offX = (cameraOffset.x * 0.25) % gridSize;
        const offY = (cameraOffset.y * 0.25) % gridSize;
        ctx.beginPath();
        for (let x = offX; x < W; x += gridSize) {
            ctx.moveTo(x, 0);
            ctx.lineTo(x, H);
        }
        for (let y = offY; y < H; y += gridSize) {
            ctx.moveTo(0, y);
            ctx.lineTo(W, y);
        }
        ctx.stroke();

        // Estrelas em Parallax com brilho variável
        for (const s of stars) {
            const sx = ((s.x + cameraOffset.x * s.speed) % W + W) % W;
            const sy = ((s.y + cameraOffset.y * s.speed) % H + H) % H;
            const twinkle = 0.65 + Math.sin(animFrame * s.twinkleSpeed + s.phase) * 0.35;
            ctx.fillStyle = `rgba(224, 242, 254, ${s.alpha * twinkle})`;
            ctx.beginPath();
            ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    function drawContainmentRing() {
        const head = snake[0];
        const distToEdge = Math.min(head.x, W - head.x, head.y, H - head.y);
        const danger = Math.max(0, 1 - distToEdge / 75);
        ctx.save();
        ctx.strokeStyle = danger > 0 ? `rgba(56, 189, 248, ${0.35 + danger * 0.65})` : 'rgba(56, 189, 248, 0.28)';
        ctx.lineWidth = 3 + danger * 3;
        ctx.shadowColor = '#38bdf8';
        ctx.shadowBlur = 10 + danger * 20;
        ctx.strokeRect(4, 4, W - 8, H - 8);
        ctx.restore();
    }

    function drawBlackHoles() {
        for (const bh of blackHoles) {
            bh.angle += 0.04;
            ctx.save();
            ctx.translate(bh.x, bh.y);

            // Disco de acreção externo
            const g = ctx.createRadialGradient(0, 0, bh.r * 0.35, 0, 0, bh.r * 1.9);
            g.addColorStop(0, '#000000');
            g.addColorStop(0.45, bh.color);
            g.addColorStop(1, 'rgba(0,0,0,0)');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(0, 0, bh.r * 1.9, 0, Math.PI * 2);
            ctx.fill();

            // Espiral energética
            ctx.rotate(bh.angle);
            ctx.strokeStyle = bh.color;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.arc(0, 0, bh.r * 0.95, 0, Math.PI * 1.3);
            ctx.stroke();

            // Horizonte de eventos
            ctx.fillStyle = '#020205';
            ctx.beginPath();
            ctx.arc(0, 0, bh.r * 0.58, 0, Math.PI * 2);
            ctx.fill();

            ctx.restore();
        }
    }

    function drawAsteroids() {
        for (const ast of asteroids) {
            ctx.save();
            ctx.translate(ast.x, ast.y);
            ctx.rotate(ast.rot);
            ctx.beginPath();
            ctx.moveTo(ast.points[0].x, ast.points[0].y);
            for (let i = 1; i < ast.points.length; i++) {
                ctx.lineTo(ast.points[i].x, ast.points[i].y);
            }
            ctx.closePath();
            const g = ctx.createRadialGradient(-4, -4, 2, 0, 0, ast.r);
            g.addColorStop(0, '#64748b');
            g.addColorStop(1, '#1e293b');
            ctx.fillStyle = g;
            ctx.fill();
            ctx.strokeStyle = '#94a3b8';
            ctx.lineWidth = 1.5;
            ctx.stroke();
            ctx.restore();
        }
    }

    function drawItems() {
        for (const it of items) {
            const scale = 1 + Math.sin(it.pulse) * 0.1;
            ctx.save();
            ctx.translate(it.x, it.y);
            ctx.scale(scale, scale);

            if (it.type === 'star') {
                ctx.shadowColor = '#facc15';
                ctx.shadowBlur = 16;
                ctx.fillStyle = '#fef08a';
                ctx.rotate(it.rotation);
                ctx.beginPath();
                for (let i = 0; i < 8; i++) {
                    const rad = i % 2 === 0 ? it.r + 2 : it.r * 0.42;
                    const a = (i * Math.PI) / 4;
                    if (i === 0) ctx.moveTo(Math.cos(a) * rad, Math.sin(a) * rad);
                    else ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad);
                }
                ctx.closePath();
                ctx.fill();
            } else if (it.type === 'planet') {
                ctx.shadowColor = '#38bdf8';
                ctx.shadowBlur = 18;
                // Anel traseiro
                ctx.strokeStyle = 'rgba(186, 230, 253, 0.75)';
                ctx.lineWidth = 2.5;
                ctx.beginPath();
                ctx.ellipse(0, 0, it.r + 7, 4, -0.45, Math.PI, Math.PI * 2);
                ctx.stroke();

                // Esfera do planeta
                const g = ctx.createRadialGradient(-4, -4, 2, 0, 0, it.r);
                g.addColorStop(0, '#bae6fd');
                g.addColorStop(0.6, '#0284c7');
                g.addColorStop(1, '#0c4a6e');
                ctx.fillStyle = g;
                ctx.beginPath();
                ctx.arc(0, 0, it.r - 1, 0, Math.PI * 2);
                ctx.fill();

                // Anel frontal
                ctx.beginPath();
                ctx.ellipse(0, 0, it.r + 7, 4, -0.45, 0, Math.PI);
                ctx.stroke();
            } else if (it.type === 'crystal') {
                const col = it.power === 'slowmo' ? '#22d3ee' : '#f472b6';
                ctx.shadowColor = col;
                ctx.shadowBlur = 22;
                ctx.fillStyle = col;
                ctx.rotate(it.rotation * 1.4);
                ctx.beginPath();
                ctx.moveTo(0, -it.r - 3);
                ctx.lineTo(it.r - 2, 0);
                ctx.lineTo(0, it.r + 3);
                ctx.lineTo(-it.r + 2, 0);
                ctx.closePath();
                ctx.fill();
                ctx.fillStyle = '#ffffff';
                ctx.beginPath();
                ctx.arc(0, 0, 3, 0, Math.PI * 2);
                ctx.fill();
            }
            ctx.restore();
        }
    }

    function drawSnake() {
        const isInv = activePowerup === 'invincible';
        for (let i = snake.length - 1; i >= 0; i--) {
            const seg = snake[i];
            const t = i / snake.length; // 0 na cabeça -> 1 na cauda
            const r = snakeRadius * (1 - t * 0.55);

            // Verifica se há alguma onda de choque passando por este segmento
            let pulseBoost = 0;
            let pulseCol = null;
            for (const p of energyPulses) {
                const dist = Math.abs(t - p.progress);
                if (dist < 0.08) {
                    pulseBoost = Math.max(pulseBoost, 1 - dist / 0.08);
                    pulseCol = p.color;
                }
            }

            ctx.save();
            const hue = isInv ? (animFrame * 6 + i * 5) % 360 : (190 + t * 90);
            ctx.fillStyle = pulseBoost > 0.2 ? pulseCol : `hsl(${hue}, 95%, ${60 - t * 20}%)`;
            if (i === 0 || pulseBoost > 0.1 || isInv) {
                ctx.shadowColor = pulseBoost > 0.1 ? pulseCol : `hsl(${hue}, 100%, 60%)`;
                ctx.shadowBlur = i === 0 ? 18 : 10 + pulseBoost * 14;
            }
            ctx.beginPath();
            ctx.arc(seg.x, seg.y, r + pulseBoost * 3.5, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }

        // Olhos bioluminescentes na cabeça
        const head = snake[0];
        ctx.save();
        ctx.translate(head.x, head.y);
        ctx.rotate(snakeAngle);
        ctx.fillStyle = '#ffffff';
        ctx.beginPath();
        ctx.arc(3, -3.5, 2.2, 0, Math.PI * 2);
        ctx.arc(3, 3.5, 2.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }

    function drawParticles() {
        for (const p of particles) {
            ctx.save();
            ctx.globalAlpha = Math.max(0, p.life);
            ctx.fillStyle = p.color;
            ctx.shadowColor = p.color;
            ctx.shadowBlur = 8;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }
    }

    function loop() {
        update();
        drawBackground();
        drawContainmentRing();
        drawBlackHoles();
        drawAsteroids();
        drawItems();
        drawSnake();
        drawParticles();
        requestAnimationFrame(loop);
    }

    initUniverse();
    initGame();
    loop();
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=640, scrolling=False)
