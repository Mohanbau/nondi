/**
 * NONDI: GRAMA GRID ("Village Grid")
 * Complete Tamil Village Hopscotch Game Engine
 * Features Canvas graphics, procedural Web Audio engine, interactive NPCs,
 * environmental storytelling, power/aim stone toss physics, pickup skill challenges,
 * and traditional Nondi game mechanics.
 */

window.addEventListener('load', () => {
  // Canvases & Contexts
  const bgCanvas = document.getElementById('bg-canvas');
  const bgCtx = bgCanvas.getContext('2d');
  const gameCanvas = document.getElementById('game-canvas');
  const ctx = gameCanvas.getContext('2d');

  // UI Elements
  const startScreen = document.getElementById('start-screen');
  const startBtn = document.getElementById('start-btn');
  const hud = document.getElementById('hud');
  const scoreVal = document.getElementById('score-val');
  const levelVal = document.getElementById('level-val');
  const foulsContainer = document.getElementById('fouls-container');
  const balanceBar = document.getElementById('balance-bar');
  const balancePercent = document.getElementById('balance-percent');
  const blessingsBar = document.getElementById('blessings-bar');
  const audioToggleBtn = document.getElementById('audio-toggle-btn');
  const audioIcon = document.getElementById('audio-icon');

  // Touch Action Buttons
  const btnToss = document.getElementById('btn-action-toss');
  const btnHop = document.getElementById('btn-action-hop');
  const btnDouble = document.getElementById('btn-action-double');
  const btnTurn = document.getElementById('btn-action-turn');
  const btnPickup = document.getElementById('btn-action-pickup');
  const btnExit = document.getElementById('btn-action-exit');

  // Modals & Overlays
  const npcModal = document.getElementById('npc-modal');
  const npcAvatarBox = document.getElementById('npc-avatar-box');
  const npcName = document.getElementById('npc-name');
  const npcRole = document.getElementById('npc-role');
  const npcDialogue = document.getElementById('npc-dialogue');
  const npcBlessingText = document.getElementById('npc-blessing-text');
  const npcModalClose = document.getElementById('npc-modal-close');
  const npcModalAccept = document.getElementById('npc-modal-accept');

  const guideModal = document.getElementById('guide-modal');
  const guideDismissBtn = document.getElementById('guide-dismiss-btn');

  const roundCompleteScreen = document.getElementById('round-complete-screen');
  const roundCompleteMsg = document.getElementById('round-complete-msg');
  const roundPointsVal = document.getElementById('round-points-val');
  const nextCellVal = document.getElementById('next-cell-val');
  const nextRoundBtn = document.getElementById('next-round-btn');

  const gameOverScreen = document.getElementById('game-over-screen');
  const gameOverReason = document.getElementById('game-over-reason');
  const finalScore = document.getElementById('final-score');
  const finalRounds = document.getElementById('final-rounds');
  const finalOutFouls = document.getElementById('final-out-fouls');
  const finalLineFouls = document.getElementById('final-line-fouls');
  const finalHops = document.getElementById('final-hops');
  const restartBtn = document.getElementById('restart-btn');

  const toastBanner = document.getElementById('toast-banner');
  const toastText = document.getElementById('toast-text');

  // Banners & Pickup Modal
  const outBanner = document.getElementById('out-banner');
  const foulBanner = document.getElementById('foul-banner');
  const foulBannerSub = document.getElementById('foul-banner-sub');

  const pickupModal = document.getElementById('pickup-modal');
  const pickupSweetSpot = document.getElementById('pickup-sweet-spot');
  const pickupSliderPointer = document.getElementById('pickup-slider-pointer');
  const pickupObstacleMarker = document.getElementById('pickup-obstacle-marker');
  const pickupGrabBtn = document.getElementById('pickup-grab-btn');

  // Resize canvas handler
  let width = 500;
  let height = 850;

  function resizeCanvases() {
    const container = document.getElementById('game-container');
    width = container.clientWidth;
    height = container.clientHeight;
    bgCanvas.width = width;
    bgCanvas.height = height;
    gameCanvas.width = width;
    gameCanvas.height = height;
  }
  resizeCanvases();
  window.addEventListener('resize', resizeCanvases);

  // ==========================================
  // 1. PROCEDURAL WEB AUDIO ENGINE
  // ==========================================
  let audioCtx = null;
  let isMuted = false;
  let isBgmPlaying = false;

  function initAudio() {
    if (!audioCtx) {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (AudioContextClass) {
        audioCtx = new AudioContextClass();
      }
    }
    if (audioCtx && audioCtx.state === 'suspended') {
      audioCtx.resume();
    }
    if (!isBgmPlaying && audioCtx && !isMuted) {
      startBackgroundMusic();
    }
  }

  function startBackgroundMusic() {
    if (!audioCtx || isBgmPlaying || isMuted) return;
    isBgmPlaying = true;
    scheduleBgmLoop();
  }

  function scheduleBgmLoop() {
    if (!isBgmPlaying || isMuted || !audioCtx) return;

    // Pentatonic scale for warm Indian folk ambient drone (Sa Ri Ga Pa Dha -> C4, D4, E4, G4, A4)
    const scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25];
    const now = audioCtx.currentTime;

    // 1. Drone / Tanpura warm chord synth
    const droneOsc = audioCtx.createOscillator();
    const droneGain = audioCtx.createGain();
    droneOsc.type = 'triangle';
    droneOsc.frequency.setValueAtTime(130.81, now); // C3 fundamental drone
    droneGain.gain.setValueAtTime(0.04, now);
    droneGain.gain.linearRampToValueAtTime(0.06, now + 2);
    droneGain.gain.linearRampToValueAtTime(0.04, now + 4);
    droneOsc.connect(droneGain);
    droneGain.connect(audioCtx.destination);
    droneOsc.start(now);
    droneOsc.stop(now + 4);

    // 2. Rhythmic Thavil / Mridangam soft thud
    for (let i = 0; i < 4; i++) {
      const beatTime = now + i * 1.0;
      const kickOsc = audioCtx.createOscillator();
      const kickGain = audioCtx.createGain();
      kickOsc.type = 'sine';
      kickOsc.frequency.setValueAtTime(110, beatTime);
      kickOsc.frequency.exponentialRampToValueAtTime(45, beatTime + 0.15);
      kickGain.gain.setValueAtTime(0.08, beatTime);
      kickGain.gain.exponentialRampToValueAtTime(0.001, beatTime + 0.15);
      kickOsc.connect(kickGain);
      kickGain.connect(audioCtx.destination);
      kickOsc.start(beatTime);
      kickOsc.stop(beatTime + 0.15);
    }

    // 3. Nadaswaram / Flute melodic phrase notes
    const noteSequence = [
      scale[0], scale[2], scale[3], scale[4],
      scale[3], scale[2], scale[1], scale[0]
    ];
    noteSequence.forEach((freq, idx) => {
      const noteTime = now + idx * 0.5;
      const noteOsc = audioCtx.createOscillator();
      const noteGain = audioCtx.createGain();
      noteOsc.type = 'sine';
      noteOsc.frequency.setValueAtTime(freq, noteTime);
      noteOsc.frequency.linearRampToValueAtTime(freq * 1.02, noteTime + 0.2);
      noteGain.gain.setValueAtTime(0.001, noteTime);
      noteGain.gain.linearRampToValueAtTime(0.035, noteTime + 0.05);
      noteGain.gain.exponentialRampToValueAtTime(0.001, noteTime + 0.45);

      noteOsc.connect(noteGain);
      noteGain.connect(audioCtx.destination);
      noteOsc.start(noteTime);
      noteOsc.stop(noteTime + 0.45);
    });

    setTimeout(scheduleBgmLoop, 4000);
  }

  function playChalkHopSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(160, now);
    osc.frequency.exponentialRampToValueAtTime(60, now + 0.08);
    gain.gain.setValueAtTime(0.15, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + 0.08);
  }

  function playWhooshSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(260, now);
    osc.frequency.exponentialRampToValueAtTime(550, now + 0.15);
    osc.frequency.exponentialRampToValueAtTime(160, now + 0.35);
    gain.gain.setValueAtTime(0.01, now);
    gain.gain.linearRampToValueAtTime(0.09, now + 0.15);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.35);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + 0.35);
  }

  function playCleanLandingSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    [659.25, 830.61].forEach((freq) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(0.08, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.4);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.4);
    });
  }

  function playOutSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(180, now);
    osc.frequency.exponentialRampToValueAtTime(35, now + 0.5);
    gain.gain.setValueAtTime(0.2, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.5);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + 0.5);
  }

  function playStoneNotCleanSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(220, now);
    osc.frequency.setValueAtTime(130, now + 0.1);
    gain.gain.setValueAtTime(0.12, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.35);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start(now);
    osc.stop(now + 0.35);
  }

  function playPickupSuccessSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    [523.25, 659.25, 783.99, 1046.50].forEach((f, i) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(f, now + i * 0.06);
      gain.gain.setValueAtTime(0.08, now + i * 0.06);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.06 + 0.2);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + i * 0.06);
      osc.stop(now + i * 0.06 + 0.2);
    });
  }

  function playPickupFailSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    [180, 120].forEach((f, i) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(f, now + i * 0.12);
      gain.gain.setValueAtTime(0.12, now + i * 0.12);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.12 + 0.15);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + i * 0.12);
      osc.stop(now + i * 0.12 + 0.15);
    });
  }

  function playTempleBellSound() {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;
    [440, 880, 1320, 1760].forEach((freq, idx) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now);
      const initialGain = 0.1 / (idx + 1);
      gain.gain.setValueAtTime(initialGain, now);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 1.8);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 1.8);
    });
  }

  function playNPCSound(type) {
    if (!audioCtx || isMuted) return;
    const now = audioCtx.currentTime;

    if (type === 'paatti') {
      [523.25, 659.25].forEach((f, i) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(f, now + i * 0.1);
        gain.gain.setValueAtTime(0.08, now + i * 0.1);
        gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.1 + 0.4);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now + i * 0.1);
        osc.stop(now + i * 0.1 + 0.4);
      });
    } else if (type === 'anbu') {
      for (let i = 0; i < 4; i++) {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(1800 + i * 400, now + i * 0.05);
        gain.gain.setValueAtTime(0.06, now + i * 0.05);
        gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.05 + 0.1);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now + i * 0.05);
        osc.stop(now + i * 0.05 + 0.1);
      }
    } else if (type === 'isai') {
      const freqs = [392, 440, 523.25, 587.33];
      freqs.forEach((f, i) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(f, now + i * 0.12);
        gain.gain.setValueAtTime(0.04, now + i * 0.12);
        gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.12 + 0.25);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(now + i * 0.12);
        osc.stop(now + i * 0.12 + 0.25);
      });
    } else if (type === 'malar') {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(1046.50, now);
      gain.gain.setValueAtTime(0.12, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.6);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.6);
    }
  }

  audioToggleBtn.addEventListener('click', () => {
    isMuted = !isMuted;
    audioIcon.textContent = isMuted ? '🔇' : '🔊';
    if (isMuted) {
      isBgmPlaying = false;
    } else {
      initAudio();
    }
  });

  // ==========================================
  // 2. GAME STATE & MECHANICS
  // ==========================================
  const STATES = {
    START_SCREEN: 'START_SCREEN',
    TOSS_STONE: 'TOSS_STONE',
    STONE_FLYING: 'STONE_FLYING',
    HOPPING_FORWARD: 'HOPPING_FORWARD',
    TURN_AT_SAFE_ZONE: 'TURN_AT_SAFE_ZONE',
    HOPPING_BACKWARD: 'HOPPING_BACKWARD',
    PICKUP_STONE: 'PICKUP_STONE',
    PICKUP_CHALLENGE: 'PICKUP_CHALLENGE',
    EXIT_GRID: 'EXIT_GRID',
    ROUND_COMPLETE: 'ROUND_COMPLETE',
    GAME_OVER: 'GAME_OVER'
  };

  let gameState = STATES.START_SCREEN;
  let score = 0;
  let roundLevel = 1; // Target box 1 to 8
  let outFouls = 0;
  let lineFouls = 0;
  const MAX_FOULS = 3;
  let balance = 100;
  let totalHops = 0;
  let firstTimeGuideShown = false;

  // Active Blessings
  let activeBlessings = {
    foulShield: false,        // From Paatti
    scoreMultiplier: 1.0,     // From Anbu
    multiplierTimer: 0,
    luckyStone: false,        // From Isai
    aimAssist: false          // From Malar
  };

  // Toss State (Aim & Power)
  let tossState = {
    aimAngle: 0,              // Radians offset (-0.45 to +0.45)
    aimSpeed: 1.1,
    aimDir: 1,
    power: 0,                 // 0 to 100%
    isCharging: false,
    chargeSpeed: 100,         // % per sec
    chargeDir: 1
  };

  // Pickup Skill Challenge State
  let pickupChallenge = {
    pointerPos: 0,            // 0 to 100%
    pointerSpeed: 70,
    pointerDir: 1,
    sweetSpotLeft: 35,
    sweetSpotWidth: 25,
    obstaclePos: 65,
    obstacleSpeed: 50,
    obstacleDir: -1,
    obstacleIcon: '🐓',
    active: false
  };

  // Hopscotch Grid Layout Definition (Boxes 1 to 8)
  const GRID_CELLS = [
    { id: 1, type: 'single', row: 0, col: 'center', label: '1' },
    { id: 2, type: 'single', row: 1, col: 'center', label: '2' },
    { id: 3, type: 'double', row: 2, col: 'left',   label: '3' },
    { id: 4, type: 'double', row: 2, col: 'right',  label: '4' },
    { id: 5, type: 'single', row: 3, col: 'center', label: '5' },
    { id: 6, type: 'double', row: 4, col: 'left',   label: '6' },
    { id: 7, type: 'double', row: 4, col: 'right',  label: '7' },
    { id: 8, type: 'safe',   row: 5, col: 'center', label: '8 (SAFE)' }
  ];

  // Player position & state
  let playerPos = {
    currentCellIndex: -1, // -1 means behind Box 1
    facingForward: true,
    isHoppingAnim: 0,
    isDoubleFeet: false,
    hasPickedStone: false,
    x: 0,
    y: 0
  };

  // Stone pebble (*Kattakoi*)
  let stonePos = {
    targetCellId: 1,
    currentCellId: null, // null until cleanly tossed
    x: 0,
    y: 0,
    startX: 0,
    startY: 0,
    targetX: 0,
    targetY: 0,
    arcZ: 0,
    isTossingAnim: false,
    tossProgress: 0
  };

  // Particles Array
  let particles = [];

  function addChalkDust(x, y) {
    for (let i = 0; i < 8; i++) {
      particles.push({
        x: x,
        y: y,
        vx: (Math.random() - 0.5) * 3,
        vy: (Math.random() - 0.5) * 3 - 1,
        radius: Math.random() * 3 + 1.5,
        alpha: 1.0,
        color: 'rgba(250, 249, 246, '
      });
    }
  }

  function addSparkles(x, y, colorStr = 'rgba(255, 215, 0, ') {
    for (let i = 0; i < 12; i++) {
      particles.push({
        x: x,
        y: y,
        vx: (Math.random() - 0.5) * 4,
        vy: (Math.random() - 0.5) * 4,
        radius: Math.random() * 3 + 1,
        alpha: 1.0,
        color: colorStr
      });
    }
  }

  function updateParticles() {
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.x += p.vx;
      p.y += p.vy;
      p.alpha -= 0.025;
      if (p.alpha <= 0) {
        particles.splice(i, 1);
      }
    }
  }

  function drawParticles() {
    particles.forEach(p => {
      ctx.fillStyle = p.color + p.alpha + ')';
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fill();
    });
  }

  // ==========================================
  // 3. INTERACTIVE VILLAGE NPCS
  // ==========================================
  const npcs = [
    {
      id: 'paatti',
      name: 'Paatti (Grandmother)',
      role: 'Courtyard Elder & Basket Weaver',
      avatar: '👵',
      x: 0.12,
      y: 0.70,
      radius: 30,
      cooldown: 0,
      dialogue: ' Vanakkam child! Slow and steady steps win the game. Take my blessing of steady balance!',
      blessingText: '+30 Balance Restored & Foul Shield Active for 1 Round!',
      applyBlessing: () => {
        balance = Math.min(100, balance + 30);
        activeBlessings.foulShield = true;
        updateBlessingsUI();
      }
    },
    {
      id: 'anbu',
      name: 'Anbu (Village Boy)',
      role: 'Top Spinner (*Pambaram*)',
      avatar: '🧒',
      x: 0.88,
      y: 0.72,
      radius: 28,
      cooldown: 0,
      dialogue: ' Look at my top spinning! Hop with rhythm and speed to score high multiplier points!',
      blessingText: '1.5x Score Multiplier Active for 40 Seconds!',
      applyBlessing: () => {
        activeBlessings.scoreMultiplier = 1.5;
        activeBlessings.multiplierTimer = 40;
        updateBlessingsUI();
      }
    },
    {
      id: 'isai',
      name: 'Isai (Nadaswaram Musician)',
      role: 'Folk Musician',
      avatar: '🎺',
      x: 0.14,
      y: 0.38,
      radius: 28,
      cooldown: 0,
      dialogue: ' The sweet tune of the nadaswaram guides your steps. Here is a Lucky Stone (*Kattakoi*)!',
      blessingText: 'Lucky Stone Received! Forgives 1 Foul!',
      applyBlessing: () => {
        activeBlessings.luckyStone = true;
        updateBlessingsUI();
      }
    },
    {
      id: 'malar',
      name: 'Malar (Garland Vendor)',
      role: 'Jasmine & Flower Seller',
      avatar: '🌸',
      x: 0.86,
      y: 0.36,
      radius: 28,
      cooldown: 0,
      dialogue: ' Fresh jasmine blossoms for good fortune! Here is Aim Assist to guide your stone toss.',
      blessingText: 'Aim Assist Active! Shows trajectory line & slows aim speed.',
      applyBlessing: () => {
        activeBlessings.aimAssist = true;
        updateBlessingsUI();
      }
    }
  ];

  function triggerNPC(npc) {
    if (npc.cooldown > 0) {
      showToast(`${npc.name} is resting! Ready in ${Math.ceil(npc.cooldown)}s`);
      return;
    }

    initAudio();
    playNPCSound(npc.id);

    npc.applyBlessing();
    npc.cooldown = 30;

    npcAvatarBox.textContent = npc.avatar;
    npcName.textContent = npc.name;
    npcRole.textContent = npc.role;
    npcDialogue.textContent = npc.dialogue;
    npcBlessingText.textContent = npc.blessingText;

    npcModal.classList.remove('hidden');

    const npcCanvasX = npc.x * width;
    const npcCanvasY = npc.y * height;
    addSparkles(npcCanvasX, npcCanvasY, 'rgba(255, 215, 0, ');
  }

  function updateNPCCooldowns(dt) {
    npcs.forEach(npc => {
      if (npc.cooldown > 0) {
        npc.cooldown = Math.max(0, npc.cooldown - dt);
      }
    });

    if (activeBlessings.multiplierTimer > 0) {
      activeBlessings.multiplierTimer -= dt;
      if (activeBlessings.multiplierTimer <= 0) {
        activeBlessings.scoreMultiplier = 1.0;
        updateBlessingsUI();
        showToast('Score Multiplier expired.');
      }
    }
  }

  npcModalClose.addEventListener('click', () => npcModal.classList.add('hidden'));
  npcModalAccept.addEventListener('click', () => npcModal.classList.add('hidden'));
  guideDismissBtn.addEventListener('click', () => guideModal.classList.add('hidden'));

  // ==========================================
  // 4. CANVAS RENDERING ENGINE
  // ==========================================
  let animTime = 0;

  function renderBackground() {
    bgCtx.clearRect(0, 0, width, height);

    // 1. Sky Gradient
    const skyGrad = bgCtx.createLinearGradient(0, 0, 0, height * 0.45);
    skyGrad.addColorStop(0, '#1E293B');
    skyGrad.addColorStop(0.5, '#475569');
    skyGrad.addColorStop(1, '#818CF8');
    bgCtx.fillStyle = skyGrad;
    bgCtx.fillRect(0, 0, width, height * 0.45);

    // Birds flying in sky
    bgCtx.strokeStyle = 'rgba(255, 255, 255, 0.4)';
    bgCtx.lineWidth = 1.5;
    for (let i = 0; i < 3; i++) {
      const bx = (width * 0.2 + animTime * 15 + i * 40) % (width + 60) - 30;
      const by = height * 0.08 + Math.sin(animTime * 2 + i) * 6;
      bgCtx.beginPath();
      bgCtx.arc(bx - 4, by, 4, Math.PI, 0);
      bgCtx.arc(bx + 4, by, 4, Math.PI, 0);
      bgCtx.stroke();
    }

    // 2. Western Ghats Mountain Silhouette Layers
    bgCtx.fillStyle = '#2D3748';
    bgCtx.beginPath();
    bgCtx.moveTo(0, height * 0.45);
    bgCtx.lineTo(0, height * 0.28);
    bgCtx.quadraticCurveTo(width * 0.25, height * 0.20, width * 0.5, height * 0.26);
    bgCtx.quadraticCurveTo(width * 0.75, height * 0.32, width, height * 0.22);
    bgCtx.lineTo(width, height * 0.45);
    bgCtx.closePath();
    bgCtx.fill();

    bgCtx.fillStyle = '#1A202C';
    bgCtx.beginPath();
    bgCtx.moveTo(0, height * 0.45);
    bgCtx.lineTo(0, height * 0.34);
    bgCtx.quadraticCurveTo(width * 0.35, height * 0.28, width * 0.65, height * 0.36);
    bgCtx.quadraticCurveTo(width * 0.85, height * 0.30, width, height * 0.35);
    bgCtx.lineTo(width, height * 0.45);
    bgCtx.closePath();
    bgCtx.fill();

    // 3. Stone Courtyard Floor
    const floorY = height * 0.22;
    const floorGrad = bgCtx.createLinearGradient(0, floorY, 0, height);
    floorGrad.addColorStop(0, '#3A322D');
    floorGrad.addColorStop(1, '#231D19');
    bgCtx.fillStyle = floorGrad;
    bgCtx.fillRect(0, floorY, width, height - floorY);

    // Stone Slab Lines
    bgCtx.strokeStyle = 'rgba(0, 0, 0, 0.3)';
    bgCtx.lineWidth = 2;
    const numRows = 12;
    for (let i = 0; i <= numRows; i++) {
      const y = floorY + (height - floorY) * (i / numRows);
      bgCtx.beginPath();
      bgCtx.moveTo(0, y);
      bgCtx.lineTo(width, y);
      bgCtx.stroke();
    }

    for (let r = 0; r < numRows; r++) {
      const y1 = floorY + (height - floorY) * (r / numRows);
      const y2 = floorY + (height - floorY) * ((r + 1) / numRows);
      const offset = (r % 2) * 50;
      for (let x = offset; x < width; x += 100) {
        bgCtx.beginPath();
        bgCtx.moveTo(x, y1);
        bgCtx.lineTo(x, y2);
        bgCtx.stroke();
      }
    }

    // 4. Large Banyan / Neem Tree on Left Side
    const treeBaseX = width * 0.08;
    const treeBaseY = height * 0.65;
    
    // Aerial Roots
    bgCtx.strokeStyle = '#3E2723';
    bgCtx.lineWidth = 3;
    for (let r = 0; r < 5; r++) {
      const rx = treeBaseX + r * 14;
      bgCtx.beginPath();
      bgCtx.moveTo(rx, height * 0.15);
      const swing = Math.sin(animTime * 1.5 + r) * 4;
      bgCtx.quadraticCurveTo(rx + swing, height * 0.4, rx, treeBaseY);
      bgCtx.stroke();
    }

    // Main Trunk
    bgCtx.fillStyle = '#271914';
    bgCtx.beginPath();
    bgCtx.moveTo(0, height * 0.15);
    bgCtx.quadraticCurveTo(width * 0.12, height * 0.35, treeBaseX, treeBaseY);
    bgCtx.lineTo(0, treeBaseY + 20);
    bgCtx.closePath();
    bgCtx.fill();

    // Leaf Canopy
    bgCtx.fillStyle = '#1B432C';
    bgCtx.beginPath();
    bgCtx.arc(width * 0.05, height * 0.18, 70, 0, Math.PI * 2);
    bgCtx.arc(width * 0.18, height * 0.14, 60, 0, Math.PI * 2);
    bgCtx.arc(width * 0.10, height * 0.08, 65, 0, Math.PI * 2);
    bgCtx.fill();

    // Dappled Leaf Shadows
    bgCtx.fillStyle = 'rgba(0, 0, 0, 0.15)';
    for (let s = 0; s < 6; s++) {
      const sx = width * 0.12 + (s % 3) * 30 + Math.sin(animTime + s) * 3;
      const sy = height * 0.5 + Math.floor(s / 3) * 40;
      bgCtx.beginPath();
      bgCtx.ellipse(sx, sy, 18, 10, 0, 0, Math.PI * 2);
      bgCtx.fill();
    }

    // Terracotta Pots Detail near tree
    bgCtx.fillStyle = '#A0522D';
    bgCtx.beginPath();
    bgCtx.ellipse(width * 0.18, height * 0.68, 12, 16, 0, 0, Math.PI * 2);
    bgCtx.fill();
    bgCtx.fillStyle = '#8B4513';
    bgCtx.fillRect(width * 0.18 - 10, height * 0.68 - 16, 20, 4);

    // 5. Entrance Kolam
    const kolamX = width * 0.5;
    const kolamY = height * 0.88;
    bgCtx.strokeStyle = 'rgba(250, 249, 246, 0.6)';
    bgCtx.lineWidth = 2;
    bgCtx.beginPath();
    bgCtx.arc(kolamX, kolamY, 24, 0, Math.PI * 2);
    bgCtx.stroke();

    for (let k = 0; k < 6; k++) {
      const angle = (k / 6) * Math.PI * 2;
      const kx = kolamX + Math.cos(angle) * 24;
      const ky = kolamY + Math.sin(angle) * 24;
      bgCtx.beginPath();
      bgCtx.arc(kx, ky, 10, 0, Math.PI * 2);
      bgCtx.stroke();
    }

    // 6. Hanging Mango Leaf Toranam
    const toranamY = 48;
    bgCtx.strokeStyle = '#15501B';
    bgCtx.lineWidth = 3;
    bgCtx.beginPath();
    bgCtx.moveTo(0, toranamY);
    bgCtx.quadraticCurveTo(width * 0.5, toranamY + 10, width, toranamY);
    bgCtx.stroke();

    const leafCount = 14;
    for (let l = 0; l <= leafCount; l++) {
      const lx = (l / leafCount) * width;
      const ly = toranamY + Math.sin((l / leafCount) * Math.PI) * 10;
      const sway = Math.sin(animTime * 2 + l) * 3;

      bgCtx.fillStyle = '#2E7D32';
      bgCtx.beginPath();
      bgCtx.moveTo(lx, ly);
      bgCtx.quadraticCurveTo(lx - 6 + sway, ly + 18, lx, ly + 26);
      bgCtx.quadraticCurveTo(lx + 6 + sway, ly + 18, lx, ly);
      bgCtx.fill();
    }

    // 7. Oil Lamps (Kuthu Vilakku)
    const lampPositions = [
      { x: width * 0.05, y: height * 0.42 },
      { x: width * 0.95, y: height * 0.42 }
    ];

    lampPositions.forEach(lamp => {
      bgCtx.fillStyle = '#D4AF37';
      bgCtx.fillRect(lamp.x - 4, lamp.y, 8, 30);
      bgCtx.beginPath();
      bgCtx.arc(lamp.x, lamp.y, 10, 0, Math.PI);
      bgCtx.fill();

      const flicker = Math.sin(animTime * 10 + lamp.x) * 2;
      const flameGrad = bgCtx.createRadialGradient(lamp.x, lamp.y - 8, 2, lamp.x, lamp.y - 8, 25);
      flameGrad.addColorStop(0, 'rgba(255, 235, 59, 0.9)');
      flameGrad.addColorStop(0.4, 'rgba(255, 152, 0, 0.6)');
      flameGrad.addColorStop(1, 'rgba(255, 87, 34, 0)');

      bgCtx.fillStyle = flameGrad;
      bgCtx.beginPath();
      bgCtx.arc(lamp.x, lamp.y - 8, 25 + flicker, 0, Math.PI * 2);
      bgCtx.fill();

      bgCtx.fillStyle = '#FFF';
      bgCtx.beginPath();
      bgCtx.ellipse(lamp.x, lamp.y - 6, 3, 6 + flicker * 0.5, 0, 0, Math.PI * 2);
      bgCtx.fill();
    });
  }

  function getCellRect(cellId) {
    const gridTop = height * 0.22;
    const gridBottom = height * 0.82;
    const gridHeight = gridBottom - gridTop;
    const rowHeight = gridHeight / 6;
    const cellWidth = width * 0.32;
    const centerX = width * 0.5;

    const cell = GRID_CELLS.find(c => c.id === cellId);
    if (!cell) return { x: centerX, y: gridBottom + 30, w: cellWidth, h: rowHeight };

    const visualRow = 5 - cell.row;
    const y = gridTop + visualRow * rowHeight;

    let x = centerX - cellWidth * 0.5;
    let w = cellWidth;

    if (cell.type === 'double') {
      if (cell.col === 'left') {
        x = centerX - cellWidth - 4;
      } else {
        x = centerX + 4;
      }
    } else if (cell.type === 'safe') {
      w = cellWidth * 1.8;
      x = centerX - w * 0.5;
    }

    return { x, y, w, h: rowHeight, cell };
  }

  function renderGameLayer() {
    ctx.clearRect(0, 0, width, height);

    // 1. Hopscotch Grid Lines
    GRID_CELLS.forEach(cell => {
      const rect = getCellRect(cell.id);

      // Kavi ochre shadow line
      ctx.strokeStyle = 'rgba(178, 59, 35, 0.8)';
      ctx.lineWidth = 6;
      if (cell.type === 'safe') {
        ctx.beginPath();
        ctx.arc(rect.x + rect.w * 0.5, rect.y + rect.h, rect.w * 0.5, Math.PI, 0);
        ctx.stroke();
      } else {
        ctx.strokeRect(rect.x - 1, rect.y - 1, rect.w + 2, rect.h + 2);
      }

      // White Chalk Main Line
      ctx.strokeStyle = 'rgba(250, 249, 246, 0.95)';
      ctx.lineWidth = 3.5;
      ctx.setLineDash([12, 3]);

      if (cell.type === 'safe') {
        ctx.beginPath();
        ctx.arc(rect.x + rect.w * 0.5, rect.y + rect.h, rect.w * 0.5, Math.PI, 0);
        ctx.stroke();
      } else {
        ctx.strokeRect(rect.x, rect.y, rect.w, rect.h);
      }
      ctx.setLineDash([]);

      // Target Cell Highlighting during Toss Phase
      if (cell.id === roundLevel && gameState === STATES.TOSS_STONE) {
        ctx.fillStyle = 'rgba(255, 215, 0, 0.2)';
        ctx.fillRect(rect.x, rect.y, rect.w, rect.h);

        ctx.strokeStyle = 'rgba(255, 215, 0, 0.85)';
        ctx.lineWidth = 2.5;
        ctx.strokeRect(rect.x + 3, rect.y + 3, rect.w - 6, rect.h - 6);
      }

      // Box Number Label
      ctx.font = '22px "Yatra One", cursive';
      ctx.fillStyle = 'rgba(250, 249, 246, 0.85)';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(cell.label, rect.x + rect.w * 0.5, rect.y + rect.h * 0.5);
    });

    // 2. Interactive NPCs Around Courtyard
    npcs.forEach(npc => {
      const nx = npc.x * width;
      const ny = npc.y * height;

      if (npc.cooldown <= 0) {
        const pulse = Math.sin(animTime * 4 + nx) * 3;
        ctx.fillStyle = 'rgba(255, 215, 0, 0.2)';
        ctx.beginPath();
        ctx.arc(nx, ny, npc.radius + 6 + pulse, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
      ctx.beginPath();
      ctx.ellipse(nx, ny + npc.radius * 0.8, npc.radius * 0.8, 8, 0, 0, Math.PI * 2);
      ctx.fill();

      ctx.font = `${npc.radius * 1.3}px sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(npc.avatar, nx, ny);

      if (npc.cooldown > 0) {
        ctx.fillStyle = 'rgba(0, 0, 0, 0.6)';
        ctx.beginPath();
        ctx.arc(nx, ny, npc.radius, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = '12px "Outfit", sans-serif';
        ctx.fillStyle = '#FFF';
        ctx.fillText(`${Math.ceil(npc.cooldown)}s`, nx, ny);
      }
    });

    // 3. Toss Aim & Power Overlay (When preparing toss)
    if (gameState === STATES.TOSS_STONE) {
      const startX = width * 0.5;
      const startY = height * 0.88;

      // Swinging Aim Direction Line
      const maxDist = height * 0.65;
      const currentPowerDist = (tossState.power / 100) * maxDist;
      const aimVectorX = Math.sin(tossState.aimAngle);
      const aimVectorY = -Math.cos(tossState.aimAngle);

      const targetX = startX + aimVectorX * currentPowerDist;
      const targetY = startY + aimVectorY * currentPowerDist;

      // Trajectory Guide Line
      ctx.strokeStyle = activeBlessings.aimAssist ? 'rgba(255, 215, 0, 0.9)' : 'rgba(255, 255, 255, 0.6)';
      ctx.lineWidth = activeBlessings.aimAssist ? 3 : 2;
      ctx.setLineDash([8, 4]);
      ctx.beginPath();
      ctx.moveTo(startX, startY);
      ctx.lineTo(startX + aimVectorX * (currentPowerDist + 40), startY + aimVectorY * (currentPowerDist + 40));
      ctx.stroke();
      ctx.setLineDash([]);

      // Predicted Landing Crosshair
      ctx.strokeStyle = 'rgba(255, 215, 0, 0.9)';
      ctx.beginPath();
      ctx.arc(targetX, targetY, 14, 0, Math.PI * 2);
      ctx.stroke();

      // Power Gauge Bar at bottom
      const barW = 180;
      const barH = 14;
      const barX = startX - barW * 0.5;
      const barY = startY + 36;

      ctx.fillStyle = 'rgba(0, 0, 0, 0.7)';
      ctx.fillRect(barX - 2, barY - 2, barW + 4, barH + 4);
      ctx.strokeStyle = 'var(--gopuram-gold)';
      ctx.lineWidth = 1.5;
      ctx.strokeRect(barX, barY, barW, barH);

      const fillW = (tossState.power / 100) * barW;
      const powerGrad = ctx.createLinearGradient(barX, 0, barX + barW, 0);
      powerGrad.addColorStop(0, '#2A9D8F');
      powerGrad.addColorStop(0.6, '#FF9900');
      powerGrad.addColorStop(1, '#E63946');

      ctx.fillStyle = powerGrad;
      ctx.fillRect(barX, barY, fillW, barH);

      ctx.font = '11px "Outfit", sans-serif';
      ctx.fillStyle = '#FFF';
      ctx.textAlign = 'center';
      ctx.fillText(`POWER: ${Math.round(tossState.power)}% (HOLD & RELEASE)`, startX, barY - 6);
    }

    // 4. Draw Stone Pebble (*Kattakoi*)
    if (stonePos.currentCellId !== null || stonePos.isTossingAnim) {
      let sx = stonePos.x;
      let sy = stonePos.y - (stonePos.arcZ || 0);

      if (stonePos.currentCellId !== null && !stonePos.isTossingAnim) {
        const stoneRect = getCellRect(stonePos.currentCellId);
        sx = stoneRect.x + stoneRect.w * 0.5;
        sy = stoneRect.y + stoneRect.h * 0.5;
      }

      // Pebble Shadow
      ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
      ctx.beginPath();
      ctx.ellipse(sx + 2, stonePos.y + 4, 10, 5, 0, 0, Math.PI * 2);
      ctx.fill();

      // Flat Pebble Graphic
      const stoneGrad = ctx.createRadialGradient(sx - 2, sy - 2, 1, sx, sy, 10);
      stoneGrad.addColorStop(0, '#E0E0E0');
      stoneGrad.addColorStop(0.7, '#9E9E9E');
      stoneGrad.addColorStop(1, '#616161');

      ctx.fillStyle = stoneGrad;
      ctx.beginPath();
      ctx.arc(sx, sy, 9, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = '#424242';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }

    // 5. Draw Player Character Sprite
    let px = playerPos.x;
    let py = playerPos.y;

    if (playerPos.currentCellIndex === -1) {
      px = width * 0.5;
      py = height * 0.88;
    } else {
      const cell = GRID_CELLS[playerPos.currentCellIndex];
      const pRect = getCellRect(cell.id);
      px = pRect.x + pRect.w * 0.5;
      py = pRect.y + pRect.h * 0.5;
    }

    playerPos.x += (px - playerPos.x) * 0.25;
    playerPos.y += (py - playerPos.y) * 0.25;

    const drawX = playerPos.x;
    const drawY = playerPos.y;

    ctx.fillStyle = 'rgba(0, 0, 0, 0.4)';
    ctx.beginPath();
    ctx.ellipse(drawX, drawY + 16, 16, 7, 0, 0, Math.PI * 2);
    ctx.fill();

    const hopYOffset = Math.sin(playerPos.isHoppingAnim * Math.PI) * 18;
    playerPos.isHoppingAnim = Math.max(0, playerPos.isHoppingAnim - 0.08);

    const charY = drawY - hopYOffset;

    ctx.font = '36px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';

    if (gameState === STATES.PICKUP_STONE || gameState === STATES.PICKUP_CHALLENGE) {
      ctx.fillText('🧘', drawX, charY);
    } else if (playerPos.isDoubleFeet) {
      ctx.fillText('🧍', drawX, charY);
    } else {
      ctx.fillText('🏃', drawX, charY);
    }

    // 6. Draw Particles
    drawParticles();
  }

  // ==========================================
  // 5. GAME ACTIONS & MECHANICS CONTROLLER
  // ==========================================

  function updateHUD() {
    scoreVal.textContent = Math.floor(score);
    levelVal.textContent = `${roundLevel} / 8`;

    balanceBar.style.width = `${Math.max(0, balance)}%`;
    balancePercent.textContent = `${Math.max(0, Math.round(balance))}%`;

    if (balance < 30) {
      balanceBar.style.background = 'var(--foul-red)';
    } else {
      balanceBar.style.background = 'linear-gradient(90deg, var(--marigold) 0%, var(--temple-gold) 100%)';
    }

    foulsContainer.innerHTML = '';
    const totalFouls = outFouls + lineFouls;
    for (let f = 0; f < MAX_FOULS; f++) {
      const dot = document.createElement('span');
      dot.className = 'foul-dot';
      if (f < totalFouls) {
        dot.classList.add('foul-used');
      } else if (f === totalFouls && activeBlessings.luckyStone) {
        dot.classList.add('lucky-shield');
      }
      foulsContainer.appendChild(dot);
    }

    updateActionButtons();
  }

  function updateBlessingsUI() {
    blessingsBar.innerHTML = '';
    if (activeBlessings.foulShield) {
      const chip = document.createElement('div');
      chip.className = 'blessing-chip';
      chip.innerHTML = '🛡️ Foul Shield Active';
      blessingsBar.appendChild(chip);
    }
    if (activeBlessings.scoreMultiplier > 1.0) {
      const chip = document.createElement('div');
      chip.className = 'blessing-chip';
      chip.innerHTML = `⚡ ${activeBlessings.scoreMultiplier}x Score (${Math.ceil(activeBlessings.multiplierTimer)}s)`;
      blessingsBar.appendChild(chip);
    }
    if (activeBlessings.luckyStone) {
      const chip = document.createElement('div');
      chip.className = 'blessing-chip';
      chip.innerHTML = '🪨 Lucky Stone Shield';
      blessingsBar.appendChild(chip);
    }
    if (activeBlessings.aimAssist) {
      const chip = document.createElement('div');
      chip.className = 'blessing-chip';
      chip.innerHTML = '🎯 Aim Assist Active';
      blessingsBar.appendChild(chip);
    }
    updateHUD();
  }

  function updateActionButtons() {
    btnToss.classList.add('hidden');
    btnHop.classList.add('hidden');
    btnDouble.classList.add('hidden');
    btnTurn.classList.add('hidden');
    btnPickup.classList.add('hidden');
    btnExit.classList.add('hidden');

    if (gameState === STATES.TOSS_STONE) {
      btnToss.classList.remove('hidden');
    } else if (gameState === STATES.HOPPING_FORWARD || gameState === STATES.HOPPING_BACKWARD) {
      const nextIdx = getNextTargetCellIndex();
      if (nextIdx !== null) {
        const cell = GRID_CELLS[nextIdx];
        if (cell.type === 'double') {
          btnDouble.classList.remove('hidden');
        } else {
          btnHop.classList.remove('hidden');
        }
      }
    } else if (gameState === STATES.TURN_AT_SAFE_ZONE) {
      btnTurn.classList.remove('hidden');
    } else if (gameState === STATES.PICKUP_STONE) {
      btnPickup.classList.remove('hidden');
    } else if (gameState === STATES.EXIT_GRID) {
      btnExit.classList.remove('hidden');
    }
  }

  function showToast(msg) {
    toastText.textContent = msg;
    toastBanner.classList.remove('hidden');
    setTimeout(() => {
      toastBanner.classList.add('hidden');
    }, 2400);
  }

  function triggerOutFoul(reason) {
    if (activeBlessings.foulShield) {
      activeBlessings.foulShield = false;
      showToast('🛡️ Foul Shield absorbed the OUT foul!');
      updateBlessingsUI();
      resetRoundState();
      return;
    }
    if (activeBlessings.luckyStone) {
      activeBlessings.luckyStone = false;
      showToast('🪨 Lucky Stone saved you from OUT foul!');
      updateBlessingsUI();
      resetRoundState();
      return;
    }

    outFouls++;
    balance = Math.max(0, balance - 30);
    playOutSound();

    outBanner.classList.remove('hidden');
    setTimeout(() => outBanner.classList.add('hidden'), 2000);

    updateHUD();

    if (outFouls + lineFouls >= MAX_FOULS || balance <= 0) {
      endGame(`OUT! ${reason}`);
    } else {
      resetRoundState();
    }
  }

  function triggerLineFoul(reason) {
    if (activeBlessings.foulShield) {
      activeBlessings.foulShield = false;
      showToast('🛡️ Foul Shield absorbed the foul!');
      updateBlessingsUI();
      if (gameState === STATES.PICKUP_CHALLENGE) {
        resetPlayerToStartForRehop();
      } else {
        resetRoundState();
      }
      return;
    }
    if (activeBlessings.luckyStone) {
      activeBlessings.luckyStone = false;
      showToast('🪨 Lucky Stone saved you from foul!');
      updateBlessingsUI();
      if (gameState === STATES.PICKUP_CHALLENGE) {
        resetPlayerToStartForRehop();
      } else {
        resetRoundState();
      }
      return;
    }

    lineFouls++;
    balance = Math.max(0, balance - 30);
    playStoneNotCleanSound();

    foulBannerSub.textContent = reason;
    foulBanner.classList.remove('hidden');
    setTimeout(() => foulBanner.classList.add('hidden'), 2000);

    updateHUD();

    if (outFouls + lineFouls >= MAX_FOULS || balance <= 0) {
      endGame(`FOUL! ${reason}`);
    } else {
      if (gameState === STATES.PICKUP_CHALLENGE) {
        resetPlayerToStartForRehop();
      } else {
        resetRoundState();
      }
    }
  }

  function resetPlayerToStartForRehop() {
    playerPos.currentCellIndex = -1;
    playerPos.facingForward = true;
    playerPos.hasPickedStone = false;
    gameState = STATES.HOPPING_FORWARD;
    updateHUD();
  }

  function getNextTargetCellIndex() {
    let currIdx = playerPos.currentCellIndex;

    if (gameState === STATES.HOPPING_FORWARD) {
      let nextIdx = currIdx + 1;
      if (nextIdx >= GRID_CELLS.length) return null;

      if (GRID_CELLS[nextIdx].id === stonePos.currentCellId) {
        nextIdx++;
      }
      return nextIdx < GRID_CELLS.length ? nextIdx : null;
    } else if (gameState === STATES.HOPPING_BACKWARD) {
      let prevIdx = currIdx - 1;
      if (prevIdx < 0) return null;

      if (GRID_CELLS[prevIdx].id === stonePos.currentCellId) {
        prevIdx--;
      }
      return prevIdx >= 0 ? prevIdx : null;
    }
    return null;
  }

  // --- TOSS EXECUTION & PHYSICS ---

  function startTossCharging() {
    if (gameState !== STATES.TOSS_STONE) return;
    initAudio();
    tossState.isCharging = true;
    tossState.power = 0;
    tossState.chargeDir = 1;
  }

  function launchStoneToss() {
    if (gameState !== STATES.TOSS_STONE || !tossState.isCharging) return;
    tossState.isCharging = false;
    initAudio();
    playWhooshSound();

    gameState = STATES.STONE_FLYING;
    stonePos.isTossingAnim = true;
    stonePos.tossProgress = 0;

    stonePos.startX = width * 0.5;
    stonePos.startY = height * 0.88;

    const maxDist = height * 0.65;
    const throwDist = (tossState.power / 100) * maxDist;

    stonePos.targetX = stonePos.startX + Math.sin(tossState.aimAngle) * throwDist;
    stonePos.targetY = stonePos.startY - Math.cos(tossState.aimAngle) * throwDist;

    if (activeBlessings.aimAssist) {
      activeBlessings.aimAssist = false;
      updateBlessingsUI();
    }
  }

  function processStoneLanding(landX, landY) {
    const cell8 = getCellRect(8);
    const cell1 = getCellRect(1);
    const cell6 = getCellRect(6);
    const cell7 = getCellRect(7);

    const gridTop = cell8.y - 15;
    const gridBottom = cell1.y + cell1.h + 15;
    const gridLeft = cell6.x - 15;
    const gridRight = cell7.x + cell7.w + 15;

    // 1. OUT Check
    if (landX < gridLeft || landX > gridRight || landY < gridTop || landY > gridBottom) {
      triggerOutFoul("Stone tossed completely out of bounds!");
      return;
    }

    // 2. Target Cell Clean Landing Check
    const targetRect = getCellRect(roundLevel);
    const margin = 9;

    const isInsideTargetX = landX >= (targetRect.x + margin) && landX <= (targetRect.x + targetRect.w - margin);
    const isInsideTargetY = landY >= (targetRect.y + margin) && landY <= (targetRect.y + targetRect.h - margin);

    if (isInsideTargetX && isInsideTargetY) {
      stonePos.currentCellId = roundLevel;
      addChalkDust(landX, landY);
      addSparkles(landX, landY);
      playCleanLandingSound();
      showToast(`🎯 CLEAN LANDING in Cell ${roundLevel}! Begin Hopping.`);
      gameState = STATES.HOPPING_FORWARD;
      updateHUD();
      return;
    }

    // 3. Line Foul / Wrong Cell
    triggerLineFoul("Stone landed on a chalk line or wrong cell!");
  }

  // --- PICKUP CHALLENGE EXECUTION ---

  function startPickupChallenge() {
    if (gameState !== STATES.PICKUP_STONE) return;
    initAudio();

    gameState = STATES.PICKUP_CHALLENGE;
    pickupModal.classList.remove('hidden');

    const sweetWidth = Math.max(12, 32 - roundLevel * 2.5);
    const sweetLeft = 18 + (roundLevel * 6) % 40;

    pickupChallenge.sweetSpotWidth = sweetWidth;
    pickupChallenge.sweetSpotLeft = sweetLeft;
    pickupSweetSpot.style.left = sweetLeft + '%';
    pickupSweetSpot.style.width = sweetWidth + '%';

    pickupChallenge.obstacleIcon = (roundLevel % 3 === 0) ? '🐈' : (roundLevel % 2 === 0) ? '🍃' : '🐓';
    pickupObstacleMarker.textContent = pickupChallenge.obstacleIcon;
    pickupChallenge.obstaclePos = 60;
    pickupChallenge.obstacleSpeed = 45 + roundLevel * 6;
    pickupChallenge.obstacleDir = 1;

    pickupChallenge.pointerPos = 0;
    pickupChallenge.pointerSpeed = 65 + roundLevel * 8;
    pickupChallenge.pointerDir = 1;
    pickupChallenge.active = true;
  }

  function attemptPickupGrab() {
    if (gameState !== STATES.PICKUP_CHALLENGE || !pickupChallenge.active) return;
    pickupChallenge.active = false;
    pickupModal.classList.add('hidden');
    initAudio();

    const ptr = pickupChallenge.pointerPos;
    const sweetMin = pickupChallenge.sweetSpotLeft;
    const sweetMax = pickupChallenge.sweetSpotLeft + pickupChallenge.sweetSpotWidth;
    const isInsideSweet = (ptr >= sweetMin && ptr <= sweetMax);
    const hitObstacle = Math.abs(ptr - pickupChallenge.obstaclePos) <= 7;

    if (isInsideSweet && !hitObstacle) {
      playPickupSuccessSound();
      stonePos.currentCellId = null;
      playerPos.hasPickedStone = true;
      score += 60 * activeBlessings.scoreMultiplier;
      addSparkles(playerPos.x, playerPos.y);

      showToast('✋ PERFECT PICKUP! Hop out past Box 1.');
      gameState = STATES.EXIT_GRID;
      updateHUD();
    } else {
      playPickupFailSound();
      const failReason = hitObstacle ? `Blocked by wandering ${pickupChallenge.obstacleIcon}!` : 'Missed the Golden Zone timing!';
      triggerLineFoul(`Pickup Failed: ${failReason}`);
      showToast('Pickup missed! Stone stays in cell. Re-hop to try again.');
    }
  }

  // --- HOPPING ACTIONS ---

  function performHop() {
    if (gameState !== STATES.HOPPING_FORWARD && gameState !== STATES.HOPPING_BACKWARD) return;
    initAudio();

    const nextIdx = getNextTargetCellIndex();
    if (nextIdx === null) {
      if (gameState === STATES.HOPPING_FORWARD) {
        gameState = STATES.TURN_AT_SAFE_ZONE;
        updateHUD();
      } else if (gameState === STATES.HOPPING_BACKWARD) {
        startPickupChallenge();
      }
      return;
    }

    const targetCell = GRID_CELLS[nextIdx];

    if (targetCell.id === stonePos.currentCellId) {
      triggerLineFoul('Landed in the stone box!');
      return;
    }

    playerPos.currentCellIndex = nextIdx;
    playerPos.isHoppingAnim = 1.0;
    playerPos.isDoubleFeet = (targetCell.type === 'double');
    totalHops++;

    const cellRect = getCellRect(targetCell.id);
    addChalkDust(cellRect.x + cellRect.w * 0.5, cellRect.y + cellRect.h * 0.5);

    score += 15 * activeBlessings.scoreMultiplier;
    balance = Math.min(100, balance + 2);
    playChalkHopSound();

    if (gameState === STATES.HOPPING_FORWARD) {
      if (targetCell.type === 'safe') {
        gameState = STATES.TURN_AT_SAFE_ZONE;
      }
    } else if (gameState === STATES.HOPPING_BACKWARD) {
      const prevStoneCellIdx = GRID_CELLS.findIndex(c => c.id === stonePos.currentCellId);
      if (playerPos.currentCellIndex <= prevStoneCellIdx + 1 && !playerPos.hasPickedStone) {
        gameState = STATES.PICKUP_STONE;
      }
    }

    updateHUD();
  }

  function performTurnAround() {
    if (gameState !== STATES.TURN_AT_SAFE_ZONE) return;
    initAudio();

    playerPos.facingForward = false;
    playerPos.isHoppingAnim = 1.0;
    playChalkHopSound();
    showToast('Turned around in Safe Box 8! Hop back and pick up stone.');
    gameState = STATES.HOPPING_BACKWARD;
    updateHUD();
  }

  function performExitGrid() {
    if (gameState !== STATES.EXIT_GRID) return;
    initAudio();

    playerPos.currentCellIndex = -1;
    playTempleBellSound();

    score += 100 * activeBlessings.scoreMultiplier;
    addSparkles(width * 0.5, height * 0.88, 'rgba(255, 215, 0, ');

    if (roundLevel >= 8) {
      showRoundCompleteModal(true);
    } else {
      showRoundCompleteModal(false);
    }
  }

  function showRoundCompleteModal(isFinalWin) {
    gameState = STATES.ROUND_COMPLETE;
    roundPointsVal.textContent = `+${Math.floor(150 * activeBlessings.scoreMultiplier)}`;

    if (isFinalWin) {
      document.querySelector('.celebration-title').textContent = 'VILLAGE CHAMPION!';
      roundCompleteMsg.textContent = 'You cleared all 8 rounds of Nondi: Grama Grid!';
      nextCellVal.textContent = 'MASTERED!';
      nextRoundBtn.textContent = 'PLAY AGAIN';
    } else {
      document.querySelector('.celebration-title').textContent = 'ROUND COMPLETE!';
      roundCompleteMsg.textContent = `Target Box ${roundLevel} cleared cleanly!`;
      nextCellVal.textContent = `Cell ${roundLevel + 1}`;
      nextRoundBtn.textContent = 'NEXT ROUND';
    }

    roundCompleteScreen.classList.remove('hidden');
  }

  nextRoundBtn.addEventListener('click', () => {
    roundCompleteScreen.classList.add('hidden');
    if (roundLevel >= 8) {
      startNewGame();
    } else {
      roundLevel++;
      resetRoundState();
    }
  });

  function resetRoundState() {
    playerPos.currentCellIndex = -1;
    playerPos.facingForward = true;
    playerPos.hasPickedStone = false;
    stonePos.currentCellId = null;
    stonePos.targetCellId = roundLevel;
    stonePos.isTossingAnim = false;
    tossState.power = 0;
    tossState.isCharging = false;

    gameState = STATES.TOSS_STONE;
    updateHUD();
  }

  function startNewGame() {
    score = 0;
    roundLevel = 1;
    outFouls = 0;
    lineFouls = 0;
    balance = 100;
    totalHops = 0;
    activeBlessings = {
      foulShield: false,
      scoreMultiplier: 1.0,
      multiplierTimer: 0,
      luckyStone: false,
      aimAssist: false
    };

    resetRoundState();

    hud.classList.remove('hidden');
    startScreen.classList.add('hidden');
    gameOverScreen.classList.add('hidden');

    if (!firstTimeGuideShown) {
      firstTimeGuideShown = true;
      guideModal.classList.remove('hidden');
    }
  }

  function endGame(reason) {
    gameState = STATES.GAME_OVER;
    gameOverReason.textContent = reason;
    finalScore.textContent = Math.floor(score);
    finalRounds.textContent = `${roundLevel} / 8`;
    finalOutFouls.textContent = outFouls;
    finalLineFouls.textContent = lineFouls;
    finalHops.textContent = totalHops;

    gameOverScreen.classList.remove('hidden');
  }

  // ==========================================
  // 6. INPUT EVENT LISTENERS
  // ==========================================

  startBtn.addEventListener('click', () => {
    initAudio();
    startNewGame();
  });

  restartBtn.addEventListener('click', () => {
    initAudio();
    startNewGame();
  });

  // Action Buttons
  btnToss.addEventListener('pointerdown', startTossCharging);
  btnHop.addEventListener('click', performHop);
  btnDouble.addEventListener('click', performHop);
  btnTurn.addEventListener('click', performTurnAround);
  btnPickup.addEventListener('click', startPickupChallenge);
  btnExit.addEventListener('click', performExitGrid);
  pickupGrabBtn.addEventListener('click', attemptPickupGrab);

  // Global Pointer Up for Launching Toss
  window.addEventListener('pointerup', () => {
    if (gameState === STATES.TOSS_STONE && tossState.isCharging) {
      launchStoneToss();
    }
  });

  // Keyboard Controls
  window.addEventListener('keydown', (e) => {
    if (gameState === STATES.START_SCREEN || gameState === STATES.GAME_OVER) return;

    if (e.code === 'Space' || e.code === 'Enter') {
      e.preventDefault();
      if (gameState === STATES.TOSS_STONE && !tossState.isCharging && !e.repeat) {
        startTossCharging();
      } else if (gameState === STATES.PICKUP_CHALLENGE) {
        attemptPickupGrab();
      } else if (gameState === STATES.HOPPING_FORWARD || gameState === STATES.HOPPING_BACKWARD) {
        performHop();
      } else if (gameState === STATES.TURN_AT_SAFE_ZONE) {
        performTurnAround();
      } else if (gameState === STATES.PICKUP_STONE) {
        startPickupChallenge();
      } else if (gameState === STATES.EXIT_GRID) {
        performExitGrid();
      }
    } else if (e.code === 'ArrowUp' || e.code === 'KeyW') {
      e.preventDefault();
      if (gameState === STATES.HOPPING_FORWARD || gameState === STATES.HOPPING_BACKWARD) performHop();
    } else if (e.code === 'ArrowDown' || e.code === 'KeyS') {
      e.preventDefault();
      if (gameState === STATES.PICKUP_STONE) startPickupChallenge();
    } else if (e.code === 'KeyT') {
      e.preventDefault();
      if (gameState === STATES.TURN_AT_SAFE_ZONE) performTurnAround();
    }
  });

  window.addEventListener('keyup', (e) => {
    if (e.code === 'Space' || e.code === 'Enter') {
      if (gameState === STATES.TOSS_STONE && tossState.isCharging) {
        launchStoneToss();
      }
    }
  });

  // Canvas Click / Touch Interactions (For NPCs & Canvas Taps)
  gameCanvas.addEventListener('pointerdown', (e) => {
    const rect = gameCanvas.getBoundingClientRect();
    const clickX = e.clientX - rect.left;
    const clickY = e.clientY - rect.top;

    let npcClicked = false;
    npcs.forEach(npc => {
      const nx = npc.x * width;
      const ny = npc.y * height;
      const dist = Math.hypot(clickX - nx, clickY - ny);
      if (dist <= npc.radius + 10) {
        triggerNPC(npc);
        npcClicked = true;
      }
    });

    if (npcClicked) return;

    if (gameState === STATES.TOSS_STONE) {
      startTossCharging();
    } else if (gameState === STATES.HOPPING_FORWARD || gameState === STATES.HOPPING_BACKWARD) {
      performHop();
    } else if (gameState === STATES.TURN_AT_SAFE_ZONE) {
      performTurnAround();
    } else if (gameState === STATES.PICKUP_STONE) {
      startPickupChallenge();
    } else if (gameState === STATES.EXIT_GRID) {
      performExitGrid();
    }
  });

  // ==========================================
  // 7. MAIN GAME LOOP (60 FPS)
  // ==========================================
  let lastTime = performance.now();

  function gameLoop(now) {
    const dt = (now - lastTime) / 1000;
    lastTime = now;
    animTime += dt;

    updateNPCCooldowns(dt);
    updateParticles();

    // 1. Update Aim Swing & Power Charging during Toss Phase
    if (gameState === STATES.TOSS_STONE) {
      const aimSpeedDivisor = activeBlessings.aimAssist ? 0.5 : 1.0;
      tossState.aimAngle += tossState.aimSpeed * tossState.aimDir * dt * aimSpeedDivisor;

      if (tossState.aimAngle > 0.45) {
        tossState.aimAngle = 0.45;
        tossState.aimDir = -1;
      } else if (tossState.aimAngle < -0.45) {
        tossState.aimAngle = -0.45;
        tossState.aimDir = 1;
      }

      if (tossState.isCharging) {
        tossState.power += tossState.chargeSpeed * tossState.chargeDir * dt;
        if (tossState.power >= 100) {
          tossState.power = 100;
          tossState.chargeDir = -1;
        } else if (tossState.power <= 0) {
          tossState.power = 0;
          tossState.chargeDir = 1;
        }
      }
    }

    // 2. Update Stone Arc Flying Physics
    if (gameState === STATES.STONE_FLYING && stonePos.isTossingAnim) {
      stonePos.tossProgress += dt * 1.8;
      const t = Math.min(1.0, stonePos.tossProgress);

      stonePos.x = stonePos.startX + (stonePos.targetX - stonePos.startX) * t;
      stonePos.y = stonePos.startY + (stonePos.targetY - stonePos.startY) * t;
      stonePos.arcZ = Math.sin(t * Math.PI) * 110;

      if (t >= 1.0) {
        stonePos.isTossingAnim = false;
        stonePos.arcZ = 0;
        processStoneLanding(stonePos.targetX, stonePos.targetY);
      }
    }

    // 3. Update Pickup Challenge Gauge Animations
    if (gameState === STATES.PICKUP_CHALLENGE && pickupChallenge.active) {
      pickupChallenge.pointerPos += pickupChallenge.pointerSpeed * pickupChallenge.pointerDir * dt;
      if (pickupChallenge.pointerPos >= 100) {
        pickupChallenge.pointerPos = 100;
        pickupChallenge.pointerDir = -1;
      } else if (pickupChallenge.pointerPos <= 0) {
        pickupChallenge.pointerPos = 0;
        pickupChallenge.pointerDir = 1;
      }
      pickupSliderPointer.style.left = pickupChallenge.pointerPos + '%';

      pickupChallenge.obstaclePos += pickupChallenge.obstacleSpeed * pickupChallenge.obstacleDir * dt;
      if (pickupChallenge.obstaclePos >= 90) {
        pickupChallenge.obstaclePos = 90;
        pickupChallenge.obstacleDir = -1;
      } else if (pickupChallenge.obstaclePos <= 10) {
        pickupChallenge.obstaclePos = 10;
        pickupChallenge.obstacleDir = 1;
      }
      pickupObstacleMarker.style.left = pickupChallenge.obstaclePos + '%';
    }

    renderBackground();
    renderGameLayer();

    requestAnimationFrame(gameLoop);
  }

  requestAnimationFrame(gameLoop);
});
