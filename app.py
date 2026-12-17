import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# ARQUITETURA: ENTRADAS -> PROCESSOS -> MEMÓRIA -> ARMAZENAMENTO -> SAÍDA
# ------------------------------------------------------------------------------
# - Entradas: Mouse (Desktop) ou Touch (Mobile) em tela aberta e responsiva.
# - Processos: Loop de física 3D/2.5D, colisão, crescimento, portais e bônus.
# - Memória: Estado em tempo real da cobra, partículas, asteroides e câmera.
# - Armazenamento: High Score salvo localmente no navegador (localStorage).
# - Saída: Renderização 3D cósmica (Three.js), placar, Fim de Jogo e Reiniciar.
# ==============================================================================

st.set_page_config(
    page_title="Cosmic Snake 3D",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Remove margens padrão do Streamlit para experiência de tela cheia
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .block-container {
            padding-top: 0rem;
            padding-bottom: 0rem;
            padding-left: 0rem;
            padding-right: 0rem;
        }
        body {
            background-color: #02030a;
            overflow: hidden;
        }
    </style>
""", unsafe_allow_html=True)

GAME_HTML = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>Cosmic Snake 3D</title>
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
    body, html {
        width: 100%; height: 100vh; overflow: hidden;
        background: #02030a;
        font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        color: #e2f1ff;
        touch-action: none;
    }
    #canvas-container {
        position: absolute; top: 0; left: 0; width: 100%; height: 100%; z-index: 1;
    }
    /* HUD */
    #hud {
        position: absolute; top: 18px; left: 20px; right: 20px; z-index: 10;
        display: flex; justify-content: space-between; align-items: flex-start;
        pointer-events: none;
    }
    .hud-box {
        background: rgba(6, 12, 32, 0.55);
        border: 1px solid rgba(56, 224, 255, 0.35);
        backdrop-filter: blur(8px);
        padding: 10px 18px; border-radius: 12px;
        box-shadow: 0 0 20px rgba(0, 195, 255, 0.15);
    }
    .label { font-size: 11px; letter-spacing: 2px; color: #7cd4ff; text-transform: uppercase; }
    .value { font-size: 26px; font-weight: 700; color: #ffffff; text-shadow: 0 0 12px rgba(0,225,255,0.7); }
    #status-effects {
        display: flex; gap: 10px; margin-top: 8px;
    }
    .badge {
        font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 20px;
        text-transform: uppercase; letter-spacing: 1px;
        animation: pulse 1s infinite alternate;
    }
    .badge-slow { background: rgba(0, 170, 255, 0.25); border: 1px solid #00aaff; color: #8ce0ff; }
    .badge-shield { background: rgba(255, 50, 200, 0.25); border: 1px solid #ff32c8; color: #ff9be6; }

    @keyframes pulse { from { opacity: 0.7; transform: scale(0.98); } to { opacity: 1; transform: scale(1.03); } }

    /* Overlays */
    .overlay {
        position: absolute; inset: 0; z-index: 20;
        display: flex; flex-direction: column; justify-content: center; align-items: center;
        background: radial-gradient(circle at center, rgba(6, 12, 35, 0.72), rgba(2, 3, 10, 0.92));
        backdrop-filter: blur(6px);
        text-align: center; padding: 20px;
    }
    .hidden { display: none !important; }
    h1 {
        font-size: clamp(2.2rem, 5vw, 4rem); font-weight: 800; letter-spacing: 4px;
        background: linear-gradient(90deg, #4df3ff, #b366ff, #ff4dc4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }
    p.subtitle { color: #b7d3f2; max-width: 540px; line-height: 1.5; margin-bottom: 24px; font-size: 15px; }
    .legend {
        display: flex; flex-wrap: wrap; justify-content: center; gap: 14px;
        margin-bottom: 28px; max-width: 680px;
    }
    .legend-item {
        background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12);
        padding: 8px 14px; border-radius: 10px; font-size: 13px; color: #d8ebff;
    }
    button.btn {
        background: linear-gradient(135deg, #00c6ff, #7d2ae8);
        color: #fff; border: none; padding: 14px 42px; font-size: 18px; font-weight: 700;
        border-radius: 999px; cursor: pointer; letter-spacing: 1.5px; text-transform: uppercase;
        box-shadow: 0 0 25px rgba(0, 198, 255, 0.45);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    button.btn:hover { transform: scale(1.05); box-shadow: 0 0 38px rgba(125, 42, 232, 0.75); }
    button.btn:active { transform: scale(0.97); }
    #final-score { font-size: 3.2rem; font-weight: 800; color: #4df3ff; margin: 10px 0; text-shadow: 0 0 20px rgba(77,243,255,0.6); }
    .hint { position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%); z-index: 10; font-size: 12px; color: rgba(160, 210, 255, 0.65); pointer-events: none; letter-spacing: 1px; }
</style>
<!-- Three.js via CDN -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>

<div id="canvas-container"></div>

<div id="hud">
    <div class="hud-box">
        <div class="label">Placar</div>
        <div class="value" id="score-val">0</div>
        <div id="status-effects"></div>
    </div>
    <div class="hud-box" style="text-align: right;">
        <div class="label">Recorde</div>
        <div class="value" id="best-val">0</div>
    </div>
</div>

<div class="hint">Mova o mouse ou toque/arraste na tela para guiar a cobra pelo cosmos</div>

<!-- Tela Inicial -->
<div id="start-screen" class="overlay">
    <h1>COSMIC SNAKE 3D</h1>
    <p class="subtitle">Navegue pelo espaço profundo, absorva estrelas, planetas e núcleos de plasma enquanto desvia de asteroides e atravessa buracos de minhoca.</p>
    <div class="legend">
        <div class="legend-item">✨ Estrela / Poeira: <b>+1 pt</b></div>
        <div class="legend-item">🪐 Planeta / Lua: <b>+3 pts</b></div>
        <div class="legend-item">💠 Cristal de Plasma: <b>Bônus + 5 pts</b> (Câmera Lenta / Invencibilidade)</div>
        <div class="legend-item">🕳️ Buracos Negros: <b>Teleporte</b></div>
    </div>
    <button class="btn" id="start-btn">Iniciar Viagem</button>
</div>

<!-- Tela de Fim de Jogo -->
<div id="gameover-screen" class="overlay hidden">
    <h1 style="background: linear-gradient(90deg, #ff4b6e, #ffb84d); -webkit-background-clip: text;">FIM DE JOGO</h1>
    <div class="label">Pontuação Final</div>
    <div id="final-score">0</div>
    <p class="subtitle" id="gameover-reason">Colisão detectada.</p>
    <button class="btn" id="restart-btn">Reiniciar</button>
</div>

<script>
(() => {
    // =========================================================================
    // 1. CONFIGURAÇÕES & ARMAZENAMENTO
    // =========================================================================
    const ARENA_HALF_W = 28;
    const ARENA_HALF_H = 18;
    const SEGMENT_SPACING = 0.72;
    const HEAD_RADIUS = 0.52;
    const STORAGE_KEY = 'cosmic_snake_3d_highscore';

    let highScore = parseInt(localStorage.getItem(STORAGE_KEY) || '0', 10);
    document.getElementById('best-val').innerText = highScore;

    // =========================================================================
    // 2. CENA THREE.JS, CÂMERA, LUZES E ATMOSFERA
    // =========================================================================
    const container = document.getElementById('canvas-container');
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x02030a);
    scene.fog = new THREE.FogExp2(0x02030a, 0.0085);

    const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 300);
    camera.position.set(0, 32, 26);
    camera.lookAt(0, 0, 0);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    // Iluminação
    const ambientLight = new THREE.AmbientLight(0x405588, 1.3);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0xaad8ff, 1.4);
    dirLight.position.set(18, 35, 22);
    scene.add(dirLight);

    const nebulaLight1 = new THREE.PointLight(0x9b30ff, 2.2, 80);
    nebulaLight1.position.set(-22, 10, -14);
    scene.add(nebulaLight1);

    const nebulaLight2 = new THREE.PointLight(0x00d4ff, 2.2, 80);
    nebulaLight2.position.set(22, 10, 14);
    scene.add(nebulaLight2);

    // Grade Holográfica Estelar (Sutil)
    const gridGroup = new THREE.Group();
    const gridMat = new THREE.LineBasicMaterial({ color: 0x00e5ff, transparent: true, opacity: 0.085 });
    const gridPoints = [];
    const step = 3.5;
    for (let x = -ARENA_HALF_W; x <= ARENA_HALF_W; x += step) {
        gridPoints.push(new THREE.Vector3(x, -0.6, -ARENA_HALF_H), new THREE.Vector3(x, -0.6, ARENA_HALF_H));
    }
    for (let z = -ARENA_HALF_H; z <= ARENA_HALF_H; z += step) {
        gridPoints.push(new THREE.Vector3(-ARENA_HALF_W, -0.6, z), new THREE.Vector3(ARENA_HALF_W, -0.6, z));
    }
    const gridGeo = new THREE.BufferGeometry().setFromPoints(gridPoints);
    gridGroup.add(new THREE.LineSegments(gridGeo, gridMat));
    scene.add(gridGroup);

    // Anel de Contenção (Campo de Força)
    const borderMat = new THREE.MeshStandardMaterial({
        color: 0x00e5ff, emissive: 0x00b7ff, emissiveIntensity: 0.9,
        transparent: true, opacity: 0.45, roughness: 0.2
    });
    const borders = [];
    const makeBorder = (w, h, x, z) => {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, 0.35, h), borderMat.clone());
        mesh.position.set(x, -0.1, z);
        scene.add(mesh);
        borders.push(mesh);
    };
    makeBorder(ARENA_HALF_W * 2 + 0.5, 0.3, 0, -ARENA_HALF_H);
    makeBorder(ARENA_HALF_W * 2 + 0.5, 0.3, 0, ARENA_HALF_H);
    makeBorder(0.3, ARENA_HALF_H * 2 + 0.5, -ARENA_HALF_W, 0);
    makeBorder(0.3, ARENA_HALF_H * 2 + 0.5, ARENA_HALF_W, 0);

    // Fundo com Profundidade (Parallax) - Estrelas em múltiplas camadas
    const starLayers = [];
    const createStarLayer = (count, spread, size, color, speedFactor) => {
        const geo = new THREE.BufferGeometry();
        const pos = new Float32Array(count * 3);
        for (let i = 0; i < count; i++) {
            pos[i * 3] = (Math.random() - 0.5) * spread;
            pos[i * 3 + 1] = -8 - Math.random() * 45;
            pos[i * 3 + 2] = (Math.random() - 0.5) * spread;
        }
        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        const mat = new THREE.PointsMaterial({ color, size, transparent: true, opacity: 0.85 });
        const pts = new THREE.Points(geo, mat);
        pts.userData.speedFactor = speedFactor;
        scene.add(pts);
        starLayers.push(pts);
    };
    createStarLayer(700, 140, 0.25, 0xffffff, 0.04);
    createStarLayer(400, 130, 0.42, 0x99d6ff, 0.08);
    createStarLayer(220, 120, 0.65, 0xffd1ff, 0.12);

    // Nebulosas translúcidas (nuvens de gás suaves)
    const createNebulaTexture = (r, g, b) => {
        const c = document.createElement('canvas');
        c.width = 256; c.height = 256;
        const ctx = c.getContext('2d');
        const grad = ctx.createRadialGradient(128, 128, 8, 128, 128, 120);
        grad.addColorStop(0, `rgba(${r},${g},${b},0.32)`);
        grad.addColorStop(0.5, `rgba(${r},${g},${b},0.10)`);
        grad.addColorStop(1, `rgba(${r},${g},${b},0)`);
        ctx.fillStyle = grad;
        ctx.fillRect(0, 0, 256, 256);
        return new THREE.CanvasTexture(c);
    };
    const nebulaColors = [[138, 43, 226], [0, 162, 255], [255, 0, 144]];
    const nebulas = [];
    for (let i = 0; i < 6; i++) {
        const col = nebulaColors[i % nebulaColors.length];
        const sprMat = new THREE.SpriteMaterial({
            map: createNebulaTexture(col[0], col[1], col[2]),
            transparent: true, depthWrite: false, blending: THREE.AdditiveBlending
        });
        const spr = new THREE.Sprite(sprMat);
        spr.position.set((Math.random() - 0.5) * 60, -14 - Math.random() * 12, (Math.random() - 0.5) * 40);
        const s = 32 + Math.random() * 24;
        spr.scale.set(s, s, 1);
        scene.add(spr);
        nebulas.push(spr);
    }

    // =========================================================================
    // 3. MEMÓRIA / ESTADO DO JOGO
    // =========================================================================
    let gameRunning = false;
    let score = 0;
    let baseSpeed = 7.2; // Velocidade pequena no início
    let direction = new THREE.Vector2(1, 0);
    let targetDirection = new THREE.Vector2(1, 0);
    let snakePath = []; // Histórico de posições para os segmentos seguirem suavemente
    let snakeMeshes = [];
    let shockwaveProgress = -1; // Feedback de brilho percorrendo o corpo
    let slowMoTimer = 0;
    let invincibilityTimer = 0;
    let teleportCooldown = 0;

    let collectibles = [];
    let asteroids = [];
    let portals = [];
    let particles = [];

    // =========================================================================
    // 4. CRIAÇÃO DA COBRA 3D
    // =========================================================================
    const headGeo = new THREE.SphereGeometry(HEAD_RADIUS, 24, 24);
    const bodyGeo = new THREE.SphereGeometry(0.42, 18, 18);

    const createSnakeMesh = (isHead) => {
        const mat = new THREE.MeshStandardMaterial({
            color: isHead ? 0x60f8ff : 0x00a8ff,
            emissive: isHead ? 0x00d9ff : 0x003366,
            emissiveIntensity: isHead ? 0.85 : 0.45,
            roughness: 0.25,
            metalness: 0.65
        });
        const mesh = new THREE.Mesh(isHead ? headGeo : bodyGeo, mat);
        scene.add(mesh);
        return mesh;
    };

    const resetSnake = () => {
        snakeMeshes.forEach(m => scene.remove(m));
        snakeMeshes = [];
        snakePath = [];
        const startLen = 8;
        for (let i = 0; i < 60; i++) {
            snakePath.push(new THREE.Vector3(-i * 0.15, 0, 0));
        }
        for (let i = 0; i < startLen; i++) {
            const m = createSnakeMesh(i === 0);
            m.position.set(-i * SEGMENT_SPACING, 0, 0);
            snakeMeshes.push(m);
        }
        direction.set(1, 0);
        targetDirection.set(1, 0);
    };

    // =========================================================================
    // 5. COLETÁVEIS (Estrelas, Planetas com Anéis e Núcleos de Plasma)
    // =========================================================================
    const spawnCollectible = () => {
        const roll = Math.random();
        let type = 'star'; // 70%
        if (roll > 0.86) type = 'crystal'; // 14%
        else if (roll > 0.62) type = 'planet'; // 24%

        const group = new THREE.Group();
        let points = 1;

        if (type === 'star') {
            const geo = new THREE.OctahedronGeometry(0.45, 0);
            const mat = new THREE.MeshStandardMaterial({
                color: 0xfff3a1, emissive: 0xffd000, emissiveIntensity: 0.9, roughness: 0.2
            });
            group.add(new THREE.Mesh(geo, mat));
            points = 1;
        } else if (type === 'planet') {
            const pGeo = new THREE.SphereGeometry(0.55, 20, 20);
            const pMat = new THREE.MeshStandardMaterial({
                color: 0xff8a65, emissive: 0x6b2200, emissiveIntensity: 0.35, roughness: 0.55
            });
            const planet = new THREE.Mesh(pGeo, pMat);
            const ringGeo = new THREE.RingGeometry(0.75, 1.02, 28);
            const ringMat = new THREE.MeshBasicMaterial({
                color: 0xffd6a5, side: THREE.DoubleSide, transparent: true, opacity: 0.75
            });
            const ring = new THREE.Mesh(ringGeo, ringMat);
            ring.rotation.x = Math.PI / 2.6;
            group.add(planet, ring);
            points = 3;
        } else {
            const cGeo = new THREE.IcosahedronGeometry(0.52, 0);
            const cMat = new THREE.MeshStandardMaterial({
                color: 0xff55f0, emissive: 0xd400ff, emissiveIntensity: 1.1,
                transparent: true, opacity: 0.9, roughness: 0.1
            });
            group.add(new THREE.Mesh(cGeo, cMat));
            points = 5;
        }

        const margin = 3.2;
        const x = (Math.random() - 0.5) * (ARENA_HALF_W * 2 - margin * 2);
        const z = (Math.random() - 0.5) * (ARENA_HALF_H * 2 - margin * 2);
        group.position.set(x, 0, z);
        group.userData = { type, points, rotSpeed: 1 + Math.random() * 1.5 };
        scene.add(group);
        collectibles.push(group);
    };

    // =========================================================================
    // 6. BURACOS NEGROS (PORTAIS) & ASTEROIDES
    // =========================================================================
    const createPortals = () => {
        portals.forEach(p => scene.remove(p));
        portals = [];
        const positions = [
            new THREE.Vector3(-15, 0, -9),
            new THREE.Vector3(15, 0, 9)
        ];
        positions.forEach((pos, idx) => {
            const g = new THREE.Group();
            const core = new THREE.Mesh(
                new THREE.SphereGeometry(1.05, 24, 24),
                new THREE.MeshBasicMaterial({ color: 0x050010 })
            );
            const accretion = new THREE.Mesh(
                new THREE.TorusGeometry(1.35, 0.18, 12, 40),
                new THREE.MeshBasicMaterial({ color: idx === 0 ? 0x00e5ff : 0xc84bff })
            );
            accretion.rotation.x = Math.PI / 2;
            g.add(core, accretion);
            g.position.copy(pos);
            g.userData = { pairIndex: idx === 0 ? 1 : 0 };
            scene.add(g);
            portals.push(g);
        });
    };

    const spawnAsteroid = () => {
        const geo = new THREE.DodecahedronGeometry(0.95 + Math.random() * 0.5, 0);
        const mat = new THREE.MeshStandardMaterial({
            color: 0x6f727d, roughness: 0.9, metalness: 0.15
        });
        const mesh = new THREE.Mesh(geo, mat);
        const side = Math.floor(Math.random() * 2);
        const x = (Math.random() - 0.5) * (ARENA_HALF_W * 1.6);
        const z = side === 0 ? -ARENA_HALF_H + 3 : ARENA_HALF_H - 3;
        mesh.position.set(x, 0, z);
        mesh.userData = {
            vel: new THREE.Vector2((Math.random() - 0.5) * 1.8, (side === 0 ? 1 : -1) * (0.9 + Math.random() * 0.9)),
            rot: new THREE.Vector3(Math.random(), Math.random(), Math.random())
        };
        scene.add(mesh);
        asteroids.push(mesh);
    };

    // Partículas de onda de choque
    const spawnBurst = (pos, color, count = 18) => {
        const pGeo = new THREE.SphereGeometry(0.14, 6, 6);
        const pMat = new THREE.MeshBasicMaterial({ color });
        for (let i = 0; i < count; i++) {
            const p = new THREE.Mesh(pGeo, pMat);
            p.position.copy(pos);
            const ang = Math.random() * Math.PI * 2;
            const spd = 3 + Math.random() * 6;
            p.userData = {
                vel: new THREE.Vector3(Math.cos(ang) * spd, (Math.random() - 0.3) * 3, Math.sin(ang) * spd),
                life: 0.55 + Math.random() * 0.3
            };
            scene.add(p);
            particles.push(p);
        }
    };

    // =========================================================================
    // 7. ENTRADAS (MOUSE E TOUCH)
    // =========================================================================
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    const groundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
    const intersectPoint = new THREE.Vector3();

    const updateTargetFromClientXY = (clientX, clientY) => {
        if (!gameRunning || snakeMeshes.length === 0) return;
        pointer.x = (clientX / window.innerWidth) * 2 - 1;
        pointer.y = -(clientY / window.innerHeight) * 2 + 1;
        raycaster.setFromCamera(pointer, camera);
        if (raycaster.ray.intersectPlane(groundPlane, intersectPoint)) {
            const headPos = snakeMeshes[0].position;
            const dx = intersectPoint.x - headPos.x;
            const dz = intersectPoint.z - headPos.z;
            const len = Math.hypot(dx, dz);
            if (len > 0.3) {
                targetDirection.set(dx / len, dz / len);
            }
        }
    };

    window.addEventListener('mousemove', e => updateTargetFromClientXY(e.clientX, e.clientY));
    window.addEventListener('touchstart', e => {
        if (e.touches.length > 0) updateTargetFromClientXY(e.touches[0].clientX, e.touches[0].clientY);
    }, { passive: true });
    window.addEventListener('touchmove', e => {
        if (e.touches.length > 0) updateTargetFromClientXY(e.touches[0].clientX, e.touches[0].clientY);
    }, { passive: true });

    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });

    // =========================================================================
    // 8. CONTROLE DE ESTADO (INÍCIO, FIM DE JOGO, REINICIAR)
    // =========================================================================
    const scoreEl = document.getElementById('score-val');
    const bestEl = document.getElementById('best-val');
    const effectsEl = document.getElementById('status-effects');
    const startScreen = document.getElementById('start-screen');
    const gameoverScreen = document.getElementById('gameover-screen');

    const startGame = () => {
        score = 0;
        baseSpeed = 7.2;
        slowMoTimer = 0;
        invincibilityTimer = 0;
        shockwaveProgress = -1;
        teleportCooldown = 0;
        scoreEl.innerText = '0';

        collectibles.forEach(c => scene.remove(c));
        collectibles = [];
        asteroids.forEach(a => scene.remove(a));
        asteroids = [];
        particles.forEach(p => scene.remove(p));
        particles = [];

        resetSnake();
        createPortals();
        for (let i = 0; i < 6; i++) spawnCollectible();

        startScreen.classList.add('hidden');
        gameoverScreen.classList.add('hidden');
        gameRunning = true;
    };

    const endGame = (reason) => {
        gameRunning = false;
        if (score > highScore) {
            highScore = score;
            localStorage.setItem(STORAGE_KEY, String(highScore));
            bestEl.innerText = highScore;
        }
        document.getElementById('final-score').innerText = score;
        document.getElementById('gameover-reason').innerText = reason;
        gameoverScreen.classList.remove('hidden');
    };

    document.getElementById('start-btn').addEventListener('click', startGame);
    document.getElementById('restart-btn').addEventListener('click', startGame);

    // =========================================================================
    // 9. LOOP PRINCIPAL DE ANIMAÇÃO E FÍSICA
    // =========================================================================
    const clock = new THREE.Clock();

    const animate = () => {
        requestAnimationFrame(animate);
        const rawDt = Math.min(clock.getDelta(), 0.05);
        const dt = slowMoTimer > 0 ? rawDt * 0.55 : rawDt;

        // Parallax suave de fundo mesmo fora do jogo
        starLayers.forEach(layer => {
            layer.position.x -= direction.x * dt * 2.5 * layer.userData.speedFactor;
            layer.position.z -= direction.y * dt * 2.5 * layer.userData.speedFactor;
            if (Math.abs(layer.position.x) > 35) layer.position.x *= -0.9;
            if (Math.abs(layer.position.z) > 25) layer.position.z *= -0.9;
        });

        // Gira portais e coletáveis
        portals.forEach(p => p.children[1].rotation.z += rawDt * 2.6);
        collectibles.forEach(c => {
            c.rotation.y += rawDt * c.userData.rotSpeed;
            c.position.y = Math.sin(performance.now() * 0.004 + c.position.x) * 0.18;
        });

        // Atualiza partículas
        for (let i = particles.length - 1; i >= 0; i--) {
            const p = particles[i];
            p.position.addScaledVector(p.userData.vel, rawDt);
            p.userData.life -= rawDt;
            p.scale.setScalar(Math.max(0.01, p.userData.life));
            if (p.userData.life <= 0) {
                scene.remove(p);
                particles.splice(i, 1);
            }
        }

        if (gameRunning && snakeMeshes.length > 0) {
            if (slowMoTimer > 0) slowMoTimer -= rawDt;
            if (invincibilityTimer > 0) invincibilityTimer -= rawDt;
            if (teleportCooldown > 0) teleportCooldown -= rawDt;

            // Atualiza badges de bônus
            let badgesHtml = '';
            if (slowMoTimer > 0) badgesHtml += `<span class="badge badge-slow">Câmera Lenta ${Math.ceil(slowMoTimer)}s</span>`;
            if (invincibilityTimer > 0) badgesHtml += `<span class="badge badge-shield">Invencível ${Math.ceil(invincibilityTimer)}s</span>`;
            effectsEl.innerHTML = badgesHtml;

            // Direção suave
            direction.lerp(targetDirection, Math.min(1, rawDt * 8.5)).normalize();

            const speed = baseSpeed + Math.min(score * 0.14, 14);
            const head = snakeMeshes[0];
            head.position.x += direction.x * speed * dt;
            head.position.z += direction.y * speed * dt;

            // Anel de contenção: brilha mais quando perto da borda + rebate suave
            const nearWall =
                Math.abs(head.position.x) > ARENA_HALF_W - 2.4 ||
                Math.abs(head.position.z) > ARENA_HALF_H - 2.4;
            borders.forEach(b => {
                b.material.emissiveIntensity = nearWall ? 2.4 : 0.75;
                b.material.opacity = nearWall ? 0.9 : 0.35;
            });

            if (head.position.x > ARENA_HALF_W - 0.6) { head.position.x = ARENA_HALF_W - 0.6; direction.x = -Math.abs(direction.x); targetDirection.x = direction.x; }
            if (head.position.x < -ARENA_HALF_W + 0.6) { head.position.x = -ARENA_HALF_W + 0.6; direction.x = Math.abs(direction.x); targetDirection.x = direction.x; }
            if (head.position.z > ARENA_HALF_H - 0.6) { head.position.z = ARENA_HALF_H - 0.6; direction.y = -Math.abs(direction.y); targetDirection.y = direction.y; }
            if (head.position.z < -ARENA_HALF_H + 0.6) { head.position.z = -ARENA_HALF_H + 0.6; direction.y = Math.abs(direction.y); targetDirection.y = direction.y; }

            // Buracos Negros (Portais)
            if (teleportCooldown <= 0) {
                for (const p of portals) {
                    if (head.position.distanceTo(p.position) < 1.35) {
                        const dest = portals[p.userData.pairIndex];
                        head.position.copy(dest.position);
                        head.position.x += direction.x * 1.6;
                        head.position.z += direction.y * 1.6;
                        teleportCooldown = 0.9;
                        spawnBurst(dest.position, 0xc84bff, 22);
                        break;
                    }
                }
            }

            // Histórico do caminho para o corpo seguir
            snakePath.unshift(head.position.clone());
            const maxPath = snakeMeshes.length * 10;
            if (snakePath.length > maxPath) snakePath.length = maxPath;

            // Posiciona cada segmento e aplica onda de choque de brilho
            let pathIdx = 0;
            if (shockwaveProgress >= 0) shockwaveProgress += rawDt * 22;

            for (let i = 1; i < snakeMeshes.length; i++) {
                const targetDist = i * SEGMENT_SPACING;
                let accum = 0;
                while (pathIdx < snakePath.length - 1) {
                    const d = snakePath[pathIdx].distanceTo(snakePath[pathIdx + 1]);
                    if (accum + d >= targetDist) break;
                    accum += d;
                    pathIdx++;
                }
                const seg = snakeMeshes[i];
                if (snakePath[pathIdx]) seg.position.copy(snakePath[pathIdx]);

                // Feedback visual: onda de choque ou invencibilidade
                if (invincibilityTimer > 0) {
                    seg.material.emissive.setHex(0xff32c8);
                    seg.material.emissiveIntensity = 1.4;
                } else if (shockwaveProgress >= 0 && Math.abs(i - shockwaveProgress) < 2.2) {
                    seg.material.emissive.setHex(0x88ffff);
                    seg.material.emissiveIntensity = 2.5;
                } else {
                    seg.material.emissive.setHex(0x003366);
                    seg.material.emissiveIntensity = 0.45;
                }
            }
            if (shockwaveProgress > snakeMeshes.length + 3) shockwaveProgress = -1;

            // Colisão com a própria cauda (fim de jogo)
            if (invincibilityTimer <= 0) {
                for (let i = 7; i < snakeMeshes.length; i++) {
                    if (head.position.distanceTo(snakeMeshes[i].position) < 0.55) {
                        spawnBurst(head.position, 0xff4b6e, 30);
                        endGame('Você colidiu com a própria cauda cósmica!');
                        break;
                    }
                }
            }

            // Coleta de itens
            for (let i = collectibles.length - 1; i >= 0; i--) {
                const c = collectibles[i];
                if (head.position.distanceTo(c.position) < 1.15) {
                    score += c.userData.points;
                    scoreEl.innerText = score;
                    shockwaveProgress = 0;

                    if (c.userData.type === 'crystal') {
                        spawnBurst(c.position, 0xff55f0, 28);
                        if (Math.random() > 0.5) slowMoTimer = 6;
                        else invincibilityTimer = 5;
                    } else if (c.userData.type === 'planet') {
                        spawnBurst(c.position, 0xff9f68, 22);
                    } else {
                        spawnBurst(c.position, 0xffe066, 16);
                    }

                    // Cresce a cobra
                    const growCount = c.userData.type === 'planet' ? 2 : 1;
                    for (let g = 0; g < growCount; g++) {
                        const newSeg = createSnakeMesh(false);
                        newSeg.position.copy(snakeMeshes[snakeMeshes.length - 1].position);
                        snakeMeshes.push(newSeg);
                    }

                    scene.remove(c);
                    collectibles.splice(i, 1);
                    spawnCollectible();

                    // Fases mais avançadas: surgem asteroides devagar
                    if (score >= 10 && asteroids.length < Math.min(6, Math.floor(score / 8))) {
                        spawnAsteroid();
                    }
                }
            }

            // Asteroides
            for (let i = asteroids.length - 1; i >= 0; i--) {
                const a = asteroids[i];
                a.position.x += a.userData.vel.x * dt;
                a.position.z += a.userData.vel.y * dt;
                a.rotation.x += a.userData.rot.x * rawDt;
                a.rotation.y += a.userData.rot.y * rawDt;

                if (Math.abs(a.position.x) > ARENA_HALF_W) a.userData.vel.x *= -1;
                if (Math.abs(a.position.z) > ARENA_HALF_H) a.userData.vel.y *= -1;

                if (invincibilityTimer <= 0 && head.position.distanceTo(a.position) < 1.25) {
                    spawnBurst(head.position, 0xff8844, 30);
                    endGame('Sua nave-serpente foi atingida por um asteroide!');
                    break;
                }
            }

            // Câmera sutil acompanhando a cobra (efeito 3D dinâmico)
            camera.position.x += (head.position.x * 0.22 - camera.position.x) * rawDt * 3;
            camera.lookAt(head.position.x * 0.12, 0, head.position.z * 0.12);
        }

        renderer.render(scene, camera);
    };

    animate();
})();
</script>
</body>
</html>
"""

components.html(GAME_HTML, height=820, scrolling=False)
