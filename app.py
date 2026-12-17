import streamlit as st
import streamlit.components.v1 as components

# ==============================================================================
# CONFIGURAÇÃO DA PÁGINA E ARQUITETURA
# Fluxo: Entradas -> Processos -> Memória -> Armazenamento -> Saída
# ==============================================================================
st.set_page_config(
    page_title="Cosmic Snake 3D - Labirinto Espacial",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilo global minimalista para imersão espacial
st.markdown("""
    <style>
        .stApp {
            background-color: #02030a;
            color: #e0f2fe;
        }
        #MainMenu, footer, header {visibility: hidden;}
        .block-container {
            padding-top: 0.8rem;
            padding-bottom: 0rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .title-header {
            text-align: center;
            font-family: 'Segoe UI', system-ui, sans-serif;
            letter-spacing: 2px;
            margin-bottom: 4px;
            color: #7dd3fc;
            text-shadow: 0 0 12px rgba(56, 189, 248, 0.7);
            font-size: 1.4rem;
            font-weight: 700;
        }
        .subtitle {
            text-align: center;
            font-size: 0.82rem;
            color: #94a3b8;
            margin-bottom: 8px;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title-header">🌌 COSMIC SNAKE 3D — LABIRINTO ESPACIAL</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Controle com o <b>Mouse</b> (Desktop) ou <b>Toque na Tela</b> (Mobile) • Colete energia cósmica, atravesse Buracos Negros e desvie dos Asteroides</div>', unsafe_allow_html=True)

# ==============================================================================
# MOTOR DO JOGO (RENDERIZAÇÃO 3D SIMULADA / PARALLAX / FÍSICA EM TEMPO REAL)
# Embarcado em arquivo único para compatibilidade total com GitHub / Streamlit
# ==============================================================================
GAME_HTML = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  body {
    background: #02030a;
    overflow: hidden;
    font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    width: 100vw;
    touch-action: none;
  }
  #gameContainer {
    position: relative;
    width: 100%;
    height: 100%;
    max-width: 1200px;
    max-height: 760px;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 0 40px rgba(0, 212, 255, 0.25), inset 0 0 25px rgba(0, 212, 255, 0.15);
    background: #02030a;
  }
  canvas {
    display: block;
    width: 100%;
    height: 100%;
    cursor: crosshair;
  }
  /* HUD / Saída de Placar */
  #hud {
    position: absolute;
    top: 14px;
    left: 18px;
    right: 18px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    pointer-events: none;
    z-index: 10;
  }
  .hud-box {
    background: rgba(5, 12, 30, 0.68);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(56, 189, 248, 0.35);
    border-radius: 10px;
    padding: 8px 16px;
    color: #f0f9ff;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.5);
  }
  .hud-label { font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: #7dd3fc; }
  .hud-value { font-size: 22px; font-weight: 800; line-height: 1.2; text-shadow: 0 0 10px rgba(56,189,248,0.6); }
  #buffBar {
    display: flex;
    gap: 8px;
    margin-top: 6px;
  }
  .buff-pill {
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
    display: none;
    box-shadow: 0 0 12px currentColor;
  }
  .buff-slow { background: rgba(14, 165, 233, 0.25); color: #38bdf8; border: 1px solid #38bdf8; }
  .buff-shield { background: rgba(168, 85, 247, 0.25); color: #c084fc; border: 1px solid #c084fc; }

  /* Tela de Fim de Jogo / Início */
  #overlay {
    position: absolute;
    inset: 0;
    background: rgba(2, 4, 15, 0.78);
    backdrop-filter: blur(6px);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    z-index: 20;
    text-align: center;
    padding: 20px;
    transition: opacity 0.25s ease;
  }
  #overlay h1 {
    font-size: 2.6rem;
    color: #f43f5e;
    text-shadow: 0 0 22px rgba(244, 63, 94, 0.8);
    margin-bottom: 10px;
    letter-spacing: 3px;
  }
  #overlay p {
    color: #cbd5e1;
    font-size: 1.1rem;
    margin-bottom: 22px;
    max-width: 480px;
    line-height: 1.5;
  }
  .stats-grid {
    display: flex;
    gap: 20px;
    margin-bottom: 26px;
  }
  .stat-card {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(56, 189, 248, 0.4);
    border-radius: 10px;
    padding: 12px 22px;
  }
  .stat-card span { display: block; font-size: 11px; color: #7dd3fc; text-transform: uppercase; letter-spacing: 1px; }
  .stat-card strong { font-size: 1.8rem; color: #fff; }
  #btnRestart {
    background: linear-gradient(135deg, #0284c7, #6366f1);
    color: #fff;
    border: none;
    padding: 14px 38px;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    border-radius: 30px;
    cursor: pointer;
    box-shadow: 0 0 25px rgba(56, 189, 248, 0.55);
    transition: transform 0.15s, box-shadow 0.15s;
  }
  #btnRestart:hover {
    transform: scale(1.05);
    box-shadow: 0 0 35px rgba(99, 102, 241, 0.85);
  }
  #btnRestart:active { transform: scale(0.97); }
</style>
</head>
<body>
<div id="gameContainer">
  <canvas id="gameCanvas"></canvas>

  <!-- HUD: SAÍDA EM TEMPO REAL -->
  <div id="hud">
    <div>
      <div class="hud-box">
        <div class="hud-label">Placar</div>
        <div class="hud-value" id="scoreVal">0</div>
      </div>
      <div id="buffBar">
        <div class="buff-pill buff-slow" id="pillSlow">⏳ CÂMERA LENTA</div>
        <div class="buff-pill buff-shield" id="pillShield">🛡️ INVENCÍVEL</div>
      </div>
    </div>
    <div style="display:flex; gap:10px;">
      <div class="hud-box" style="text-align:right;">
        <div class="hud-label">Recorde</div>
        <div class="hud-value" id="highScoreVal" style="color:#fcd34d;">0</div>
      </div>
      <div class="hud-box" style="text-align:right;">
        <div class="hud-label">Fase / Vel.</div>
        <div class="hud-value" id="levelVal" style="color:#c084fc;">1</div>
      </div>
    </div>
  </div>

  <!-- TELA DE FIM DE JOGO -->
  <div id="overlay" style="display:none;">
    <h1 id="overlayTitle">FIM DE JOGO</h1>
    <p id="overlayDesc">A nave-serpente colidiu com a própria cauda no vazio espacial.</p>
    <div class="stats-grid">
      <div class="stat-card"><span>Placar Final</span><strong id="finalScore">0</strong></div>
      <div class="stat-card"><span>Recorde</span><strong id="finalHigh" style="color:#fcd34d;">0</strong></div>
      <div class="stat-card"><span>Tamanho</span><strong id="finalLen" style="color:#38bdf8;">0</strong></div>
    </div>
    <button id="btnRestart">REINICIAR MISSÃO</button>
  </div>
</div>

<script>
(() => {
  // =========================================================================
  // 1. ARMAZENAMENTO (Persistência Local de Recorde)
  // =========================================================================
  const STORAGE_KEY = 'cosmic_snake_3d_highscore';
  function getHighScore() {
    try { return parseInt(localStorage.getItem(STORAGE_KEY) || '0', 10); } catch { return 0; }
  }
  function saveHighScore(val) {
    try { if (val > getHighScore()) localStorage.setItem(STORAGE_KEY, String(val)); } catch {}
  }

  // =========================================================================
  // 2. CONFIGURAÇÃO DE CANVAS & MEMÓRIA DE ESTADO
  // =========================================================================
  const canvas = document.getElementById('gameCanvas');
  const ctx = canvas.getContext('2d');
  const container = document.getElementById('gameContainer');

  const uiScore = document.getElementById('scoreVal');
  const uiHigh = document.getElementById('highScoreVal');
  const uiLevel = document.getElementById('levelVal');
  const pillSlow = document.getElementById('pillSlow');
  const pillShield = document.getElementById('pillShield');
  const overlay = document.getElementById('overlay');
  const overlayTitle = document.getElementById('overlayTitle');
  const overlayDesc = document.getElementById('overlayDesc');
  const finalScore = document.getElementById('finalScore');
  const finalHigh = document.getElementById('finalHigh');
  const finalLen = document.getElementById('finalLen');
  const btnRestart = document.getElementById('btnRestart');

  let W = 900, H = 620;
  function resize() {
    const rect = container.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = rect.width;
    H = rect.height;
    canvas.width = W * dpr;
    canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener('resize', resize);
  resize();

  // Estado da Memória do Jogo
  let gameState = 'PLAYING'; // PLAYING | GAMEOVER
  let score = 0;
  let highScore = getHighScore();
  let level = 1;
  let time = 0;

  // Cobrinha (Lista de segmentos 3D-like)
  let snake = [];
  let snakeAngle = 0;
  let targetAngle = 0;
  let baseSpeed = 2.4; // Velocidade inicial lenta e suave
  let currentSpeed = 2.4;
  let segSpacing = 11;
  let targetLength = 22;
  let pulseIndex = -999; // Onda de choque de crescimento

  // Buffs temporários
  let slowTimer = 0;     // frames
  let shieldTimer = 0;   // frames

  // Elementos do Universo
  let starsLayers = [];
  let nebulae = [];
  let foods = [];
  let particles = [];
  let asteroids = [];
  let portals = [];
  let portalCooldown = 0;
  let cameraOffset = { x: 0, y: 0 };

  // =========================================================================
  // 3. ENTRADAS (Mouse Desktop & Touch Mobile)
  // =========================================================================
  let pointer = { x: W / 2 + 120, y: H / 2, active: false };

  function updatePointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = clientX - rect.left;
    pointer.y = clientY - rect.top;
    pointer.active = true;
  }

  canvas.addEventListener('mousemove', e => updatePointer(e.clientX, e.clientY));
  canvas.addEventListener('touchstart', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
  }, { passive: true });
  canvas.addEventListener('touchmove', e => {
    if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY);
  }, { passive: true });

  btnRestart.addEventListener('click', initGame);

  // =========================================================================
  // 4. INICIALIZAÇÃO DO UNIVERSO (Parallax, Nebulosas, Portais)
  // =========================================================================
  function initUniverse() {
    starsLayers = [[], [], []];
    const counts = [90, 60, 35];
    const sizes = [0.8, 1.4, 2.2];
    for (let l = 0; l < 3; l++) {
      for (let i = 0; i < counts[l]; i++) {
        starsLayers[l].push({
          x: Math.random() * W,
          y: Math.random() * H,
          r: sizes[l] * (0.6 + Math.random() * 0.7),
          alpha: 0.35 + Math.random() * 0.65,
          twinkle: Math.random() * Math.PI * 2,
          color: ['#ffffff', '#bae6fd', '#e9d5ff', '#fef08a'][Math.floor(Math.random() * 4)]
        });
      }
    }

    nebulae = [
      { x: W * 0.22, y: H * 0.28, r: 280, color: 'rgba(109, 40, 217, 0.14)' },
      { x: W * 0.78, y: H * 0.72, r: 320, color: 'rgba(14, 116, 144, 0.13)' },
      { x: W * 0.65, y: H * 0.22, r: 240, color: 'rgba(190, 24, 93, 0.10)' },
      { x: W * 0.30, y: H * 0.80, r: 250, color: 'rgba(59, 130, 246, 0.11)' }
    ];

    // Par de Buracos Negros (Portais)
    portals = [
      { x: W * 0.18, y: H * 0.24, r: 24, color: '#38bdf8', pair: 1 },
      { x: W * 0.82, y: H * 0.76, r: 24, color: '#c084fc', pair: 0 }
    ];
  }

  function spawnFood(typeOverride = null) {
    let type = typeOverride;
    if (!type) {
      const r = Math.random();
      if (r < 0.68) type = 'star';       // Comum: +1 ponto
      else if (r < 0.90) type = 'planet'; // Raro: +3 pontos
      else type = 'crystal';              // Especial: +2 pontos + Bônus
    }
    const margin = 55;
    let x, y, tries = 0;
    do {
      x = margin + Math.random() * (W - margin * 2);
      y = margin + Math.random() * (H - margin * 2);
      tries++;
    } while (tries < 20 && (
      portals.some(p => Math.hypot(x - p.x, y - p.y) < 60) ||
      asteroids.some(a => Math.hypot(x - a.x, y - a.y) < a.r + 30)
    ));

    foods.push({
      x, y, type,
      r: type === 'star' ? 9 : type === 'planet' ? 14 : 12,
      pulse: Math.random() * Math.PI * 2,
      rot: Math.random() * Math.PI * 2,
      subType: Math.random() < 0.5 ? 'slow' : 'shield'
    });
  }

  function spawnAsteroid() {
    const margin = 70;
    const x = margin + Math.random() * (W - margin * 2);
    const y = margin + Math.random() * (H - margin * 2);
    const head = snake[0];
    if (head && Math.hypot(x - head.x, y - head.y) < 160) return;

    const r = 16 + Math.random() * 14;
    const vertices = [];
    const sides = 8 + Math.floor(Math.random() * 4);
    for (let i = 0; i < sides; i++) {
      const a = (i / sides) * Math.PI * 2;
      const dist = r * (0.72 + Math.random() * 0.35);
      vertices.push({ x: Math.cos(a) * dist, y: Math.sin(a) * dist });
    }

    asteroids.push({
      x, y, r,
      vx: (Math.random() - 0.5) * 0.45,
      vy: (Math.random() - 0.5) * 0.45,
      rot: Math.random() * Math.PI * 2,
      vRot: (Math.random() - 0.5) * 0.015,
      vertices
    });
  }

  function emitParticles(x, y, color, count = 16, speed = 3.5) {
    for (let i = 0; i < count; i++) {
      const a = Math.random() * Math.PI * 2;
      const s = 0.5 + Math.random() * speed;
      particles.push({
        x, y,
        vx: Math.cos(a) * s,
        vy: Math.sin(a) * s,
        r: 1.5 + Math.random() * 3,
        color,
        life: 1.0,
        decay: 0.02 + Math.random() * 0.025
      });
    }
  }

  function initGame() {
    resize();
    initUniverse();
    score = 0;
    level = 1;
    baseSpeed = 2.4;
    currentSpeed = baseSpeed;
    slowTimer = 0;
    shieldTimer = 0;
    portalCooldown = 0;
    targetLength = 22;
    pulseIndex = -999;
    foods = [];
    asteroids = [];
    particles = [];
    snake = [];

    const startX = W / 2;
    const startY = H / 2;
    snakeAngle = 0;
    targetAngle = 0;
    for (let i = 0; i < targetLength; i++) {
      snake.push({ x: startX - i * 4, y: startY });
    }

    for (let i = 0; i < 4; i++) spawnFood('star');
    spawnFood('planet');
    spawnFood('crystal');

    gameState = 'PLAYING';
    overlay.style.display = 'none';
    updateHUD();
  }

  // =========================================================================
  // 5. PROCESSOS (Física, Colisões, Portais, Crescimento)
  // =========================================================================
  function updateHUD() {
    uiScore.textContent = score;
    uiHigh.textContent = highScore;
    uiLevel.textContent = level;
    pillSlow.style.display = slowTimer > 0 ? 'inline-block' : 'none';
    pillShield.style.display = shieldTimer > 0 ? 'inline-block' : 'none';
  }

  function triggerGameOver(reason) {
    gameState = 'GAMEOVER';
    saveHighScore(score);
    highScore = getHighScore();
    finalScore.textContent = score;
    finalHigh.textContent = highScore;
    finalLen.textContent = snake.length;
    overlayDesc.textContent = reason;
    overlay.style.display = 'flex';
    updateHUD();
  }

  function update() {
    time += 0.03;
    if (gameState !== 'PLAYING') return;

    const head = snake[0];

    // Direção baseada no mouse / touch
    if (pointer.active) {
      targetAngle = Math.atan2(pointer.y - head.y, pointer.x - head.x);
    }
    let diff = targetAngle - snakeAngle;
    while (diff > Math.PI) diff -= Math.PI * 2;
    while (diff < -Math.PI) diff += Math.PI * 2;
    snakeAngle += diff * 0.14;

    // Velocidade dinâmica com Câmera Lenta
    if (slowTimer > 0) slowTimer--;
    if (shieldTimer > 0) shieldTimer--;
    if (portalCooldown > 0) portalCooldown--;

    currentSpeed = baseSpeed * (slowTimer > 0 ? 0.55 : 1.0);

    // Move cabeça
    const nx = head.x + Math.cos(snakeAngle) * currentSpeed;
    const ny = head.y + Math.sin(snakeAngle) * currentSpeed;

    // Anel de Contenção (Rebote energético nas bordas com faíscas)
    let bx = nx, by = ny;
    const pad = 16;
    if (nx < pad || nx > W - pad) {
      snakeAngle = Math.PI - snakeAngle;
      bx = Math.max(pad, Math.min(W - pad, nx));
      emitParticles(bx, by, '#38bdf8', 10, 2.8);
    }
    if (ny < pad || ny > H - pad) {
      snakeAngle = -snakeAngle;
      by = Math.max(pad, Math.min(H - pad, ny));
      emitParticles(bx, by, '#38bdf8', 10, 2.8);
    }

    // Teleporte via Buracos Negros (Portais)
    if (portalCooldown <= 0) {
      for (const p of portals) {
        if (Math.hypot(bx - p.x, by - p.y) < p.r + 6) {
          const dest = portals[p.pair];
          bx = dest.x + Math.cos(snakeAngle) * (dest.r + 14);
          by = dest.y + Math.sin(snakeAngle) * (dest.r + 14);
          portalCooldown = 40;
          emitParticles(p.x, p.y, p.color, 20, 4);
          emitParticles(dest.x, dest.y, dest.color, 24, 4.5);
          break;
        }
      }
    }

    // Atualiza Parallax da câmera
    cameraOffset.x += (Math.cos(snakeAngle) * -14 - cameraOffset.x) * 0.05;
    cameraOffset.y += (Math.sin(snakeAngle) * -14 - cameraOffset.y) * 0.05;

    // Adiciona nova posição da cabeça e mantém segmentos suaves
    snake.unshift({ x: bx, y: by });
    while (snake.length > targetLength) snake.pop();

    // Avança onda de choque de crescimento
    if (pulseIndex >= -5 && pulseIndex < snake.length + 5) {
      pulseIndex += 1.4;
    }

    // Colisão com Comidas (Coletáveis)
    for (let i = foods.length - 1; i >= 0; i--) {
      const f = foods[i];
      if (Math.hypot(bx - f.x, by - f.y) < f.r + 13) {
        foods.splice(i, 1);

        let pts = 1;
        let grow = 6;
        let pColor = '#fde047';

        if (f.type === 'planet') {
          pts = 3; grow = 12; pColor = '#38bdf8';
        } else if (f.type === 'crystal') {
          pts = 2; grow = 8; pColor = '#e879f9';
          if (f.subType === 'slow') slowTimer = 300;
          else shieldTimer = 300;
        }

        score += pts;
        if (score > highScore) highScore = score;
        targetLength += grow;
        pulseIndex = 0; // Inicia onda de brilho até a cauda

        // Aumenta velocidade e dificuldade gradualmente
        baseSpeed = Math.min(6.2, 2.4 + score * 0.055);
        const newLevel = Math.floor(score / 8) + 1;
        if (newLevel > level) {
          level = newLevel;
          if (asteroids.length < 7) spawnAsteroid();
        }

        emitParticles(f.x, f.y, pColor, 20, 4.2);
        spawnFood();
        updateHUD();
      }
    }

    // Garante variedade mínima de itens
    if (foods.length < 5) spawnFood();

    // Atualiza Asteroides e verifica colisão
    for (const a of asteroids) {
      a.x += a.vx * (slowTimer > 0 ? 0.5 : 1);
      a.y += a.vy * (slowTimer > 0 ? 0.5 : 1);
      a.rot += a.vRot;
      if (a.x < a.r + 15 || a.x > W - a.r - 15) a.vx *= -1;
      if (a.y < a.r + 15 || a.y > H - a.r - 15) a.vy *= -1;

      if (shieldTimer <= 0 && Math.hypot(bx - a.x, by - a.y) < a.r + 8) {
        emitParticles(bx, by, '#f43f5e', 30, 5);
        triggerGameOver('Sua serpente cósmica colidiu com um asteroide em alta velocidade!');
        return;
      }
    }

    // Colisão com a própria cauda (ignorando pescoço próximo)
    if (shieldTimer <= 0 && snake.length > 36) {
      for (let i = 28; i < snake.length; i += 2) {
        const s = snake[i];
        if (Math.hypot(bx - s.x, by - s.y) < 10) {
          emitParticles(bx, by, '#f43f5e', 32, 5.5);
          triggerGameOver('A cobrinha colidiu com ela mesma no labirinto espacial!');
          return;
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

    if (time % 0.5 < 0.04) updateHUD();
  }

  // =========================================================================
  // 6. SAÍDA VISUAL 3D (Nebulosas, Parallax, Grade Holográfica, Cobrinha)
  // =========================================================================
  function drawBackground() {
    // Fundo espacial profundo
    const bgGrad = ctx.createRadialGradient(W/2, H/2, 50, W/2, H/2, Math.max(W, H) * 0.75);
    bgGrad.addColorStop(0, '#070b22');
    bgGrad.addColorStop(0.5, '#030512');
    bgGrad.addColorStop(1, '#010207');
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    // Nebulosas suaves e translúcidas
    for (const n of nebulae) {
      const nx = n.x + cameraOffset.x * 0.4;
      const ny = n.y + cameraOffset.y * 0.4;
      const g = ctx.createRadialGradient(nx, ny, 10, nx, ny, n.r);
      g.addColorStop(0, n.color);
      g.addColorStop(1, 'transparent');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(nx, ny, n.r, 0, Math.PI * 2);
      ctx.fill();
    }

    // Estrelas com efeito Parallax em 3 camadas
    for (let l = 0; l < 3; l++) {
      const factor = (l + 1) * 0.45;
      for (const s of starsLayers[l]) {
        const sx = (s.x + cameraOffset.x * factor + W) % W;
        const sy = (s.y + cameraOffset.y * factor + H) % H;
        const tw = 0.6 + 0.4 * Math.sin(time * 2.5 + s.twinkle);
        ctx.globalAlpha = s.alpha * tw;
        ctx.fillStyle = s.color;
        ctx.beginPath();
        ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;

    // Grade Holográfica (Radar Estelar sutil)
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.065)';
    ctx.lineWidth = 1;
    const step = 48;
    const ox = (cameraOffset.x * 0.8) % step;
    const oy = (cameraOffset.y * 0.8) % step;
    ctx.beginPath();
    for (let x = ox; x < W; x += step) {
      ctx.moveTo(x, 0); ctx.lineTo(x, H);
    }
    for (let y = oy; y < H; y += step) {
      ctx.moveTo(0, y); ctx.lineTo(W, y);
    }
    ctx.stroke();

    // Anel de Contenção (Campo de Força nas bordas)
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.55)';
    ctx.lineWidth = 3;
    ctx.strokeRect(6, 6, W - 12, H - 12);
    ctx.strokeStyle = 'rgba(168, 85, 247, 0.35)';
    ctx.lineWidth = 1;
    ctx.strokeRect(11, 11, W - 22, H - 22);
  }

  function drawPortals() {
    for (const p of portals) {
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(time * 1.4);

      // Disco de acreção luminoso
      const g = ctx.createRadialGradient(0, 0, 4, 0, 0, p.r * 1.6);
      g.addColorStop(0, '#000000');
      g.addColorStop(0.45, '#09090b');
      g.addColorStop(0.65, p.color);
      g.addColorStop(1, 'transparent');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(0, 0, p.r * 1.6, 0, Math.PI * 2);
      ctx.fill();

      // Anel espiral
      ctx.strokeStyle = p.color;
      ctx.lineWidth = 2;
      ctx.setLineDash([8, 6]);
      ctx.beginPath();
      ctx.arc(0, 0, p.r * 0.95, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }
  }

  function drawFoods() {
    for (const f of foods) {
      f.pulse += 0.08;
      f.rot += 0.03;
      const scale = 1 + Math.sin(f.pulse) * 0.1;

      ctx.save();
      ctx.translate(f.x, f.y);
      ctx.scale(scale, scale);

      if (f.type === 'star') {
        // Estrela / Fragmento de poeira cósmica
        const g = ctx.createRadialGradient(0, 0, 1, 0, 0, f.r * 1.8);
        g.addColorStop(0, '#fffbeb');
        g.addColorStop(0.4, '#fde047');
        g.addColorStop(1, 'transparent');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(0, 0, f.r * 1.8, 0, Math.PI * 2);
        ctx.fill();

        ctx.rotate(f.rot);
        ctx.fillStyle = '#fef08a';
        ctx.beginPath();
        for (let i = 0; i < 4; i++) {
          ctx.lineTo(0, -f.r * 1.2);
          ctx.lineTo(f.r * 0.35, -f.r * 0.35);
          ctx.rotate(Math.PI / 2);
        }
        ctx.closePath();
        ctx.fill();

      } else if (f.type === 'planet') {
        // Planeta 3D com anéis (Saturno-like)
        ctx.rotate(-0.35);
        ctx.strokeStyle = 'rgba(125, 211, 252, 0.8)';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.ellipse(0, 0, f.r * 1.7, f.r * 0.5, 0, 0, Math.PI * 2);
        ctx.stroke();

        const g = ctx.createRadialGradient(-f.r*0.35, -f.r*0.35, 1, 0, 0, f.r);
        g.addColorStop(0, '#e0f2fe');
        g.addColorStop(0.45, '#0284c7');
        g.addColorStop(1, '#1e1b4b');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(0, 0, f.r, 0, Math.PI * 2);
        ctx.fill();

      } else {
        // Cristal de Energia / Núcleo de Plasma
        ctx.rotate(f.rot);
        const col = f.subType === 'slow' ? '#38bdf8' : '#d946ef';
        ctx.shadowColor = col;
        ctx.shadowBlur = 16;
        ctx.fillStyle = col;
        ctx.beginPath();
        ctx.moveTo(0, -f.r * 1.3);
        ctx.lineTo(f.r * 0.9, 0);
        ctx.lineTo(0, f.r * 1.3);
        ctx.lineTo(-f.r * 0.9, 0);
        ctx.closePath();
        ctx.fill();

        ctx.fillStyle = '#fff';
        ctx.beginPath();
        ctx.arc(0, 0, f.r * 0.35, 0, Math.PI * 2);
        ctx.fill();
        ctx.shadowBlur = 0;
      }
      ctx.restore();
    }
  }

  function drawAsteroids() {
    for (const a of asteroids) {
      ctx.save();
      ctx.translate(a.x, a.y);
      ctx.rotate(a.rot);

      const g = ctx.createRadialGradient(-a.r*0.3, -a.r*0.3, 2, 0, 0, a.r);
      g.addColorStop(0, '#94a3b8');
      g.addColorStop(0.6, '#475569');
      g.addColorStop(1, '#0f172a');
      ctx.fillStyle = g;
      ctx.strokeStyle = '#64748b';
      ctx.lineWidth = 1.5;

      ctx.beginPath();
      a.vertices.forEach((v, idx) => {
        if (idx === 0) ctx.moveTo(v.x, v.y);
        else ctx.lineTo(v.x, v.y);
      });
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }
  }

  function drawSnake() {
    // Desenha da cauda para a cabeça para profundidade 3D correta
    for (let i = snake.length - 1; i >= 0; i--) {
      const s = snake[i];
      const t = i / Math.max(1, snake.length);
      const radius = Math.max(3.5, 11.5 * (1 - t * 0.58));

      // Verifica se a onda de choque de crescimento está passando aqui
      const isPulse = Math.abs(i - pulseIndex) < 3.5;

      ctx.save();
      ctx.translate(s.x, s.y);

      let c1, c2;
      if (isPulse) {
        c1 = '#ffffff'; c2 = '#f0abfc';
      } else if (shieldTimer > 0) {
        c1 = '#f3e8ff'; c2 = '#a855f7';
      } else if (slowTimer > 0) {
        c1 = '#e0f2fe'; c2 = '#0284c7';
      } else {
        c1 = i === 0 ? '#ffffff' : '#7dd3fc';
        c2 = i % 6 < 3 ? '#0284c7' : '#312e81';
      }

      // Efeito esférico 3D (Luz especular deslocada)
      const g = ctx.createRadialGradient(-radius * 0.35, -radius * 0.35, radius * 0.1, 0, 0, radius);
      g.addColorStop(0, c1);
      g.addColorStop(0.65, c2);
      g.addColorStop(1, '#020617');
      ctx.fillStyle = g;
      if (isPulse || i === 0) {
        ctx.shadowColor = isPulse ? '#e879f9' : '#38bdf8';
        ctx.shadowBlur = isPulse ? 18 : 12;
      }

      ctx.beginPath();
      ctx.arc(0, 0, isPulse ? radius * 1.25 : radius, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;

      // Olhos brilhantes na cabeça
      if (i === 0) {
        ctx.rotate(snakeAngle);
        ctx.fillStyle = '#fde047';
        ctx.beginPath();
        ctx.arc(4, -4.5, 2.3, 0, Math.PI * 2);
        ctx.arc(4, 4.5, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  function drawParticles() {
    for (const p of particles) {
      ctx.globalAlpha = Math.max(0, p.life);
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function loop() {
    update();
    drawBackground();
    drawPortals();
    drawFoods();
    drawAsteroids();
    drawSnake();
    drawParticles();
    requestAnimationFrame(loop);
  }

  // Inicia o jogo
  initGame();
  loop();
})();
</script>
</body>
</html>
"""

# Renderiza o motor do jogo em tela ampla
components.html(GAME_HTML, height=640, scrolling=False)
