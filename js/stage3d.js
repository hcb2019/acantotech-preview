import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

(function () {
  'use strict';

  const canvas = document.getElementById('webgl-stage');
  if (!canvas) return;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
  } catch (err) {
    console.warn('WebGL unavailable:', err);
    return;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.18;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;
  scene.environmentIntensity = 0.85;

  const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.1, 60);
  camera.position.set(0, 0.1, 8.2);

  // Luxury studio 3-point lighting: off-axis ivory key + gold rim + soft noble green rim
  const keyLight = new THREE.DirectionalLight(0xf6f3ec, 2.1);
  keyLight.position.set(5.6, 6.2, 4.2);
  scene.add(keyLight);

  const goldRim = new THREE.DirectionalLight(0xc9a75e, 2.3);
  goldRim.position.set(-5.0, 2.8, -3.5);
  scene.add(goldRim);

  const emeraldFill = new THREE.PointLight(0x1b5e52, 2.2, 18);
  emeraldFill.position.set(-3.8, -2.5, -2.2);
  scene.add(emeraldFill);

  const warmBounce = new THREE.PointLight(0xc9a75e, 2.0, 14);
  warmBounce.position.set(3.2, -2.8, 3.2);
  scene.add(warmBounce);

  // Helper: rounded rectangle THREE.Shape
  function makeRoundedShape(w, h, r) {
    const s = new THREE.Shape();
    const x = -w / 2;
    const y = -h / 2;
    s.moveTo(x + r, y);
    s.lineTo(x + w - r, y);
    s.quadraticCurveTo(x + w, y, x + w, y + r);
    s.lineTo(x + w, y + h - r);
    s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    s.lineTo(x + r, y + h);
    s.quadraticCurveTo(x, y + h, x, y + h - r);
    s.lineTo(x, y + r);
    s.quadraticCurveTo(x, y, x + r, y);
    return s;
  }

  // Procedural luxury OLED screen textures
  function createPhoneScreenTexture() {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 1024;
    const ctx = c.getContext('2d');

    const grad = ctx.createLinearGradient(0, 0, 512, 1024);
    grad.addColorStop(0, '#0B0B0B');
    grad.addColorStop(0.35, '#190C11');
    grad.addColorStop(0.68, '#123B34');
    grad.addColorStop(1, '#0B0B0B');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 512, 1024);

    // Sculpted gold silk wave
    for (let i = 0; i < 6; i++) {
      ctx.beginPath();
      ctx.moveTo(0, 420 + i * 44);
      ctx.bezierCurveTo(180, 310 + i * 32, 340, 620 - i * 24, 512, 460 + i * 35);
      ctx.strokeStyle = i % 2 === 0 ? 'rgba(201, 167, 94, 0.34)' : 'rgba(242, 242, 242, 0.12)';
      ctx.lineWidth = 3;
      ctx.stroke();
    }

    // Dynamic Island
    ctx.fillStyle = '#050505';
    ctx.beginPath();
    ctx.roundRect(184, 34, 144, 34, 17);
    ctx.fill();

    // Minimal lockscreen clock
    ctx.fillStyle = 'rgba(242, 242, 242, 0.88)';
    ctx.font = '600 92px Georgia, serif';
    ctx.textAlign = 'center';
    ctx.fillText('11:28', 256, 210);

    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function createLaptopScreenTexture() {
    const c = document.createElement('canvas');
    c.width = 1024;
    c.height = 640;
    const ctx = c.getContext('2d');

    const grad = ctx.createRadialGradient(512, 320, 40, 512, 320, 620);
    grad.addColorStop(0, '#123B34');
    grad.addColorStop(0.55, '#111514');
    grad.addColorStop(1, '#0B0B0B');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 1024, 640);

    for (let i = 0; i < 10; i++) {
      ctx.beginPath();
      ctx.ellipse(512, 340, 140 + i * 48, 80 + i * 28, -0.25, 0, Math.PI * 2);
      ctx.strokeStyle = i % 3 === 0 ? 'rgba(201, 167, 94, 0.36)' : 'rgba(216, 208, 191, 0.1)';
      ctx.lineWidth = 2.2;
      ctx.stroke();
    }

    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function createWatchFaceTexture() {
    const c = document.createElement('canvas');
    c.width = 384;
    c.height = 460;
    const ctx = c.getContext('2d');
    ctx.fillStyle = '#090A0A';
    ctx.fillRect(0, 0, 384, 460);

    ctx.strokeStyle = 'rgba(201, 167, 94, 0.55)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(192, 230, 132, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = 'rgba(18, 59, 52, 0.9)';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.arc(192, 230, 108, -Math.PI / 2, Math.PI * 0.9);
    ctx.stroke();

    for (let a = 0; a < 12; a++) {
      const ang = (a / 12) * Math.PI * 2;
      ctx.beginPath();
      ctx.moveTo(192 + Math.cos(ang) * 118, 230 + Math.sin(ang) * 118);
      ctx.lineTo(192 + Math.cos(ang) * 128, 230 + Math.sin(ang) * 128);
      ctx.strokeStyle = '#C9A75E';
      ctx.lineWidth = 3;
      ctx.stroke();
    }

    // Watch hands
    ctx.strokeStyle = '#F2F2F2';
    ctx.lineWidth = 6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(192, 230);
    ctx.lineTo(192, 148);
    ctx.moveTo(192, 230);
    ctx.lineTo(256, 258);
    ctx.stroke();

    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  // =========================================================
  // 1. SCULPTED 3D iPHONE 18 PRO MAX
  // =========================================================
  const iphoneGroup = new THREE.Group();
  scene.add(iphoneGroup);

  const phoneW = 1.44;
  const phoneH = 2.94;
  const phoneD = 0.14;

  const titaniumMat = new THREE.MeshStandardMaterial({
    color: 0x3b3538,
    metalness: 0.92,
    roughness: 0.22,
  });

  const phoneBackMat = new THREE.MeshPhysicalMaterial({
    color: 0x5b1822, // Default Bordô
    metalness: 0.16,
    roughness: 0.34,
    clearcoat: 0.65,
    clearcoatRoughness: 0.26,
  });

  const chassisGeo = new THREE.ExtrudeGeometry(makeRoundedShape(phoneW, phoneH, 0.22), {
    depth: phoneD,
    bevelEnabled: true,
    bevelThickness: 0.025,
    bevelSize: 0.024,
    bevelSegments: 5,
    curveSegments: 24,
  });
  chassisGeo.center();
  const chassisMesh = new THREE.Mesh(chassisGeo, titaniumMat);
  iphoneGroup.add(chassisMesh);

  // Back frosted glass inlay
  const backPlateGeo = new THREE.ShapeGeometry(makeRoundedShape(phoneW - 0.06, phoneH - 0.06, 0.19), 24);
  const backPlateMesh = new THREE.Mesh(backPlateGeo, phoneBackMat);
  backPlateMesh.rotation.y = Math.PI;
  backPlateMesh.position.z = -phoneD / 2 - 0.026;
  iphoneGroup.add(backPlateMesh);

  // Front OLED Screen (self-lit OLED panel without directional glare washout)
  const screenTex = createPhoneScreenTexture();
  const screenMat = new THREE.MeshBasicMaterial({
    map: screenTex,
  });
  const screenGeo = new THREE.ShapeGeometry(makeRoundedShape(phoneW - 0.07, phoneH - 0.07, 0.18), 24);
  // Normalize UVs cleanly onto [0..1]
  const uvAttr = screenGeo.attributes.uv;
  for (let i = 0; i < uvAttr.count; i++) {
    const ux = (uvAttr.getX(i) + (phoneW - 0.07) / 2) / (phoneW - 0.07);
    const uy = (uvAttr.getY(i) + (phoneH - 0.07) / 2) / (phoneH - 0.07);
    uvAttr.setXY(i, ux, uy);
  }
  const screenMesh = new THREE.Mesh(screenGeo, screenMat);
  screenMesh.position.z = phoneD / 2 + 0.027;
  iphoneGroup.add(screenMesh);

  // Camera Plateau + 3 Multi-Element Sapphire Lenses
  const plateauGeo = new THREE.ExtrudeGeometry(makeRoundedShape(1.18, 0.64, 0.14), {
    depth: 0.045,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 3,
    curveSegments: 16,
  });
  plateauGeo.center();
  const plateauMesh = new THREE.Mesh(plateauGeo, phoneBackMat);
  plateauMesh.position.set(0, 0.96, -phoneD / 2 - 0.045);
  iphoneGroup.add(plateauMesh);

  const lensRingMat = new THREE.MeshStandardMaterial({ color: 0x262629, metalness: 0.95, roughness: 0.16 });
  const lensTrimMat = new THREE.MeshStandardMaterial({ color: 0xb4b8be, metalness: 0.98, roughness: 0.12 });
  const lensGlassMat = new THREE.MeshPhysicalMaterial({
    color: 0x0a101d,
    metalness: 0.18,
    roughness: 0.04,
    clearcoat: 1.0,
    iridescence: 0.95,
    iridescenceIOR: 1.4,
  });

  const lensCoords = [
    [-0.36, 1.09],
    [-0.36, 0.81],
    [-0.08, 0.95],
  ];
  lensCoords.forEach(function ([lx, ly]) {
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.115, 0.12, 0.042, 32), lensRingMat);
    ring.rotation.x = Math.PI / 2;
    ring.position.set(lx, ly, -phoneD / 2 - 0.078);
    iphoneGroup.add(ring);

    const trim = new THREE.Mesh(new THREE.TorusGeometry(0.112, 0.011, 12, 32), lensTrimMat);
    trim.position.set(lx, ly, -phoneD / 2 - 0.098);
    iphoneGroup.add(trim);

    const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.088, 0.046, 28), lensGlassMat);
    glass.rotation.x = Math.PI / 2;
    glass.position.set(lx, ly, -phoneD / 2 - 0.08);
    iphoneGroup.add(glass);
  });

  // Flash + LiDAR on right of plateau
  const flashMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.045, 0.045, 0.02, 20),
    new THREE.MeshStandardMaterial({ color: 0xf0e7d1, emissive: 0x3b3220, roughness: 0.25 })
  );
  flashMesh.rotation.x = Math.PI / 2;
  flashMesh.position.set(0.38, 1.11, -phoneD / 2 - 0.072);
  iphoneGroup.add(flashMesh);

  const lidarMesh = new THREE.Mesh(
    new THREE.CylinderGeometry(0.052, 0.052, 0.02, 20),
    new THREE.MeshStandardMaterial({ color: 0x101012, roughness: 0.12, metalness: 0.4 })
  );
  lidarMesh.rotation.x = Math.PI / 2;
  lidarMesh.position.set(0.38, 0.82, -phoneD / 2 - 0.072);
  iphoneGroup.add(lidarMesh);

  // Side titanium buttons
  const btnGeo = new THREE.BoxGeometry(0.025, 0.22, 0.048);
  const powerBtn = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.34, 0.048), titaniumMat);
  powerBtn.position.set(phoneW / 2 + 0.025, 0.32, 0);
  iphoneGroup.add(powerBtn);

  [-0.08, 0.22, 0.46].forEach(function (by, idx) {
    const b = new THREE.Mesh(idx === 2 ? new THREE.BoxGeometry(0.025, 0.12, 0.045) : btnGeo, titaniumMat);
    b.position.set(-phoneW / 2 - 0.025, by, 0);
    iphoneGroup.add(b);
  });

  // =========================================================
  // 2. SCULPTED 3D AIRPODS PRO PAIR + GOLD ORBITAL RINGS
  // =========================================================
  const airpodsGroup = new THREE.Group();
  scene.add(airpodsGroup);

  const ceramicWhiteMat = new THREE.MeshPhysicalMaterial({
    color: 0xf0efe9,
    metalness: 0.05,
    roughness: 0.14,
    clearcoat: 1.0,
    clearcoatRoughness: 0.08,
  });
  const siliconeTipMat = new THREE.MeshStandardMaterial({
    color: 0xe6e6e4,
    roughness: 0.52,
    metalness: 0.02,
  });
  const darkMeshMat = new THREE.MeshStandardMaterial({ color: 0x141517, roughness: 0.45, metalness: 0.3 });
  const silverRingMat = new THREE.MeshStandardMaterial({ color: 0xd0cec8, metalness: 0.94, roughness: 0.16 });

  function buildAirPod(mirror) {
    const pod = new THREE.Group();

    // Main acoustic head
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.36, 32, 24), ceramicWhiteMat);
    head.scale.set(1.06, 0.96, 0.88);
    pod.add(head);

    // Angled speaker nozzle + soft silicone tip
    const tipGroup = new THREE.Group();
    tipGroup.position.set(mirror * 0.28, -0.02, 0.14);
    tipGroup.rotation.z = mirror * -0.45;
    tipGroup.rotation.y = mirror * 0.48;

    const tipCone = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.21, 0.24, 28), siliconeTipMat);
    tipCone.rotation.z = Math.PI / 2;
    tipGroup.add(tipCone);

    const grille = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.03, 24), darkMeshMat);
    grille.rotation.z = Math.PI / 2;
    grille.position.x = mirror * 0.11;
    tipGroup.add(grille);
    pod.add(tipGroup);

    // Acoustic dark vent on outer shell
    const vent = new THREE.Mesh(new THREE.CapsuleGeometry(0.04, 0.09, 8, 12), darkMeshMat);
    vent.position.set(-mirror * 0.14, 0.12, 0.30);
    vent.rotation.z = mirror * 0.3;
    pod.add(vent);

    // Tapered stem + brushed silver ring tip
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.092, 0.068, 0.92, 24), ceramicWhiteMat);
    stem.position.set(-mirror * 0.08, -0.58, 0);
    stem.rotation.z = mirror * -0.14;
    pod.add(stem);

    const tipMetal = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.062, 0.06, 24), silverRingMat);
    tipMetal.position.set(-mirror * 0.14, -1.03, 0);
    tipMetal.rotation.z = mirror * -0.14;
    pod.add(tipMetal);

    return pod;
  }

  const leftPod = buildAirPod(1);
  const rightPod = buildAirPod(-1);
  airpodsGroup.add(leftPod, rightPod);

  const goldRingMat = new THREE.MeshStandardMaterial({
    color: 0xc9a75e,
    metalness: 0.92,
    roughness: 0.22,
    transparent: true,
    opacity: 0.45,
  });
  const orbitRings = [1.45, 1.85, 2.25].map(function (rad, idx) {
    const r = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.008, 12, 96), goldRingMat);
    r.rotation.x = 1.1 + idx * 0.22;
    r.rotation.y = -0.3 + idx * 0.25;
    airpodsGroup.add(r);
    return r;
  });

  // =========================================================
  // 3. SCULPTED 3D MACBOOK AIR M5 + APPLE WATCH SERIES 11
  // =========================================================
  const macWatchGroup = new THREE.Group();
  scene.add(macWatchGroup);

  const macGroup = new THREE.Group();
  macWatchGroup.add(macGroup);

  const midnightAlumMat = new THREE.MeshStandardMaterial({
    color: 0x1e2531,
    metalness: 0.88,
    roughness: 0.25,
  });

  const macW = 2.65;
  const macD = 1.82;
  const baseGeo = new THREE.ExtrudeGeometry(makeRoundedShape(macW, macD, 0.09), {
    depth: 0.07,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 3,
  });
  baseGeo.rotateX(Math.PI / 2);
  baseGeo.center();
  const macBase = new THREE.Mesh(baseGeo, midnightAlumMat);
  macGroup.add(macBase);

  // Dark keyboard deck + trackpad
  const kbWell = new THREE.Mesh(
    new THREE.BoxGeometry(2.22, 0.014, 0.84),
    new THREE.MeshStandardMaterial({ color: 0x0b0c0e, roughness: 0.65 })
  );
  kbWell.position.set(0, 0.046, -0.28);
  macGroup.add(kbWell);

  const trackpad = new THREE.Mesh(
    new THREE.BoxGeometry(0.92, 0.012, 0.56),
    new THREE.MeshStandardMaterial({ color: 0x151a24, roughness: 0.3, metalness: 0.4 })
  );
  trackpad.position.set(0, 0.046, 0.48);
  macGroup.add(trackpad);

  // Articulated Lid Pivot at rear edge
  const lidPivot = new THREE.Group();
  lidPivot.position.set(0, 0.04, -macD / 2 + 0.04);
  macGroup.add(lidPivot);

  const lidGeo = new THREE.ExtrudeGeometry(makeRoundedShape(macW, macD, 0.09), {
    depth: 0.038,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.008,
    bevelSegments: 2,
  });
  lidGeo.translate(0, macD / 2 - 0.04, -0.019);
  const lidShell = new THREE.Mesh(lidGeo, midnightAlumMat);
  lidPivot.add(lidShell);

  const macScreenMat = new THREE.MeshPhysicalMaterial({
    map: createLaptopScreenTexture(),
    roughness: 0.1,
    clearcoat: 0.9,
  });
  const macDisplayGeo = new THREE.PlaneGeometry(macW - 0.12, macD - 0.14);
  const macDisplay = new THREE.Mesh(macDisplayGeo, macScreenMat);
  macDisplay.position.set(0, macD / 2 - 0.04, 0.029);
  lidPivot.add(macDisplay);

  // 3D Titanium Apple Watch floating beside MacBook
  const watchGroup = new THREE.Group();
  watchGroup.position.set(1.88, 0.52, 0.25);
  macWatchGroup.add(watchGroup);

  const watchCaseGeo = new THREE.ExtrudeGeometry(makeRoundedShape(0.68, 0.82, 0.16), {
    depth: 0.18,
    bevelEnabled: true,
    bevelThickness: 0.03,
    bevelSize: 0.03,
    bevelSegments: 4,
  });
  watchCaseGeo.center();
  watchGroup.add(new THREE.Mesh(watchCaseGeo, titaniumMat));

  const watchScreenMat = new THREE.MeshPhysicalMaterial({
    map: createWatchFaceTexture(),
    roughness: 0.06,
    clearcoat: 1.0,
  });
  const watchFaceGeo = new THREE.ShapeGeometry(makeRoundedShape(0.56, 0.70, 0.13), 20);
  const wUv = watchFaceGeo.attributes.uv;
  for (let i = 0; i < wUv.count; i++) {
    wUv.setXY(i, (wUv.getX(i) + 0.28) / 0.56, (wUv.getY(i) + 0.35) / 0.70);
  }
  const watchFace = new THREE.Mesh(watchFaceGeo, watchScreenMat);
  watchFace.position.z = 0.121;
  watchGroup.add(watchFace);

  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.052, 0.06, 20), titaniumMat);
  crown.rotation.z = Math.PI / 2;
  crown.position.set(0.39, 0.16, 0);
  watchGroup.add(crown);

  const strapMat = new THREE.MeshStandardMaterial({ color: 0x17181a, roughness: 0.75 });
  [-1, 1].forEach(function (dir) {
    const strap = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.52, 0.07), strapMat);
    strap.position.set(0, dir * 0.64, -0.02);
    strap.rotation.x = dir * 0.18;
    watchGroup.add(strap);
  });

  // Helpers
  function clamp(v, lo, hi) { return v < lo ? lo : v > hi ? hi : v; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function smoothstep(e0, e1, x) {
    const t = clamp((x - e0) / (e1 - e0), 0, 1);
    return t * t * (3 - 2 * t);
  }

  let currentP = 0;
  let px = 0;
  let py = 0;
  let culled = false;

  function updateStage(p, pointerX, pointerY, isCulled) {
    currentP = p;
    px = pointerX || 0;
    py = pointerY || 0;
    culled = Boolean(isCulled);

    if (culled) {
      canvas.style.visibility = 'hidden';
      return;
    }
    canvas.style.visibility = 'visible';

    const isMobile = window.innerWidth < 860;

    // 1. iPHONE 18 PRO MAX (Acts 1 & 2: p = 0.00 -> 0.44)
    const showPhone = p <= 0.455;
    iphoneGroup.visible = showPhone;
    if (showPhone) {
      const fadeOut = 1 - smoothstep(0.395, 0.45, p);
      const spinT = smoothstep(0.02, 0.24, p);
      const dockT = smoothstep(0.22, 0.36, p);

      const startX = 0;
      const startY = isMobile ? -0.82 : -0.78;
      const centerY = isMobile ? 0.52 : 0.08;
      const dockX = isMobile ? 0 : 1.72;
      const dockY = isMobile ? 1.16 : -0.05;

      const xPos = lerp(startX, dockX, dockT) + px * 0.14;
      const yPos = lerp(lerp(startY, centerY, smoothstep(0.0, 0.15, p)), dockY, dockT) - py * 0.1;
      const baseScale = isMobile ? 0.68 : 1.02;
      const sc = lerp(baseScale * 0.90, baseScale * 1.04, spinT) * lerp(1, isMobile ? 0.72 : 0.96, dockT) * fadeOut;

      iphoneGroup.position.set(xPos, yPos, 0);
      iphoneGroup.scale.setScalar(Math.max(0.001, sc));

      // Full 360-degree spin from front OLED -> titanium rail -> triple camera plateau
      const rotY = lerp(0.18, Math.PI * 1.84, spinT) + (p - 0.32) * 0.45 + px * 0.22;
      const rotX = lerp(-0.22, 0.10, spinT) + lerp(0, -0.06, dockT) - py * 0.15;
      const rotZ = lerp(0.06, -0.10, dockT);
      iphoneGroup.rotation.set(rotX, rotY, rotZ);
    }

    // 2. AIRPODS PRO ORBITAL PAIR (Act 3: p = 0.40 -> 0.67)
    const showPods = p >= 0.40 && p <= 0.68;
    airpodsGroup.visible = showPods;
    if (showPods) {
      const enterT = smoothstep(0.405, 0.47, p);
      const exitT = 1 - smoothstep(0.615, 0.675, p);
      const t3 = clamp((p - 0.41) / 0.25, 0, 1);

      const posX = (isMobile ? 0 : -1.62) + px * 0.14;
      const posY = (isMobile ? 1.10 : 0.02) - py * 0.1;
      const baseSc = (isMobile ? 0.68 : 1.06) * enterT * exitT;

      airpodsGroup.position.set(posX, posY, 0);
      airpodsGroup.scale.setScalar(Math.max(0.001, baseSc));

      // Pods orbit around each other in 3D space
      const orbAng = t3 * Math.PI * 1.85;
      const rad = 0.72;
      leftPod.position.set(Math.cos(orbAng) * rad, Math.sin(orbAng * 1.2) * 0.24, Math.sin(orbAng) * rad);
      leftPod.rotation.set(0.18, -orbAng + 0.5, -0.12);

      rightPod.position.set(-Math.cos(orbAng) * rad, -Math.sin(orbAng * 1.2) * 0.24, -Math.sin(orbAng) * rad);
      rightPod.rotation.set(-0.18, -orbAng - 0.5, 0.12);

      orbitRings.forEach(function (ring, idx) {
        ring.rotation.z = t3 * (idx % 2 === 0 ? 1.4 : -1.1);
      });
    }

    // 3. MACBOOK AIR LID UNFOLD + WATCH (Act 4: p = 0.63 -> 0.90)
    const showMac = p >= 0.63 && p <= 0.91;
    macWatchGroup.visible = showMac;
    if (showMac) {
      const enterT = smoothstep(0.635, 0.70, p);
      const exitT = 1 - smoothstep(0.84, 0.90, p);
      const unfoldT = smoothstep(0.66, 0.80, p);

      const posX = (isMobile ? 0 : 1.15) + px * 0.12;
      const posY = (isMobile ? 1.05 : -0.18) - py * 0.1;
      const baseSc = (isMobile ? 0.50 : 0.86) * enterT * exitT;

      macWatchGroup.position.set(posX, posY, 0);
      macWatchGroup.scale.setScalar(Math.max(0.001, baseSc));

      macGroup.position.set(-0.35, 0, 0);
      macGroup.rotation.set(lerp(0.55, 0.24, unfoldT), lerp(-0.78, -0.42, unfoldT) + px * 0.16, 0);

      // Lid physically unfolds from closed (PI/2) to open (-0.22 rad)
      lidPivot.rotation.x = lerp(Math.PI / 2, -0.22, unfoldT);

      // Watch floats & rotates alongside
      watchGroup.position.set(1.75, lerp(0.15, 0.55, unfoldT), 0.35);
      watchGroup.rotation.set(-0.15, lerp(-0.6, 0.45, unfoldT) + px * 0.2, 0.08);
    }

    renderer.render(scene, camera);
  }

  window.addEventListener('resize', function () {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    updateStage(currentP, px, py, culled);
  });

  window.ACANTO_3D = {
    renderAt: updateStage,
    setIphoneColor: function (hex) {
      phoneBackMat.color.set(hex);
      if (!culled) renderer.render(scene, camera);
    },
  };

  updateStage(0, 0, 0, false);
})();
