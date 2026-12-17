
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="COSMIC SNAKE",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    html, body, [data-testid="stAppViewContainer"] {
        background: #030511;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    footer,
    #MainMenu {
        visibility: hidden;
    }

    .block-container {
        padding: 0 !important;
        max-width: 100% !important;
    }

    iframe {
        border: none !important;
    }
</style>
""", unsafe_allow_html=True)


game_html = r"""
<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="UTF-8">
<meta name="viewport"
content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background: #02040e;
    color: white;
    font-family: Arial, sans-serif;
    overflow: hidden;
    user-select: none;
    -webkit-user-select: none;
}

#game-container {
    width: 100%;
    height: 100vh;
    min-height: 500px;
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(ellipse at 50% 50%,
        #101536 0%, #070b20 45%, #02040e 100%);
}

canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    touch-action: none;
}

#hud {
    position: absolute;
    top: 18px;
    left: 20px;
    right: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 5;
    pointer-events: none;
}

.hud-card {
    background: rgba(9, 16, 42, 0.78);
    border: 1px solid rgba(83, 208, 255, .35);
    border-radius: 12px;
    padding: 10px 18px;
    box-shadow: 0 0 20px rgba(0, 180, 255, .12);
    backdrop-filter: blur(12px);
}

.hud-label {
    font-size: 10px;
    color: #80cfff;
    letter-spacing: 2px;
}

.hud-value {
    font-size: 24px;
    font-weight: bold;
    color: white;
    text-shadow: 0 0 12px #00c8ff;
}

#title {
    position: absolute;
    top: 20%;
    width: 100%;
    text-align: center;
    z-index: 4;
    pointer-events: none;
}

#title h1 {
    font-size: clamp(30px, 6vw, 58px);
    letter-spacing: 8px;
    color: #e7f8ff;
    text-shadow:
        0 0 10px #00c8ff,
        0 0 30px #286eff,
        0 0 60px #7a35ff;
}

#title p {
    margin-top: 12px;
    color: #8abbdc;
    letter-spacing: 3px;
    font-size: 12px;
}

#overlay {
    position: absolute;
    inset: 0;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(1, 3, 15, .65);
    backdrop-filter: blur(7px);
}

#panel {
    width: min(90%, 420px);
    text-align: center;
    padding: 35px 25px;
    background: linear-gradient(
        145deg,
        rgba(18, 32, 76, .96),
        rgba(8, 10, 31, .98)
    );
    border: 1px solid rgba(69, 205, 255, .55);
    border-radius: 22px;
    box-shadow:
        0 0 40px rgba(0, 183, 255, .2),
        inset 0 0 30px rgba(77, 92, 255, .08);
}

#panel h2 {
    font-size: 30px;
    letter-spacing: 4px;
    color: #bdefff;
    text-shadow: 0 0 20px #00aaff;
}

#panel p {
    color: #a4b8d7;
    margin: 20px 0;
    line-height: 1.7;
    font-size: 14px;
}

button {
    background: linear-gradient(90deg, #087fff, #8a3dff);
    color: white;
    border: 1px solid #78dfff;
    border-radius: 10px;
    padding: 14px 30px;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 2px;
    cursor: pointer;
    box-shadow: 0 0 25px rgba(0, 155, 255, .4);
}

button:hover {
    filter: brightness(1.25);
    transform: scale(1.04);
}

#bonus {
    position: absolute;
    top: 100px;
    width: 100%;
    text-align: center;
    color: #b9eaff;
    font-size: 13px;
    letter-spacing: 2px;
    text-shadow: 0 0 15px #00caff;
    z-index: 6;
    pointer-events: none;
}

#mobile-hint {
    position: absolute;
    bottom: 17px;
    width: 100%;
    text-align: center;
    font-size: 11px;
    letter-spacing: 1px;
    color: rgba(150, 200, 255, .55);
    pointer-events: none;
}

@media (max-width: 600px) {
    #hud {
        top: 10px;
        left: 10px;
        right: 10px;
    }

    .hud-card {
        padding: 7px 11px;
    }

    .hud-value {
        font-size: 18px;
    }

    .hud-label {
        font-size: 8px;
    }

    #title {
        top: 25%;
    }
}
</style>
</head>

<body>

<div id="game-container">

    <canvas id="game"></canvas>

    <div id="hud">
        <div class="hud-card">
            <div class="hud-label">PONTUAÇÃO</div>
            <div class="hud-value" id="score">0000</div>
        </div>

        <div class="hud-card">
            <div class="hud-label">NÍVEL</div>
            <div class="hud-value" id="level">01</div>
        </div>

        <div class="hud-card">
            <div class="hud-label">RECORDE</div>
            <div class="hud-value" id="record">0000</div>
        </div>
    </div>

    <div id="bonus"></div>

    <div id="title">
        <h1>COSMIC SNAKE</h1>
        <p>EXPLORE O UNIVERSO. SOBREVIVA.</p>
    </div>

    <div id="overlay">
        <div id="panel">
            <h2 id="panel-title">COSMIC SNAKE</h2>
            <p id="panel-text">
                Prepare-se para explorar o universo.<br>
                Colete energia, cresça e sobreviva.<br><br>
                Mouse: movimente o ponteiro para direcionar.<br>
                Celular: deslize o dedo pela tela.
            </p>
            <button id="start-button">INICIAR MISSÃO</button>
        </div>
    </div>

    <div id="mobile-hint">
        MOUSE / TOUCH PARA DIRECIONAR
    </div>

</div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");

const scoreElement = document.getElementById("score");
const levelElement = document.getElementById("level");
const recordElement = document.getElementById("record");
const overlay = document.getElementById("overlay");
const bonusElement = document.getElementById("bonus");

let W, H;
let running = false;
let gameOver = false;

let snake = [];
let particles = [];
let stars = [];
let nebula = [];
let asteroids = [];

let food = [];
let portals = [];

let score = 0;
let level = 1;
let speed = 1.65;
let direction = 0;
let targetAngle = 0;
let distance = 0;
let lastTime = 0;
let spawnTimer = 0;
let asteroidTimer = 0;
let bonusTime = 0;
let bonusType = "";

let pointerX = 0;
let pointerY = 0;

let record = 0;

try {
    record = Number(localStorage.getItem("cosmicRecord") || 0);
} catch(e) {
    record = 0;
}

recordElement.textContent = String(record).padStart(4, "0");

function resize() {
    const rect = canvas.getBoundingClientRect();
    const oldW = W || rect.width;
    const oldH = H || rect.height;

    W = rect.width;
    H = rect.height;

    const ratio = Math.min(window.devicePixelRatio || 1, 2);

    canvas.width = W * ratio;
    canvas.height = H * ratio;

    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

    if (snake.length) {
        const sx = W / oldW;
        const sy = H / oldH;

        snake.forEach(p => {
            p.x *= sx;
            p.y *= sy;
        });

        food.forEach(p => {
            p.x *= sx;
            p.y *= sy;
        });

        asteroids.forEach(p => {
            p.x *= sx;
            p.y *= sy;
        });

        portals.forEach(p => {
            p.x *= sx;
            p.y *= sy;
        });
    }

    createStars();
}

window.addEventListener("resize", resize);

function random(min, max) {
    return Math.random() * (max - min) + min;
}

function createStars() {
    stars = [];

    for (let i = 0; i < 180; i++) {
        stars.push({
            x: random(0, W),
            y: random(0, H),
            r: random(.4, 2),
            alpha: random(.15, .9),
            phase: random(0, 6.28),
            layer: random(.15, 1)
        });
    }

    nebula = [];

    const colors = [
        "90,30,190",
        "20,90,200",
        "180,30,130",
        "20,130,180"
    ];

    for (let i = 0; i < 12; i++) {
        nebula.push({
            x: random(0, W),
            y: random(0, H),
            r: random(80, 220),
            color: colors[i % colors.length],
            phase: random(0, 6.28)
        });
    }
}

function createSnake() {
    snake = [];

    const startX = W / 2;
    const startY = H / 2;

    for (let i = 0; i < 16; i++) {
        snake.push({
            x: startX - i * 9,
            y: startY,
            angle: 0
        });
    }

    direction = 0;
    targetAngle = 0;
}

function createPortals() {
    portals = [];

    portals.push({
        x: W * .23,
        y: H * .30,
        radius: 25,
        phase: 0
    });

    portals.push({
        x: W * .76,
        y: H * .70,
        radius: 25,
        phase: 0
    });
}

function randomPosition() {
    return {
        x: random(65, W - 65),
        y: random(80, H - 65)
    };
}

function spawnFood() {
    if (food.length >= 5) return;

    const pos = randomPosition();

    const types = [
        {name: "star", points: 1, color: "#f8eaff", radius: 9},
        {name: "dust", points: 1, color: "#48eaff", radius: 7},
        {name: "moon", points: 3, color: "#b4c8ff", radius: 13},
        {name: "planet", points: 5, color: "#d18cff", radius: 15},
        {name: "crystal", points: 8, color: "#47fff0", radius: 12}
    ];

    const weights = [35, 30, 17, 12, 6];
    let roll = Math.random() * 100;
    let selected = 0;

    for (let i = 0; i < weights.length; i++) {
        roll -= weights[i];
        if (roll <= 0) {
            selected = i;
            break;
        }
    }

    const type = types[selected];

    food.push({
        ...pos,
        ...type,
        rotation: random(0, 6.28),
        pulse: random(0, 6.28)
    });
}

function spawnAsteroid() {
    if (asteroids.length >= 12) return;

    const pos = randomPosition();

    asteroids.push({
        ...pos,
        radius: random(12, 22),
        rotation: random(0, 6.28),
        rotationSpeed: random(-.5, .5),
        vertices: Array.from(
            {length: 9},
            () => random(.75, 1.25)
        )
    });
}

function resetGame() {
    score = 0;
    level = 1;
    speed = 1.65;
    distance = 0;

    particles = [];
    food = [];
    asteroids = [];

    spawnTimer = 0;
    asteroidTimer = 0;
    bonusTime = 0;
    bonusType = "";

    createSnake();
    createPortals();

    for (let i = 0; i < 5; i++) {
        spawnFood();
    }

    scoreElement.textContent = "0000";
    levelElement.textContent = "01";

    gameOver = false;
    running = true;

    overlay.style.display = "none";

    lastTime = performance.now();
    requestAnimationFrame(loop);
}

document.getElementById("start-button").onclick = resetGame;

function setTarget(x, y) {
    if (!running || snake.length === 0) return;

    const head = snake[0];

    targetAngle = Math.atan2(
        y - head.y,
        x - head.x
    );
}

canvas.addEventListener("pointermove", e => {
    const rect = canvas.getBoundingClientRect();

    pointerX = e.clientX - rect.left;
    pointerY = e.clientY - rect.top;

    if (e.pointerType === "touch" || e.buttons === 1) {
        setTarget(pointerX, pointerY);
    } else {
        setTarget(pointerX, pointerY);
    }
});

canvas.addEventListener("pointerdown", e => {
    const rect = canvas.getBoundingClientRect();

    pointerX = e.clientX - rect.left;
    pointerY = e.clientY - rect.top;

    setTarget(pointerX, pointerY);
});

function angleDifference(a, b) {
    return Math.atan2(Math.sin(b - a), Math.cos(b - a));
}

function addParticles(x, y, color, amount = 15) {
    for (let i = 0; i < amount; i++) {
        const a = random(0, Math.PI * 2);
        const s = random(.5, 4);

        particles.push({
            x, y,
            vx: Math.cos(a) * s,
            vy: Math.sin(a) * s,
            life: 1,
            color,
            radius: random(1, 4)
        });
    }
}

function collectFood(index) {
    const item = food[index];

    score += item.points;

    addParticles(item.x, item.y, item.color, 28);

    const extra = Math.ceil(item.points / 1.5);

    for (let i = 0; i < extra; i++) {
        const last = snake[snake.length - 1];

        snake.push({
            x: last.x,
            y: last.y,
            angle: last.angle
        });
    }

    if (item.name === "crystal") {
        bonusType = "slow";
        bonusTime = 5;
        bonusElement.textContent = "✦ CÂMERA LENTA ATIVADA ✦";
    }

    if (item.name === "planet") {
        bonusType = "shield";
        bonusTime = 5;
        bonusElement.textContent = "✦ ESCUDO DE ENERGIA ATIVADO ✦";
    }

    if (item.name === "moon") {
        bonusType = "slow";
        bonusTime = 3;
        bonusElement.textContent = "✦ DISTORÇÃO TEMPORAL ✦";
    }

    food.splice(index, 1);

    level = Math.floor(score / 15) + 1;

    speed = Math.min(1.65 + (level - 1) * .18, 4.2);

    scoreElement.textContent = String(score).padStart(4, "0");
    levelElement.textContent = String(level).padStart(2, "0");

    if (score > record) {
        record = score;
        recordElement.textContent = String(record).padStart(4, "0");

        try {
            localStorage.setItem("cosmicRecord", record);
        } catch(e) {}
    }
}

function checkPortal() {
    const head = snake[0];

    for (let i = 0; i < portals.length; i++) {
        const p = portals[i];

        const dx = head.x - p.x;
        const dy = head.y - p.y;

        if (Math.hypot(dx, dy) < p.radius * .7) {
            const other = portals[1 - i];

            const offsetX = head.x - p.x;
            const offsetY = head.y - p.y;

            head.x = other.x + offsetX * 1.5;
            head.y = other.y + offsetY * 1.5;

            addParticles(p.x, p.y, "#a14cff", 30);
            addParticles(other.x, other.y, "#26eaff", 30);

            break;
        }
    }
}

function checkCollision() {
    const head = snake[0];

    if (
        head.x < 12 ||
        head.x > W - 12 ||
        head.y < 12 ||
        head.y > H - 12
    ) {
        return true;
    }

    for (let i = 0; i < asteroids.length; i++) {
        const a = asteroids[i];

        if (
            Math.hypot(head.x - a.x, head.y - a.y)
            < a.radius + 7
        ) {
            return true;
        }
    }

    if (bonusType !== "shield") {
        for (let i = 12; i < snake.length; i++) {
            const p = snake[i];

            if (
                Math.hypot(head.x - p.x, head.y - p.y)
                < 9
            ) {
                return true;
            }
        }
    }

    return false;
}

function update(dt) {
    const head = snake[0];

    const turn = angleDifference(direction, targetAngle);

    direction += Math.max(
        -3.8 * dt,
        Math.min(3.8 * dt, turn)
    );

    const actualSpeed =
        bonusType === "slow" ? speed * .55 : speed;

    const velocity = actualSpeed * 65 * dt;

    head.x += Math.cos(direction) * velocity;
    head.y += Math.sin(direction) * velocity;
    head.angle = direction;

    for (let i = 1; i < snake.length; i++) {
        const p = snake[i];
        const prev = snake[i - 1];

        const dx = prev.x - p.x;
        const dy = prev.y - p.y;

        const dist = Math.hypot(dx, dy);

        const desiredDistance = 8.5;

        if (dist > desiredDistance) {
            p.x += dx / dist * (dist - desiredDistance) * .8;
            p.y += dy / dist * (dist - desiredDistance) * .8;
        }

        p.angle = Math.atan2(dy, dx);
    }

    distance += velocity;

    checkPortal();

    for (let i = food.length - 1; i >= 0; i--) {
        const f = food[i];

        if (
            Math.hypot(head.x - f.x, head.y - f.y)
            < f.radius + 10
        ) {
            collectFood(i);
        }
    }

    spawnTimer += dt;

    if (spawnTimer > 1.5) {
        spawnFood();
        spawnTimer = 0;
    }

    if (level >= 3) {
        asteroidTimer += dt;

        if (asteroidTimer > Math.max(2, 7 - level * .3)) {
            spawnAsteroid();
            asteroidTimer = 0;
        }
    }

    asteroids.forEach(a => {
        a.rotation += a.rotationSpeed * dt;
    });

    if (bonusTime > 0) {
        bonusTime -= dt;

        if (bonusTime <= 0) {
            bonusType = "";
            bonusElement.textContent = "";
        }
    }

    if (checkCollision()) {
        endGame();
    }
}

function drawNebula(time) {
    nebula.forEach(n => {
        const pulse = Math.sin(time * .0002 + n.phase);

        const gradient = ctx.createRadialGradient(
            n.x + pulse * 12,
            n.y,
            0,
            n.x,
            n.y,
            n.r
        );

        gradient.addColorStop(
            0,
            `rgba(${n.color},0.09)`
        );

        gradient.addColorStop(
            1,
            `rgba(${n.color},0)`
        );

        ctx.fillStyle = gradient;
        ctx.fillRect(
            n.x - n.r,
            n.y - n.r,
            n.r * 2,
            n.r * 2
        );
    });
}

function drawStars(time) {
    stars.forEach(s => {
        const twinkle =
            .5 + Math.sin(time * .002 + s.phase) * .35;

        const parallax = s.layer * .3;

        const x = (
            s.x - distance * parallax * .02 + W
        ) % W;

        ctx.beginPath();
        ctx.arc(x, s.y, s.r, 0, Math.PI * 2);

        ctx.fillStyle =
            `rgba(190,225,255,${s.alpha * twinkle})`;

        ctx.fill();
    });
}

function drawGrid() {
    const grid = 45;

    ctx.strokeStyle = "rgba(40,145,200,.055)";
    ctx.lineWidth = 1;

    ctx.beginPath();

    for (let x = 0; x < W; x += grid) {
        ctx.moveTo(x, 0);
        ctx.lineTo(x, H);
    }

    for (let y = 0; y < H; y += grid) {
        ctx.moveTo(0, y);
        ctx.lineTo(W, y);
    }

    ctx.stroke();
}

function drawBoundary(time) {
    const pulse = .4 + Math.sin(time * .004) * .15;

    ctx.save();

    ctx.strokeStyle = `rgba(40,190,255,${pulse})`;
    ctx.shadowColor = "#00aaff";
    ctx.shadowBlur = 18;
    ctx.lineWidth = 3;

    ctx.strokeRect(4, 4, W - 8, H - 8);

    ctx.restore();
}

function drawPortals(time) {
    portals.forEach((p, index) => {
        p.phase += .02;

        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.phase);

        const color = index === 0 ? "#a04cff" : "#29dfff";

        for (let i = 0; i < 3; i++) {
            ctx.beginPath();

            ctx.ellipse(
                0, 0,
                p.radius + i * 5,
                p.radius * .65 + i * 5,
                0, 0, Math.PI * 2
            );

            ctx.strokeStyle = color;
            ctx.globalAlpha = .8 - i * .2;
            ctx.lineWidth = 2;
            ctx.shadowColor = color;
            ctx.shadowBlur = 20;
            ctx.stroke();
        }

        const gradient = ctx.createRadialGradient(
            0, 0, 2, 0, 0, p.radius
        );

        gradient.addColorStop(0, "#000");
        gradient.addColorStop(.5, "#120727");
        gradient.addColorStop(1, color);

        ctx.globalAlpha = 1;
        ctx.fillStyle = gradient;

        ctx.beginPath();
        ctx.arc(0, 0, p.radius * .7, 0, Math.PI * 2);
        ctx.fill();

        ctx.restore();
    });
}

function drawFood(time) {
    food.forEach(f => {
        f.rotation += .015;
        f.pulse += .04;

        const pulse = Math.sin(f.pulse) * 3;

        ctx.save();
        ctx.translate(f.x, f.y);
        ctx.rotate(f.rotation);

        ctx.shadowColor = f.color;
        ctx.shadowBlur = 25;

        if (f.name === "star" || f.name === "dust") {
            ctx.beginPath();

            for (let i = 0; i < 10; i++) {
                const angle = i * Math.PI / 5;
                const r = i % 2 === 0 ? f.radius + pulse : f.radius * .4;

                const x = Math.cos(angle) * r;
                const y = Math.sin(angle) * r;

                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }

            ctx.closePath();

            ctx.fillStyle = f.color;
            ctx.fill();

        } else if (f.name === "planet" || f.name === "moon") {

            const gradient = ctx.createRadialGradient(
                -5, -5, 1, 0, 0, f.radius + pulse
            );

            gradient.addColorStop(0, "#ffffff");
            gradient.addColorStop(.3, f.color);
            gradient.addColorStop(1, "#25205d");

            ctx.fillStyle = gradient;

            ctx.beginPath();
            ctx.arc(0, 0, f.radius + pulse, 0, Math.PI * 2);
            ctx.fill();

            if (f.name === "planet") {
                ctx.beginPath();
                ctx.ellipse(
                    0, 0, f.radius * 1.7,
                    f.radius * .5, -.3, 0, Math.PI * 2
                );

                ctx.strokeStyle = "#e3a5ff";
                ctx.lineWidth = 3;
                ctx.stroke();
            }

        } else if (f.name === "crystal") {

            ctx.beginPath();
            ctx.moveTo(0, -f.radius - pulse);
            ctx.lineTo(f.radius * .65, -2);
            ctx.lineTo(0, f.radius);
            ctx.lineTo(-f.radius * .65, -2);
            ctx.closePath();

            const gradient = ctx.createLinearGradient(
                -10, -10, 10, 10
            );

            gradient.addColorStop(0, "#ffffff");
            gradient.addColorStop(.5, "#21eaff");
            gradient.addColorStop(1, "#6a36ff");

            ctx.fillStyle = gradient;
            ctx.fill();
        }

        ctx.restore();
    });
}

function drawAsteroids() {
    asteroids.forEach(a => {
        ctx.save();
        ctx.translate(a.x, a.y);
        ctx.rotate(a.rotation);

        ctx.beginPath();

        for (let i = 0; i < a.vertices.length; i++) {
            const angle = i / a.vertices.length * Math.PI * 2;

            const r = a.radius * a.vertices[i];

            const x = Math.cos(angle) * r;
            const y = Math.sin(angle) * r;

            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }

        ctx.closePath();

        const gradient = ctx.createLinearGradient(
            -a.radius, -a.radius,
            a.radius, a.radius
        );

        gradient.addColorStop(0, "#b6a7a1");
        gradient.addColorStop(.5, "#554a58");
        gradient.addColorStop(1, "#191c32");

        ctx.fillStyle = gradient;
        ctx.fill();

        ctx.strokeStyle = "#a38da8";
        ctx.lineWidth = 1.5;
        ctx.stroke();

        ctx.restore();
    });
}

function drawSnake(time) {
    // Rastro luminoso do corpo
    for (let i = snake.length - 1; i >= 0; i--) {
        const p = snake[i];

        const ratio = i / snake.length;

        const radius = 9 - ratio * 3;

        const color = `hsl(${190 + ratio * 90}, 95%, ${65 - ratio * 15}%)`;

        ctx.save();

        ctx.shadowColor = color;
        ctx.shadowBlur = 17;

        const gradient = ctx.createRadialGradient(
            p.x - 4, p.y - 4, 1,
            p.x, p.y, radius
        );

        gradient.addColorStop(0, "#ffffff");
        gradient.addColorStop(.3, color);
        gradient.addColorStop(1, "#101a50");

        ctx.beginPath();
        ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);

        ctx.fillStyle = gradient;
        ctx.fill();

        ctx.restore();
    }

    // Cabeça
    const head = snake[0];

    ctx.save();
    ctx.translate(head.x, head.y);
    ctx.rotate(direction);

    ctx.shadowColor = "#24eaff";
    ctx.shadowBlur = 30;

    const gradient = ctx.createLinearGradient(-10, -10, 12, 12);

    gradient.addColorStop(0, "#ffffff");
    gradient.addColorStop(.4, "#42f4ff");
    gradient.addColorStop(1, "#2453bb");

    ctx.fillStyle = gradient;

    ctx.beginPath();
    ctx.ellipse(0, 0, 12, 10, 0, 0, Math.PI * 2);
    ctx.fill();

    // Olhos
    ctx.shadowBlur = 5;
    ctx.fillStyle = "#fff";

    ctx.beginPath();
    ctx.arc(4, -5, 2.5, 0, Math.PI * 2);
    ctx.arc(4, 5, 2.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();

    // Ondas de energia
    if (distance % 80 < 12) {
        const pulse = (distance % 80) / 80;

        ctx.save();

        snake.forEach((p, i) => {
            if (Math.abs((i / snake.length) - pulse) < .035) {
                ctx.beginPath();
                ctx.arc(p.x, p.y, 13, 0, Math.PI * 2);
                ctx.strokeStyle = "#b9ffff";
                ctx.lineWidth = 2;
                ctx.shadowColor = "#00eeff";
                ctx.shadowBlur = 15;
                ctx.stroke();
            }
        });

        ctx.restore();
    }
}

function drawParticles() {
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];

        p.x += p.vx;
        p.y += p.vy;
        p.life -= .025;

        ctx.save();
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.shadowColor = p.color;
        ctx.shadowBlur = 12;

        ctx.beginPath();
        ctx.arc(
            p.x, p.y,
            p.radius * p.life,
            0, Math.PI * 2
        );

        ctx.fill();
        ctx.restore();

        if (p.life <= 0) {
            particles.splice(i, 1);
        }
    }
}

function draw(time) {
    ctx.clearRect(0, 0, W, H);

    drawNebula(time);
    drawStars(time);
    drawGrid();
    drawPortals(time);
    drawFood(time);
    drawAsteroids();
    drawSnake(time);
    drawParticles();
    drawBoundary(time);
}

function endGame() {
    if (gameOver) return;

    running = false;
    gameOver = true;

    addParticles(
        snake[0].x,
        snake[0].y,
        "#ff398b",
        55
    );

    document.getElementById("panel-title").textContent = "FIM DE JOGO";

    document.getElementById("panel-text").innerHTML =
        "Sua jornada pelo universo terminou.<br><br>" +
        "PONTUAÇÃO FINAL: <strong>" + score + "</strong><br>" +
        "NÍVEL ALCANÇADO: <strong>" + level + "</strong><br><br>" +
        "Tente novamente e supere seu recorde!";

    document.getElementById("start-button").textContent =
        "REINICIAR MISSÃO";

    overlay.style.display = "flex";

    // Exibe a explosão antes de encerrar o desenho.
    requestAnimationFrame(() => {
        draw(performance.now());
    });
}

function loop(time) {
    if (!running) return;

    const dt = Math.min((time - lastTime) / 1000, .035);

    lastTime = time;

    update(dt);
    draw(time);

    if (running) {
        requestAnimationFrame(loop);
    }
}

// Inicialização
resize();
createSnake();
createPortals();

for (let i = 0; i < 5; i++) {
    spawnFood();
}

draw(performance.now());

</script>
</body>
</html>
"""

components.html(
    game_html,
    height=750,
    scrolling=False
)
