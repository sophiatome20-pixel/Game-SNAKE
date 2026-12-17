
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Cosmic Snake 3D",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    .stApp {
        background: #030611;
        color: white;
    }
    header, footer, #MainMenu {
        visibility: hidden;
    }
    .block-container {
        padding: 1rem 1rem 0 1rem;
        max-width: 1500px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; padding:8px 0 12px 0;">
    <h1 style="
        color:#70eaff;
        font-size:38px;
        letter-spacing:7px;
        text-shadow:0 0 15px #00bfff, 0 0 35px #713cff;
        margin-bottom:0;">
        COSMIC SNAKE
    </h1>
    <p style="
        color:#a5b5d8;
        letter-spacing:4px;
        font-size:12px;">
        SPACE SURVIVAL • 3D GALAXY EDITION
    </p>
</div>
""", unsafe_allow_html=True)

game = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport"
content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    overflow: hidden;
    background: #02040c;
    font-family: Arial, sans-serif;
    color: white;
    touch-action: none;
}

#container {
    width: 100%;
    position: relative;
}

canvas {
    width: 100%;
    height: 650px;
    display: block;
    border: 1px solid rgba(64, 218, 255, 0.45);
    border-radius: 14px;
    box-shadow:
        0 0 20px rgba(0, 190, 255, .16),
        inset 0 0 30px rgba(0, 100, 255, .1);
    background: #020611;
    touch-action: none;
}

#hud {
    position: absolute;
    top: 15px;
    left: 15px;
    right: 15px;
    display: flex;
    justify-content: space-between;
    pointer-events: none;
    z-index: 2;
    gap: 8px;
}

.panel {
    background: rgba(3, 12, 32, .78);
    border: 1px solid rgba(67, 215, 255, .4);
    border-radius: 10px;
    padding: 10px 16px;
    box-shadow: 0 0 12px rgba(0, 180, 255, .12);
    backdrop-filter: blur(8px);
}

.panel small {
    color: #86b7dc;
    font-size: 10px;
    letter-spacing: 2px;
}

.panel strong {
    display: block;
    color: #6cecff;
    font-size: 23px;
    margin-top: 3px;
}

#overlay {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(0, 3, 15, .78);
    z-index: 5;
    border-radius: 14px;
    text-align: center;
    padding: 20px;
}

#overlayContent {
    background: rgba(5, 15, 40, .94);
    border: 1px solid #36d9ff;
    box-shadow: 0 0 35px rgba(0, 190, 255, .3);
    border-radius: 18px;
    padding: 30px 35px;
    max-width: 390px;
    width: 100%;
}

#overlay h2 {
    color: #73eaff;
    letter-spacing: 4px;
    text-shadow: 0 0 15px #00c8ff;
    font-size: 27px;
}

#overlay p {
    color: #b4c7e8;
    line-height: 1.6;
    font-size: 14px;
}

#startButton {
    background: linear-gradient(135deg, #00aaff, #743cff);
    border: none;
    padding: 14px 32px;
    color: white;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 2px;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 0 20px rgba(0, 180, 255, .4);
}

#startButton:hover {
    filter: brightness(1.25);
}

#bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding: 10px 5px;
    color: #9cb5d7;
    font-size: 11px;
}

#bonus {
    color: #e5aaff;
    font-weight: bold;
}

@media(max-width:600px) {
    canvas {
        height: 570px;
    }

    .panel {
        padding: 7px 9px;
    }

    .panel strong {
        font-size: 17px;
    }

    .panel small {
        font-size: 8px;
    }

    #hud {
        top: 9px;
        left: 8px;
        right: 8px;
    }

    #bottom {
        font-size: 9px;
    }

    #overlayContent {
        padding: 23px 15px;
    }
}
</style>
</head>

<body>

<div id="container">

    <canvas id="game"></canvas>

    <div id="hud">
        <div class="panel">
            <small>PONTUAÇÃO</small>
            <strong id="score">0</strong>
        </div>

        <div class="panel">
            <small>COMPRIMENTO</small>
            <strong id="length">5</strong>
        </div>

        <div class="panel">
            <small>NÍVEL</small>
            <strong id="level">1</strong>
        </div>
    </div>

    <div id="overlay">
        <div id="overlayContent">
            <h2 id="overlayTitle">COSMIC SNAKE</h2>
            <p id="overlayText">
                Explore o universo, colete energia e sobreviva
                aos perigos do espaço.<br><br>
                Utilize o mouse ou toque na tela para direcionar
                sua cobrinha.
            </p>
            <button id="startButton">INICIAR JOGO</button>
        </div>
    </div>

</div>

<div id="bottom">
    <span>◉ MOUSE / TOUCH: DIRECIONAR</span>
    <span id="bonus">SISTEMA NORMAL</span>
    <span>SPACE SURVIVAL</span>
</div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const scoreElement = document.getElementById("score");
const lengthElement = document.getElementById("length");
const levelElement = document.getElementById("level");
const bonusElement = document.getElementById("bonus");

const overlay = document.getElementById("overlay");
const overlayTitle = document.getElementById("overlayTitle");
const overlayText = document.getElementById("overlayText");
const startButton = document.getElementById("startButton");

let W, H, dpr;
let running = false;
let gameOver = false;
let score = 0;
let level = 1;
let speed = 1.6;
let frame = 0;
let slowUntil = 0;
let shieldUntil = 0;
let lastTime = 0;
let accumulator = 0;

let snake = [];
let particles = [];
let stars = [];
let asteroids = [];
let fruits = [];

let target = {x: 0, y: 0};
let direction = {x: 1, y: 0};

let portals = [];
let portalCooldown = 0;

const TAU = Math.PI * 2;

function resize() {
    const rect = canvas.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = rect.width;
    H = rect.height;

    canvas.width = W * dpr;
    canvas.height = H * dpr;

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    if (!snake.length) {
        target = {x: W / 2 + 100, y: H / 2};
    }
}

window.addEventListener("resize", resize);
resize();

function rand(min, max) {
    return Math.random() * (max - min) + min;
}

function distance(a, b) {
    return Math.hypot(a.x - b.x, a.y - b.y);
}

function createStars() {
    stars = [];

    for (let i = 0; i < 180; i++) {
        stars.push({
            x: Math.random() * W,
            y: Math.random() * H,
            size: rand(.4, 2.2),
            alpha: rand(.2, .9),
            layer: rand(.2, 1.5),
            phase: rand(0, TAU)
        });
    }
}

function createSnake() {
    snake = [];

    const x = W / 2;
    const y = H / 2;

    for (let i = 0; i < 5; i++) {
        snake.push({
            x: x - i * 12,
            y: y,
            glow: 0
        });
    }

    direction = {x: 1, y: 0};
}

function createFruit() {
    const r = Math.random();

    let type;

    if (r < .65) {
        type = "star";
    } else if (r < .90) {
        type = "planet";
    } else {
        type = "crystal";
    }

    const margin = 45;

    fruits.push({
        x: rand(margin, W - margin),
        y: rand(margin, H - margin),
        type: type,
        rotation: rand(0, TAU),
        pulse: rand(0, TAU)
    });
}

function createPortals() {
    portals = [
        {x: W * .24, y: H * .43, radius: 23, phase: 0},
        {x: W * .76, y: H * .62, radius: 23, phase: 2}
    ];
}

function createAsteroid() {
    const margin = 65;

    asteroids.push({
        x: rand(margin, W - margin),
        y: rand(margin, H - margin),
        radius: rand(12, 22),
        rotation: rand(0, TAU),
        sides: Math.floor(rand(6, 10))
    });
}

function resetGame() {
    score = 0;
    level = 1;
    speed = 1.6;
    frame = 0;

    slowUntil = 0;
    shieldUntil = 0;
    portalCooldown = 0;

    particles = [];
    asteroids = [];
    fruits = [];

    createSnake();
    createStars();
    createPortals();

    for (let i = 0; i < 5; i++) {
        createFruit();
    }

    updateHUD();

    running = true;
    gameOver = false;
    accumulator = 0;
    lastTime = performance.now();

    overlay.style.display = "none";

    requestAnimationFrame(loop);
}

function updateHUD() {
    scoreElement.textContent = score;
    lengthElement.textContent = snake.length;
    levelElement.textContent = level;
}

function setTarget(e) {
    const rect = canvas.getBoundingClientRect();

    target.x = e.clientX - rect.left;
    target.y = e.clientY - rect.top;
}

canvas.addEventListener("pointermove", e => {
    setTarget(e);
});

canvas.addEventListener("pointerdown", e => {
    setTarget(e);
});

function addParticles(x, y, color, amount = 15) {
    for (let i = 0; i < amount; i++) {
        const angle = rand(0, TAU);
        const force = rand(1, 4);

        particles.push({
            x, y,
            vx: Math.cos(angle) * force,
            vy: Math.sin(angle) * force,
            life: 1,
            color: color,
            size: rand(1, 4)
        });
    }
}

function updateParticles(dt) {
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];

        p.x += p.vx * dt * 60;
        p.y += p.vy * dt * 60;
        p.life -= dt * 1.6;

        if (p.life <= 0) {
            particles.splice(i, 1);
        }
    }
}

function drawParticles() {
    particles.forEach(p => {
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.shadowBlur = 12;
        ctx.shadowColor = p.color;

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size * p.life, 0, TAU);
        ctx.fill();
    });

    ctx.globalAlpha = 1;
    ctx.shadowBlur = 0;
}

function drawBackground() {
    const gradient = ctx.createLinearGradient(0, 0, W, H);

    gradient.addColorStop(0, "#020510");
    gradient.addColorStop(.5, "#090c27");
    gradient.addColorStop(1, "#030617");

    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, W, H);

    // Nebulosas coloridas
    const nebulas = [
        [W * .2, H * .3, 150, "rgba(98,35,180,.15)"],
        [W * .8, H * .7, 190, "rgba(0,120,210,.13)"],
        [W * .6, H * .2, 130, "rgba(220,40,150,.10)"]
    ];

    nebulas.forEach(n => {
        const g = ctx.createRadialGradient(
            n[0], n[1], 0,
            n[0], n[1], n[2]
        );

        g.addColorStop(0, n[3]);
        g.addColorStop(1, "transparent");

        ctx.fillStyle = g;
        ctx.fillRect(
            n[0] - n[2],
            n[1] - n[2],
            n[2] * 2,
            n[2] * 2
        );
    });

    // Grade holográfica
    ctx.strokeStyle = "rgba(75,190,255,.055)";
    ctx.lineWidth = 1;

    const grid = 40;

    for (let x = 0; x < W; x += grid) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, H);
        ctx.stroke();
    }

    for (let y = 0; y < H; y += grid) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(W, y);
        ctx.stroke();
    }

    // Estrelas com parallax
    stars.forEach(s => {
        const shiftX = Math.sin(frame * .006) * s.layer * 3;
        const shiftY = Math.cos(frame * .004) * s.layer * 3;

        const twinkle = .65 + .35 * Math.sin(frame * .04 + s.phase);

        ctx.globalAlpha = s.alpha * twinkle;
        ctx.fillStyle = "#d9f6ff";

        ctx.beginPath();
        ctx.arc(
            (s.x + shiftX + W) % W,
            (s.y + shiftY + H) % H,
            s.size,
            0,
            TAU
        );
        ctx.fill();
    });

    ctx.globalAlpha = 1;

    // Campo de contenção
    const edge = 14 + Math.sin(frame * .07) * 3;

    ctx.strokeStyle = "rgba(30,205,255,.25)";
    ctx.lineWidth = 2;
    ctx.shadowColor = "#00cfff";
    ctx.shadowBlur = 12;

    ctx.strokeRect(edge, edge, W - edge * 2, H - edge * 2);

    ctx.shadowBlur = 0;
}

function drawSnake() {
    // Corpo: cauda até a cabeça
    for (let i = snake.length - 1; i >= 0; i--) {
        const s = snake[i];
        const t = 1 - i / snake.length;

        const radius = 7 + t * 4;

        const glow = ctx.createRadialGradient(
            s.x - 3, s.y - 4, 1,
            s.x, s.y, radius * 1.8
        );

        glow.addColorStop(0, "#d8ffff");
        glow.addColorStop(.25, "#31eaff");
        glow.addColorStop(.65, "#087bbf");
        glow.addColorStop(1, "#071a45");

        ctx.save();

        ctx.shadowColor = "#00cfff";
        ctx.shadowBlur = 12 + t * 8;

        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(s.x, s.y, radius, 0, TAU);
        ctx.fill();

        ctx.strokeStyle = "rgba(180,250,255,.7)";
        ctx.lineWidth = 1;
        ctx.stroke();

        // Brilho percorrendo o corpo
        if (s.glow > 0) {
            ctx.globalAlpha = s.glow;
            ctx.fillStyle = "#ffffff";
            ctx.beginPath();
            ctx.arc(s.x, s.y, radius + 2, 0, TAU);
            ctx.fill();
        }

        ctx.restore();
    }

    // Cabeça
    const head = snake[0];

    ctx.save();

    ctx.translate(head.x, head.y);
    ctx.rotate(Math.atan2(direction.y, direction.x));

    ctx.shadowColor = "#00eaff";
    ctx.shadowBlur = 20;

    const headGradient = ctx.createRadialGradient(
        -4, -5, 1, 0, 0, 14
    );

    headGradient.addColorStop(0, "#ffffff");
    headGradient.addColorStop(.3, "#8cffff");
    headGradient.addColorStop(.7, "#00a8e0");
    headGradient.addColorStop(1, "#071c4d");

    ctx.fillStyle = headGradient;

    ctx.beginPath();
    ctx.ellipse(0, 0, 15, 12, 0, 0, TAU);
    ctx.fill();

    // Olhos
    ctx.fillStyle = "#ffffff";

    ctx.beginPath();
    ctx.arc(5, -5, 2.5, 0, TAU);
    ctx.arc(5, 5, 2.5, 0, TAU);
    ctx.fill();

    ctx.fillStyle = "#00304e";

    ctx.beginPath();
    ctx.arc(6, -5, 1, 0, TAU);
    ctx.arc(6, 5, 1, 0, TAU);
    ctx.fill();

    ctx.restore();

    // Escudo de invencibilidade
    if (performance.now() < shieldUntil) {
        ctx.save();
        ctx.strokeStyle = "rgba(180,100,255,.8)";
        ctx.lineWidth = 2;
        ctx.shadowColor = "#bb55ff";
        ctx.shadowBlur = 20;

        ctx.beginPath();
        ctx.arc(head.x, head.y, 24 + Math.sin(frame * .15) * 3, 0, TAU);
        ctx.stroke();

        ctx.restore();
    }
}

function drawStar(x, y, r, color) {
    ctx.beginPath();

    for (let i = 0; i < 10; i++) {
        const angle = -Math.PI / 2 + i * Math.PI / 5;
        const radius = i % 2 === 0 ? r : r * .42;

        const px = x + Math.cos(angle) * radius;
        const py = y + Math.sin(angle) * radius;

        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
    }

    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
}

function drawFruits() {
    fruits.forEach(f => {
        const pulse = Math.sin(frame * .08 + f.pulse) * 2;

        ctx.save();
        ctx.translate(f.x, f.y);
        ctx.rotate(f.rotation + frame * .012);

        if (f.type === "star") {
            ctx.shadowColor = "#ffe58a";
            ctx.shadowBlur = 20;

            const g = ctx.createRadialGradient(-3, -3, 1, 0, 0, 13);

            g.addColorStop(0, "#ffffff");
            g.addColorStop(.4, "#fff6a0");
            g.addColorStop(1, "#ff9900");

            drawStar(0, 0, 11 + pulse, g);

        } else if (f.type === "planet") {
            ctx.shadowColor = "#b36bff";
            ctx.shadowBlur = 22;

            // Anel
            ctx.strokeStyle = "#f2a6ff";
            ctx.lineWidth = 3;

            ctx.beginPath();
            ctx.ellipse(0, 0, 18, 7, -.3, 0, TAU);
            ctx.stroke();

            const g = ctx.createRadialGradient(-5, -6, 1, 0, 0, 13);

            g.addColorStop(0, "#ffe0ff");
            g.addColorStop(.4, "#c36aff");
            g.addColorStop(1, "#321080");

            ctx.fillStyle = g;

            ctx.beginPath();
            ctx.arc(0, 0, 10 + pulse * .3, 0, TAU);
            ctx.fill();

        } else {
            ctx.shadowColor = "#4dffff";
            ctx.shadowBlur = 25;

            const g = ctx.createLinearGradient(-10, -12, 10, 12);

            g.addColorStop(0, "#ffffff");
            g.addColorStop(.5, "#3fffff");
            g.addColorStop(1, "#1260ff");

            ctx.fillStyle = g;

            ctx.beginPath();
            ctx.moveTo(0, -15 - pulse);
            ctx.lineTo(11, -3);
            ctx.lineTo(7, 11);
            ctx.lineTo(-7, 11);
            ctx.lineTo(-11, -3);
            ctx.closePath();
            ctx.fill();

            ctx.strokeStyle = "#d9ffff";
            ctx.stroke();
        }

        ctx.restore();
    }

    ctx.shadowBlur = 0;
}

function drawPortals() {
    portals.forEach((p, index) => {
        ctx.save();

        ctx.translate(p.x, p.y);
        ctx.rotate(frame * .025 * (index === 0 ? 1 : -1));

        const g = ctx.createRadialGradient(0, 0, 2, 0, 0, 28);

        g.addColorStop(0, "#000000");
        g.addColorStop(.55, "#090020");
        g.addColorStop(.75, "#8e40ff");
        g.addColorStop(1, "rgba(0,180,255,0)");

        ctx.fillStyle = g;
        ctx.shadowColor = "#9e46ff";
        ctx.shadowBlur = 25;

        ctx.beginPath();
        ctx.arc(0, 0, 29, 0, TAU);
        ctx.fill();

        ctx.strokeStyle = "#b87aff";
        ctx.lineWidth = 2;

        ctx.beginPath();
        ctx.ellipse(0, 0, 28, 12, 0, 0, TAU);
        ctx.stroke();

        ctx.restore();
    });
}

function drawAsteroids() {
    asteroids.forEach(a => {
        ctx.save();

        ctx.translate(a.x, a.y);
        ctx.rotate(a.rotation);

        const g = ctx.createRadialGradient(
            -a.radius * .4,
            -a.radius * .4,
            1,
            0, 0,
            a.radius * 1.5
        );

        g.addColorStop(0, "#b5a9a0");
        g.addColorStop(.5, "#655e68");
        g.addColorStop(1, "#191b2b");

        ctx.fillStyle = g;
        ctx.shadowColor = "#a07c78";
        ctx.shadowBlur = 8;

        ctx.beginPath();

        for (let i = 0; i < a.sides; i++) {
            const angle = i / a.sides * TAU;
            const r = a.radius * (i % 2 ? .83 : 1.08);

            const x = Math.cos(angle) * r;
            const y = Math.sin(angle) * r;

            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }

        ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = "#a69a9a";
        ctx.stroke();

        ctx.restore();
    });
}

function eatFruit(index) {
    const fruit = fruits[index];
    let points = 1;
    let color = "#ffe58a";

    if (fruit.type === "planet") {
        points = 3;
        color = "#d18aff";

    } else if (fruit.type === "crystal") {
        points = 5;
        color = "#3fffff";

        if (Math.random() < .5) {
            slowUntil = performance.now() + 5000;
            bonusElement.textContent = "CÂMERA LENTA ATIVADA";
        } else {
            shieldUntil = performance.now() + 5000;
            bonusElement.textContent = "INVENCIBILIDADE ATIVADA";
        }
    }

    score += points;

    // Crescimento
    for (let i = 0; i < points * 2; i++) {
        const tail = snake[snake.length - 1];

        snake.push({
            x: tail.x,
            y: tail.y,
            glow: 1
        });
    }

    // Onda de energia
    snake.forEach((s, i) => {
        s.glow = 1;
        setTimeout(() => {
            if (snake[i]) snake[i].glow = 0;
        }, i * 30);
    });

    addParticles(fruit.x, fruit.y, color, 25);

    fruits.splice(index, 1);
    createFruit();

    // Aumenta a dificuldade
    const newLevel = Math.floor(score / 10) + 1;

    if (newLevel > level) {
        level = newLevel;
        speed = Math.min(4.2, speed + .3);
        createAsteroid();
    }

    if (level >= 4 && asteroids.length < 8 && Math.random() < .2) {
        createAsteroid();
    }

    updateHUD();
}

function updateSnake(dt) {
    const head = snake[0];

    const dx = target.x - head.x;
    const dy = target.y - head.y;

    const desiredAngle = Math.atan2(dy, dx);
    const currentAngle = Math.atan2(direction.y, direction.x);

    let difference = desiredAngle - currentAngle;

    while (difference > Math.PI) difference -= TAU;
    while (difference < -Math.PI) difference += TAU;

    // Limita a velocidade de rotação
    const turn = Math.max(
        -.065 * dt * 60,
        Math.min(.065 * dt * 60, difference)
    );

    const angle = currentAngle + turn;

    direction.x = Math.cos(angle);
    direction.y = Math.sin(angle);

    const effectiveSpeed = performance.now() < slowUntil
        ? speed * .55
        : speed;

    const movement = effectiveSpeed * dt * 60;

    const newHead = {
        x: head.x + direction.x * movement,
        y: head.y + direction.y * movement,
        glow: 0
    };

    snake.unshift(newHead);

    snake.pop();

    // Colisão com a própria cobrinha
    if (performance.now() >= shieldUntil) {
        for (let i = 12; i < snake.length; i++) {
            if (distance(newHead, snake[i]) < 11) {
                endGame();
                return;
            }
        }
    }

    // Limites da arena
    const margin = 16;

    if (
        newHead.x < margin ||
        newHead.x > W - margin ||
        newHead.y < margin ||
        newHead.y > H - margin
    ) {
        if (performance.now() >= shieldUntil) {
            endGame();
            return;
        } else {
            // O escudo protege, mas não permite sair da arena.
            newHead.x = Math.max(margin, Math.min(W - margin, newHead.x));
            newHead.y = Math.max(margin, Math.min(H - margin, newHead.y));
        }
    }

    // Colisão com frutas
    for (let i = fruits.length - 1; i >= 0; i--) {
        if (distance(newHead, fruits[i]) < 21) {
            eatFruit(i);
        }
    }

    // Portais
    if (portalCooldown <= 0) {
        for (let i = 0; i < portals.length; i++) {
            const p = portals[i];

            if (distance(newHead, p) < p.radius) {
                const other = portals[1 - i];

                newHead.x = other.x + direction.x * 35;
                newHead.y = other.y + direction.y * 35;

                portalCooldown = 60;

                addParticles(p.x, p.y, "#b45cff", 20);
                addParticles(other.x, other.y, "#40ddff", 20);

                break;
            }
        }
    }

    if (portalCooldown > 0) {
        portalCooldown -= dt * 60;
    }

    // Colisão com asteroides
    if (performance.now() >= shieldUntil) {
        for (const a of asteroids) {
            if (distance(newHead, a) < a.radius + 8) {
                endGame();
                return;
            }
        }
    }

    // Atualiza brilho
    snake.forEach(s => {
        s.glow = Math.max(0, s.glow - dt * 2);
    });
}

function endGame() {
    if (!running) return;

    running = false;
    gameOver = true;

    overlayTitle.textContent = "FIM DE JOGO";

    overlayText.innerHTML =
        "Sua jornada pelo universo chegou ao fim.<br><br>" +
        "PONTUAÇÃO FINAL: <strong style='color:#6cecff;font-size:24px'>" +
        score +
        "</strong><br><br>" +
        "NÍVEL ALCANÇADO: " + level +
        "<br>COMPRIMENTO: " + snake.length;

    startButton.textContent = "JOGAR NOVAMENTE";
    overlay.style.display = "flex";
}

function update(dt) {
    frame++;

    updateSnake(dt);

    if (!running) return;

    updateParticles(dt);

    // Rotação dos asteroides
    asteroids.forEach(a => {
        a.rotation += .003 * dt * 60;
    });

    if (performance.now() >= slowUntil &&
        performance.now() > 0) {
        // Atualiza o estado do bônus.
        if (bonusElement.textContent === "CÂMERA LENTA ATIVADA") {
            bonusElement.textContent = "SISTEMA NORMAL";
        }
    }

    if (performance.now() >= shieldUntil &&
        bonusElement.textContent === "INVENCIBILIDADE ATIVADA") {
        bonusElement.textContent = "SISTEMA NORMAL";
    }
}

function render() {
    drawBackground();
    drawPortals();
    drawAsteroids();
    drawFruits();
    drawSnake();
    drawParticles();
}

function loop(timestamp) {
    if (!running) return;

    const dt = Math.min((timestamp - lastTime) / 1000, .04);
    lastTime = timestamp;

    accumulator += dt;

    // Atualização com passo fixo para estabilidade.
    while (accumulator >= 1 / 60 && running) {
        update(1 / 60);
        accumulator -= 1 / 60;
    }

    render();

    if (running) {
        requestAnimationFrame(loop);
    }
}

startButton.addEventListener("click", () => {
    resetGame();
});

createStars();
createPortals();
render();

</script>
</body>
</html>
"""

components.html(game, height=710, scrolling=False)

st.markdown("""
<div style="
    text-align:center;
    color:#718ba9;
    font-size:11px;
    padding:8px;">
    COSMIC SNAKE 3D • EXPLORE • EVOLUA • SOBREVIVA
</div>
""", unsafe_allow_html=True)
