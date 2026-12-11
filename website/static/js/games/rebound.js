// Rebound: a small paddle-and-ball game drawn on a <canvas> (Games page).
// Its colors come from the site's CSS variables, so it follows the night/day
// theme. The best score is kept only in the visitor's browser (localStorage).
(() => {
  "use strict";

  const root = document.querySelector("[data-game]");
  if (!root) return;

  const canvas = root.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const overlay = root.querySelector("[data-overlay]");
  const titleEl = root.querySelector("[data-title]");
  const hintEl = root.querySelector("[data-hint]");
  const levelEl = root.querySelector("[data-level]");
  const scoreEl = root.querySelector("[data-score]");
  const bestEl = root.querySelector("[data-best]");
  const livesEl = root.querySelector("[data-lives]");

  // --- Settings (game units; the canvas is scaled to the column width) -------
  const W = 720;
  const H = 480;
  const COLS = 10;
  const SIDE = 24;            // space between the bricks and the side walls
  const TOP = 44;             // space above the first row of bricks
  const GAP = 6;
  const BRICK_W = (W - 2 * SIDE - (COLS - 1) * GAP) / COLS;
  const BRICK_H = 20;
  const PADDLE_W = 104;
  const PADDLE_H = 12;
  const PADDLE_Y = H - 40;
  const PADDLE_SPEED = 640;   // with the keyboard, units per second
  const BALL_R = 7;
  const BALL_SPEED = 330;     // units per second on level 1
  const MAX_SPEEDUP = 1.6;    // the ball speeds up a little with every hit, up to this
  const LIVES = 3;
  const FADE_TIME = 0.22;     // seconds a broken brick takes to fade out
  const BEST_KEY = "rebound-best";

  // Levels: "1" is a brick, "2" a brick that takes two hits, "." no brick.
  // After the last level they start over, with a faster ball.
  const LEVELS = [
    [
      "1111111111",
      "1111111111",
      "1111111111",
      "1111111111",
      "1111111111",
    ],
    [
      "..111111..",
      ".11111111.",
      "111....111",
      "11......11",
      "2........2",
    ],
    [
      "2222222222",
      "1.1.1.1.1.",
      ".1.1.1.1.1",
      "1.1.1.1.1.",
      ".1.1.1.1.1",
    ],
    [
      "....22....",
      "...2112...",
      "..211112..",
      ".21111112.",
      "..211112..",
      "...2112...",
      "....22....",
    ],
    [
      "2.2.22.2.2",
      "1.1.11.1.1",
      "1.1.11.1.1",
      "1.1.11.1.1",
      "1.1.11.1.1",
      "2222222222",
    ],
  ];

  const touch = window.matchMedia("(hover: none) and (pointer: coarse)").matches;
  const TEXT = touch
    ? { start: "Tap to start", launch: "Tap to launch", resume: "Tap to resume", again: "Tap to play again" }
    : {
        start: "Press Space or click to start",
        launch: "Press Space or click to launch",
        resume: "Press Space or click to resume",
        again: "Press Space or click to play again",
      };

  // --- State ------------------------------------------------------------------
  let state = "start";        // start | serve | playing | paused | over
  let level = 1;
  let score = 0;
  let lives = LIVES;
  let best = readBest();
  let bricks = [];
  let fading = [];            // broken bricks, fading out
  let levelSpeed = BALL_SPEED;
  const paddle = { x: (W - PADDLE_W) / 2 };
  const ball = { x: W / 2, y: PADDLE_Y - BALL_R, vx: 0, vy: 0, speed: BALL_SPEED };
  const keys = { left: false, right: false };
  let pointerX = null;        // last mouse/finger position, in game units
  let colors = {};
  let scale = 1;
  let frameId = 0;
  let lastTime = 0;

  // --- Colors from the site's stylesheet --------------------------------------
  function toRgb(color) {
    const match = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(color);
    if (!match) return null;
    const hex = match[1].length === 3 ? match[1].replace(/./g, "$&$&") : match[1];
    const n = parseInt(hex, 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function mix(a, b, weight) {
    const A = toRgb(a);
    const B = toRgb(b);
    if (!A || !B) return a;
    return "rgb(" + A.map((v, i) => Math.round(v * weight + B[i] * (1 - weight))).join(", ") + ")";
  }

  function readColors() {
    const css = getComputedStyle(document.documentElement);
    const get = (name) => css.getPropertyValue(name).trim();
    colors = {
      stage: get("--code-bg"),
      text: get("--text"),
      muted: get("--muted"),
      accent: get("--accent"),
      strong: get("--accent-strong"),
      rows: [],
    };
    // Each row of bricks is the wine accent, a little softer than the row above.
    for (let row = 0; row < 8; row++) colors.rows.push(mix(colors.accent, colors.stage, 1 - row * 0.08));
  }

  // --- Best score ---------------------------------------------------------------
  function readBest() {
    try { return parseInt(localStorage.getItem(BEST_KEY), 10) || 0; } catch (e) { return 0; }
  }

  function saveBest() {
    if (score <= best) return;
    best = score;
    try { localStorage.setItem(BEST_KEY, String(best)); } catch (e) { /* private mode */ }
  }

  // --- Game flow ----------------------------------------------------------------
  function buildLevel() {
    const layout = LEVELS[(level - 1) % LEVELS.length];
    bricks = [];
    layout.forEach((line, row) => {
      for (let col = 0; col < COLS; col++) {
        const c = line[col];
        if (c !== "1" && c !== "2") continue;
        bricks.push({ x: SIDE + col * (BRICK_W + GAP), y: TOP + row * (BRICK_H + GAP), row, hits: c === "2" ? 2 : 1 });
      }
    });
    fading = [];
    levelSpeed = BALL_SPEED * Math.min(1 + 0.05 * (level - 1), 1.4);
  }

  function followPaddle() {
    ball.x = paddle.x + PADDLE_W / 2;
    ball.y = PADDLE_Y - BALL_R - 1;
  }

  function serve() {
    state = "serve";
    ball.speed = levelSpeed;
    ball.vx = 0;
    ball.vy = 0;
    followPaddle();
    hideOverlay();
    run();
  }

  function newGame() {
    level = 1;
    score = 0;
    lives = LIVES;
    updateHud();
    buildLevel();
    serve();
  }

  function launch() {
    const angle = (Math.random() - 0.5) * (Math.PI / 3.6);  // within 25° of straight up
    ball.vx = ball.speed * Math.sin(angle);
    ball.vy = -ball.speed * Math.cos(angle);
    state = "playing";
    run();
  }

  function pause() {
    if (state !== "playing") return;
    state = "paused";
    showOverlay("Paused", TEXT.resume);
  }

  function resume() {
    hideOverlay();
    state = "playing";
    run();
  }

  function nextLevel() {
    score += 50 * level;
    level += 1;
    updateHud();
    buildLevel();
    serve();
  }

  function loseLife() {
    lives -= 1;
    updateHud();
    if (lives > 0) serve();
    else gameOver();
  }

  function gameOver() {
    state = "over";
    const newBest = score > best;
    saveBest();
    updateHud();
    showOverlay("Game over", (newBest ? "New best: " : "Score: ") + score + " · " + TEXT.again);
  }

  // Space, click or tap: start, launch or resume, depending on the moment.
  function act() {
    if (state === "start" || state === "over") newGame();
    else if (state === "serve") launch();
    else if (state === "paused") resume();
  }

  // --- Screen text and score line -------------------------------------------------
  function showOverlay(title, hint) {
    titleEl.textContent = title;
    hintEl.textContent = hint;
    overlay.hidden = false;
    draw();
  }

  function hideOverlay() {
    overlay.hidden = true;
  }

  function updateHud() {
    levelEl.textContent = level;
    scoreEl.textContent = score;
    bestEl.textContent = Math.max(best, score);
    livesEl.replaceChildren(...Array.from({ length: LIVES }, (_, i) => {
      const dot = document.createElement("i");
      if (i >= lives) dot.className = "is-lost";
      return dot;
    }));
    livesEl.setAttribute("aria-label", lives + (lives === 1 ? " life" : " lives") + " left");
  }

  // --- Movement -------------------------------------------------------------------
  function update(dt) {
    // The paddle follows the mouse or finger, or moves with the arrow keys.
    if (pointerX !== null) paddle.x = pointerX - PADDLE_W / 2;
    else paddle.x += ((keys.right ? 1 : 0) - (keys.left ? 1 : 0)) * PADDLE_SPEED * dt;
    paddle.x = Math.max(0, Math.min(W - PADDLE_W, paddle.x));

    if (state === "serve") followPaddle();
    else if (state === "playing") moveBall(dt);

    fading = fading.filter((f) => (f.t += dt) < FADE_TIME);
  }

  function moveBall(dt) {
    // Small steps, so a fast ball never jumps over a brick.
    const steps = Math.max(1, Math.ceil((ball.speed * dt) / (BALL_R / 2)));
    const step = dt / steps;
    for (let i = 0; i < steps; i++) {
      ball.x += ball.vx * step;
      ball.y += ball.vy * step;

      if (ball.x < BALL_R) { ball.x = BALL_R; ball.vx = Math.abs(ball.vx); }
      else if (ball.x > W - BALL_R) { ball.x = W - BALL_R; ball.vx = -Math.abs(ball.vx); }
      if (ball.y < BALL_R) { ball.y = BALL_R; ball.vy = Math.abs(ball.vy); }

      // Paddle: where the ball lands sets the new angle, up to 60° from vertical.
      if (ball.vy > 0 &&
          ball.y + BALL_R >= PADDLE_Y && ball.y < PADDLE_Y + PADDLE_H &&
          ball.x + BALL_R >= paddle.x && ball.x - BALL_R <= paddle.x + PADDLE_W) {
        const offset = Math.max(-1, Math.min(1, (ball.x - (paddle.x + PADDLE_W / 2)) / (PADDLE_W / 2)));
        const angle = offset * (Math.PI / 3);
        ball.vx = ball.speed * Math.sin(angle);
        ball.vy = -ball.speed * Math.cos(angle);
        ball.y = PADDLE_Y - BALL_R;
      }

      if (ball.y - BALL_R > H) { loseLife(); return; }

      if (hitBrick() && bricks.length === 0) { nextLevel(); return; }
    }
  }

  function hitBrick() {
    for (let i = 0; i < bricks.length; i++) {
      const b = bricks[i];
      const nearX = Math.max(b.x, Math.min(ball.x, b.x + BRICK_W));
      const nearY = Math.max(b.y, Math.min(ball.y, b.y + BRICK_H));
      const dx = ball.x - nearX;
      const dy = ball.y - nearY;
      if (dx * dx + dy * dy > BALL_R * BALL_R) continue;

      // Bounce off the side of the brick that was hit.
      if (Math.abs(dx) > Math.abs(dy)) {
        ball.vx = dx > 0 ? Math.abs(ball.vx) : -Math.abs(ball.vx);
        ball.x = nearX + (dx > 0 ? BALL_R : -BALL_R);
      } else {
        ball.vy = dy > 0 ? Math.abs(ball.vy) : -Math.abs(ball.vy);
        ball.y = nearY + (dy > 0 ? BALL_R : -BALL_R);
      }

      b.hits -= 1;
      score += 10;
      if (b.hits === 0) {
        bricks.splice(i, 1);
        fading.push({ x: b.x, y: b.y, row: b.row, t: 0 });
      }

      const speed = Math.min(ball.speed * 1.012, levelSpeed * MAX_SPEEDUP);
      ball.vx *= speed / ball.speed;
      ball.vy *= speed / ball.speed;
      ball.speed = speed;

      updateHud();
      return true;
    }
    return false;
  }

  // --- Drawing ----------------------------------------------------------------------
  function box(x, y, w, h, r) {
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x, y, w, h, r);
    else ctx.rect(x, y, w, h);
    ctx.fill();
  }

  function draw() {
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    ctx.fillStyle = colors.stage;
    ctx.fillRect(0, 0, W, H);

    for (const b of bricks) {
      ctx.fillStyle = b.hits > 1 ? colors.strong : colors.rows[b.row];
      box(b.x, b.y, BRICK_W, BRICK_H, 4);
    }
    for (const f of fading) {
      const k = f.t / FADE_TIME;
      const s = 1 - 0.35 * k;   // shrinks while it fades
      ctx.globalAlpha = 1 - k;
      ctx.fillStyle = colors.rows[f.row];
      box(f.x + (BRICK_W * (1 - s)) / 2, f.y + (BRICK_H * (1 - s)) / 2, BRICK_W * s, BRICK_H * s, 4);
    }
    ctx.globalAlpha = 1;

    ctx.fillStyle = colors.accent;
    box(paddle.x, PADDLE_Y, PADDLE_W, PADDLE_H, PADDLE_H / 2);

    ctx.fillStyle = colors.text;
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, BALL_R, 0, Math.PI * 2);
    ctx.fill();

    if (state === "serve") {
      ctx.textAlign = "center";
      ctx.fillStyle = colors.text;
      ctx.font = "600 20px Inter, system-ui, sans-serif";
      ctx.fillText("Level " + level, W / 2, H - 150);
      ctx.fillStyle = colors.muted;
      ctx.font = "400 15px Inter, system-ui, sans-serif";
      ctx.fillText(TEXT.launch, W / 2, H - 122);
    }
  }

  function resize() {
    const width = canvas.clientWidth;
    if (!width) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);   // sharp on high-resolution screens
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round((width * dpr * H) / W);
    scale = canvas.width / W;
    draw();
  }

  // --- Animation loop (runs only while something moves) -----------------------------
  function run() {
    if (frameId) return;
    lastTime = performance.now();
    frameId = requestAnimationFrame(frame);
  }

  function frame(now) {
    frameId = 0;
    const dt = Math.min((now - lastTime) / 1000, 1 / 30);
    lastTime = now;
    update(dt);
    draw();
    if (!frameId && (state === "serve" || state === "playing" || fading.length)) {
      frameId = requestAnimationFrame(frame);
    }
  }

  // --- Controls -------------------------------------------------------------------
  const isLeft = (key) => key === "ArrowLeft" || key === "a" || key === "A";
  const isRight = (key) => key === "ArrowRight" || key === "d" || key === "D";
  const onControl = () => {
    const el = document.activeElement;
    return el && el.closest && el.closest("a, button, input, select, textarea");
  };

  document.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const key = event.key;
    const moving = state === "serve" || state === "playing";
    if (isLeft(key) || isRight(key)) {
      if (isLeft(key)) keys.left = true; else keys.right = true;
      pointerX = null;
      if (moving) event.preventDefault();
    } else if (key === " " || key === "Enter") {
      if (onControl()) return;           // let links and buttons (e.g. the theme switch) work
      event.preventDefault();
      if (event.repeat) return;
      if (state === "playing") pause(); else act();
    } else if (key === "p" || key === "P" || key === "Escape") {
      if (state === "playing") pause();
      else if (state === "paused") resume();
    }
  });

  document.addEventListener("keyup", (event) => {
    if (isLeft(event.key)) keys.left = false;
    if (isRight(event.key)) keys.right = false;
  });

  const toGameX = (event) => {
    const rect = canvas.getBoundingClientRect();
    return ((event.clientX - rect.left) / rect.width) * W;
  };

  canvas.addEventListener("pointermove", (event) => { pointerX = toGameX(event); });
  canvas.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "mouse" && event.button !== 0) return;
    pointerX = toGameX(event);
    if (state !== "playing") act();
  });

  // Pause when the visitor switches tabs or windows.
  document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
  window.addEventListener("blur", pause);

  // Repaint with the new colors when the night/day theme changes.
  new MutationObserver(() => { readColors(); draw(); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  // --- Start ------------------------------------------------------------------------
  readColors();
  buildLevel();
  followPaddle();
  updateHud();
  showOverlay("Rebound", TEXT.start);
  resize();
  if ("ResizeObserver" in window) new ResizeObserver(resize).observe(canvas);
  else window.addEventListener("resize", resize);
  if (document.fonts) document.fonts.ready.then(draw);
})();
