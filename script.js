import * as THREE from "./vendor/three.module.min.js";

const $ = (id) => document.getElementById(id);

const state = {
  simulation: true,
  socket: null,
  tick: 0,
  stillnessSeconds: 0,
  baseline: [],
  trend: [],
  events: [],
  zones: loadZones(),
  eventStreak: 0,
  lastEventType: "Quiet",
  lastLoggedAt: 0,
  lastSampleAt: Date.now(),
  latest: null,
  room3d: null,
  installPrompt: null
};

const maxTrend = 120;
const bridgeOnlyNode = "bridge";
const zoneLayout = {
  Door: { x: 0.18, y: 0.24 },
  Desk: { x: 0.75, y: 0.28 },
  Bed: { x: 0.28, y: 0.76 },
  Cabinet: { x: 0.76, y: 0.76 },
  Window: { x: 0.5, y: 0.12 },
  Custom: { x: 0.5, y: 0.5 }
};

const objectLayout = [
  { name: "Router", x: 0.1, y: 0.12, color: 0x55d98b },
  { name: "RippleNode One", x: 0.88, y: 0.16, color: 0x5fb4ff },
  { name: "Protected", x: 0.76, y: 0.76, color: 0xffc85a }
];

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value));
}

function mean(values) {
  return values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : 0;
}

function stddev(values) {
  if (values.length < 2) return 0;
  const avg = mean(values);
  const variance = mean(values.map((value) => (value - avg) ** 2));
  return Math.sqrt(variance);
}

function sensitivityFactor() {
  const slider = $("sensitivity");
  return slider ? Number(slider.value) : 1;
}

function nodeCount() {
  return new Set(state.trend.map((item) => item.nodeId)).size || 1;
}

function loadZones() {
  try {
    return JSON.parse(localStorage.getItem("rippleguardZones") || "[]");
  } catch {
    return [];
  }
}

function saveZones() {
  localStorage.setItem("rippleguardZones", JSON.stringify(state.zones));
}

function fingerprintFromSamples(samples) {
  const usable = samples.length ? samples : state.latest ? [state.latest] : [];
  const rssiValues = usable.map((item) => item.rssi).filter((value) => Number.isFinite(value));
  const motionValues = usable.map((item) => item.motionEnergy).filter((value) => Number.isFinite(value));
  const breathValues = usable.map((item) => item.breathingProxy).filter((value) => Number.isFinite(value));
  const confidenceValues = usable.map((item) => item.confidence).filter((value) => Number.isFinite(value));

  return {
    rssi: rssiValues.length ? mean(rssiValues) : null,
    motionEnergy: mean(motionValues),
    breathingProxy: mean(breathValues),
    confidence: mean(confidenceValues)
  };
}

function zoneMatch(sample) {
  if (!state.zones.length) {
    return { name: "Unknown", score: 0, matches: [] };
  }

  const matches = state.zones.map((zone) => {
    const rssiDistance = sample.rssi == null || zone.fingerprint.rssi == null
      ? 8
      : Math.abs(sample.rssi - zone.fingerprint.rssi);
    const motionDistance = Math.abs(sample.motionEnergy - zone.fingerprint.motionEnergy) / 10;
    const rhythmDistance = Math.abs(sample.breathingProxy - zone.fingerprint.breathingProxy) * 8;
    const distance = rssiDistance * 0.58 + motionDistance * 0.32 + rhythmDistance * 0.1;
    const score = clamp(100 - distance * 12, 0, 100);
    return { ...zone, score };
  }).sort((a, b) => b.score - a.score);

  return {
    name: matches[0]?.name || "Unknown",
    score: matches[0]?.score || 0,
    matches
  };
}

function pushTrend(sample) {
  state.trend.push(sample);
  if (state.trend.length > maxTrend) state.trend.shift();
}

function simulatedSample() {
  state.tick += 1;
  const t = state.tick / 10;
  const motionEvent = state.tick % 95 > 70 ? 1 : 0;
  const quietBreath = Math.max(0, Math.sin(t * 0.82));
  const motionEnergy = clamp(10 + Math.abs(Math.sin(t * 1.6)) * 16 + motionEvent * 52 + Math.random() * 4, 0, 100);
  const breathingProxy = clamp(quietBreath * (motionEnergy < 42 ? 0.72 : 0.28) + Math.random() * 0.06, 0, 1);
  const confidence = clamp(58 + breathingProxy * 22 + (motionEnergy < 70 ? 12 : -8) + Math.random() * 5, 0, 100);
  return {
    timestamp: Date.now(),
    nodeId: "simulation",
    rssi: -58 + Math.round(Math.sin(t / 2) * 7 - motionEvent * 5),
    motionEnergy,
    breathingProxy,
    confidence
  };
}

function normalizeIncoming(raw) {
  return {
    timestamp: Number(raw.timestamp || Date.now()),
    nodeId: String(raw.nodeId || raw.node || "rf-node"),
    rssi: Number.isFinite(Number(raw.rssi)) ? Number(raw.rssi) : null,
    motionEnergy: clamp(Number(raw.motionEnergy ?? raw.motion ?? 0), 0, 100),
    breathingProxy: clamp(Number(raw.breathingProxy ?? raw.respirationProxy ?? 0), 0, 1),
    confidence: clamp(Number(raw.confidence ?? 50), 0, 100)
  };
}

function processSample(sample) {
  if (sample.nodeId === bridgeOnlyNode && sample.confidence === 0) {
    state.latest = sample;
    state.lastSampleAt = Date.now();
    setConnectionState("Bridge ready");
    $("privacyEventValue").textContent = "Waiting";
    $("privacyEventNote").textContent = "Bridge connected. Waiting for RippleNode One samples.";
    $("nodeValue").textContent = "bridge";
    $("rssiValue").textContent = "-- dBm";
    $("motionEnergyValue").textContent = "0/100";
    $("breathingProxyValue").textContent = "0.00";
    $("deviationValue").textContent = "0%";
    $("noiseFloorValue").textContent = "Waiting";
    return;
  }

  state.latest = sample;
  state.lastSampleAt = Date.now();
  const quietEnough = sample.motionEnergy < 34 && sample.confidence >= 35;
  if (state.baseline.length < 80 || quietEnough) {
    state.baseline.push(sample.motionEnergy);
    if (state.baseline.length > 240) state.baseline.shift();
  }

  if (sample.motionEnergy > 28) state.stillnessSeconds = 0;
  else state.stillnessSeconds += 1;

  pushTrend(sample);
  updatePrivacyEvent(sample);
  render(sample);
}

function movementLabel(value) {
  if (value >= 68) return "High";
  if (value >= 34) return "Medium";
  return "Low";
}

function activityLabel(sample) {
  if (sample.confidence < 35) return "Low confidence";
  if (sample.motionEnergy >= 68) return "Active";
  if (sample.breathingProxy >= 0.38 && sample.motionEnergy < 42) return "Quiet rhythm";
  if (state.stillnessSeconds > 120) return "Very still";
  return "Quiet";
}

function privacyAnalysis(sample) {
  const baselineMean = mean(state.baseline);
  const noise = Math.max(6, stddev(state.baseline));
  const zScore = baselineMean ? (sample.motionEnergy - baselineMean) / noise : 0;
  const adjusted = zScore * sensitivityFactor();
  const rssiSwing = recentRssiSwing();
  const hasBaseline = state.baseline.length >= 40;

  if (!hasBaseline) {
    return {
      type: "Learning",
      score: 0,
      note: `${state.baseline.length}/40 quiet samples collected.`,
      zScore,
      noise
    };
  }

  if (sample.confidence < 35) {
    return { type: "Weak", score: 15, note: "Signal is unstable or too weak.", zScore, noise };
  }

  if (adjusted >= 3.1 || sample.motionEnergy >= 78 || rssiSwing >= 10) {
    return { type: "Entry", score: 92, note: "Large wireless pattern change detected.", zScore, noise };
  }

  if (adjusted >= 1.7 || sample.motionEnergy >= 48 || rssiSwing >= 6) {
    return { type: "Movement", score: 68, note: "Sustained movement or body blocking likely.", zScore, noise };
  }

  if (sample.breathingProxy >= 0.34 && sample.motionEnergy < 42) {
    return { type: "Still Presence", score: 54, note: "Quiet rhythmic disturbance is visible.", zScore, noise };
  }

  return { type: "Quiet", score: 8, note: "Pattern is close to the learned room baseline.", zScore, noise };
}

function recentRssiSwing() {
  const values = state.trend
    .slice(-16)
    .map((item) => item.rssi)
    .filter((value) => value !== null && Number.isFinite(value));
  if (values.length < 4) return 0;
  return Math.max(...values) - Math.min(...values);
}

function updatePrivacyEvent(sample) {
  const analysis = privacyAnalysis(sample);
  const important = ["Entry", "Movement", "Still Presence"].includes(analysis.type);
  state.eventStreak = important ? state.eventStreak + 1 : 0;

  const now = Date.now();
  if (important && state.eventStreak >= 3 && (analysis.type !== state.lastEventType || now - state.lastLoggedAt > 12000)) {
    state.events.unshift({
      at: new Date(now).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }),
      type: analysis.type,
      note: analysis.note,
      score: analysis.score,
      nodeId: sample.nodeId
    });
    state.events = state.events.slice(0, 8);
    state.lastEventType = analysis.type;
    state.lastLoggedAt = now;
  }

  if (!important) state.lastEventType = analysis.type;
}

function render(sample) {
  const present = sample.confidence >= 42 && (sample.motionEnergy >= 18 || sample.breathingProxy >= 0.24);
  const baselineMean = mean(state.baseline);
  const deviation = baselineMean ? ((sample.motionEnergy - baselineMean) / baselineMean) * 100 : 0;
  const analysis = privacyAnalysis(sample);
  const nodes = nodeCount();
  const zone = zoneMatch(sample);
  const mapTrust = state.zones.length >= 3 ? "Zone" : nodes >= 3 ? "Good" : nodes === 2 ? "Fair" : "Basic";

  $("presenceValue").textContent = present ? "Yes" : "No";
  $("presenceNote").textContent = present ? "Signal disturbance looks occupied." : "No stable presence pattern yet.";
  document.querySelector(".presence-card").classList.toggle("present", present);
  $("movementValue").textContent = movementLabel(sample.motionEnergy);
  $("movementNote").textContent = `${Math.round(sample.motionEnergy)}/100 RF motion energy.`;
  $("stillnessValue").textContent = `${state.stillnessSeconds}s`;
  $("breathingValue").textContent = sample.breathingProxy >= 0.34 ? "Seen" : "Not seen";
  $("privacyEventValue").textContent = analysis.type;
  $("privacyEventNote").textContent = analysis.note;
  $("mapTrustValue").textContent = mapTrust;
  $("mapTrustNote").textContent = state.zones.length >= 3
    ? `${state.zones.length} calibrated zones. Showing likely zone.`
    : nodes >= 3
    ? `${nodes} nodes seen. Zone estimate is stronger.`
    : `${nodes} node seen. Treat map as intensity, not exact position.`;
  $("likelyZoneValue").textContent = zone.name;
  $("likelyZoneNote").textContent = zone.score > 55
    ? `${Math.round(zone.score)}% match to captured RF fingerprint.`
    : "Capture more zones or repeat calibration.";
  $("activityState").textContent = activityLabel(sample);
  $("confidenceValue").textContent = `${Math.round(sample.confidence)}%`;
  $("nodeValue").textContent = sample.nodeId;
  $("rssiValue").textContent = sample.rssi == null ? "-- dBm" : `${Math.round(sample.rssi)} dBm`;
  $("motionEnergyValue").textContent = `${Math.round(sample.motionEnergy)}/100`;
  $("breathingProxyValue").textContent = sample.breathingProxy.toFixed(2);
  $("deviationValue").textContent = `${deviation >= 0 ? "+" : ""}${deviation.toFixed(1)}%`;
  $("noiseFloorValue").textContent = state.baseline.length < 40 ? "Learning" : `${analysis.noise.toFixed(1)} RF units`;

  renderHeatmap(sample);
  renderZones(sample);
  renderRoom3D(sample);
  renderTrend();
  renderEventLog();
}

function renderHeatmap(sample) {
  const root = $("heatmap");
  root.innerHTML = "";
  const analysis = privacyAnalysis(sample);
  const zone = zoneMatch(sample);
  const focus = zone.matches?.[0];
  const rssiShift = sample.rssi == null ? 0 : clamp((sample.rssi + 82) / 36, 0, 1);
  const layout = focus ? zoneLayout[focus.name] || zoneLayout.Custom : null;
  const sourceX = layout
    ? layout.x * 7
    : 3.5 + Math.sin((state.tick + rssiShift * 18) / 12) * (nodeCount() > 1 ? 2.4 : 1.2);
  const sourceY = layout
    ? layout.y * 7
    : 3.5 + Math.cos((state.tick + sample.motionEnergy / 7) / 16) * (nodeCount() > 1 ? 2.4 : 1.2);

  for (let row = 0; row < 8; row += 1) {
    for (let col = 0; col < 8; col += 1) {
      const distance = Math.hypot(col - sourceX, row - sourceY);
      const ripple = Math.sin(state.tick / 5 + row * 0.8 + col * 0.5);
      const intensity = clamp(
        0.08 + analysis.score / 160 + (focus?.score || 0) / 230 + sample.breathingProxy * 0.14 + ripple * 0.05 - distance * 0.085,
        0.08,
        0.96
      );
      const cell = document.createElement("div");
      cell.className = `cell${intensity > 0.62 ? " hot" : ""}`;
      cell.style.background = colorForIntensity(intensity);
      root.appendChild(cell);
    }
  }
}

function renderZones(sample) {
  const overlay = $("zoneOverlay");
  const list = $("zoneList");
  const zone = zoneMatch(sample);
  overlay.innerHTML = "";
  list.innerHTML = "";

  if (!state.zones.length) {
    const empty = document.createElement("p");
    empty.className = "empty-zone";
    empty.textContent = "No zones captured yet.";
    list.appendChild(empty);
    return;
  }

  zone.matches.forEach((match) => {
    const layout = zoneLayout[match.name] || zoneLayout.Custom;
    const marker = document.createElement("div");
    marker.className = `zone-marker${match.name === zone.name ? " active" : ""}`;
    marker.style.left = `${layout.x * 100}%`;
    marker.style.top = `${layout.y * 100}%`;
    marker.style.setProperty("--zone-strength", `${clamp(match.score / 100, 0.12, 0.95)}`);
    marker.textContent = match.name;
    overlay.appendChild(marker);

    const item = document.createElement("div");
    item.className = "zone-item";
    item.innerHTML = `<strong>${match.name}</strong><span>${Math.round(match.score)}% match</span>`;
    list.appendChild(item);
  });
}

function colorForIntensity(intensity) {
  if (intensity > 0.72) return `rgba(255, 105, 120, ${intensity})`;
  if (intensity > 0.48) return `rgba(255, 200, 90, ${intensity})`;
  return `rgba(95, 180, 255, ${intensity})`;
}

function initRoom3D() {
  const container = $("room3d");
  if (!container || state.room3d) return;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0f151a);

  const camera = new THREE.PerspectiveCamera(46, 1, 0.1, 100);
  camera.position.set(4.8, 5.2, 6.8);
  camera.lookAt(0, 0, 0);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  container.appendChild(renderer.domElement);

  scene.add(new THREE.AmbientLight(0xffffff, 1.6));
  const directional = new THREE.DirectionalLight(0xffffff, 1.2);
  directional.position.set(2, 5, 3);
  scene.add(directional);

  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(8, 8),
    new THREE.MeshStandardMaterial({ color: 0x151b21, roughness: 0.88, metalness: 0.05 })
  );
  floor.rotation.x = -Math.PI / 2;
  scene.add(floor);

  const grid = new THREE.GridHelper(8, 8, 0x2d3944, 0x2d3944);
  grid.position.y = 0.012;
  scene.add(grid);

  const wallMaterial = new THREE.MeshStandardMaterial({
    color: 0x1d252d,
    transparent: true,
    opacity: 0.55,
    side: THREE.DoubleSide
  });
  const backWall = new THREE.Mesh(new THREE.PlaneGeometry(8, 2.8), wallMaterial);
  backWall.position.set(0, 1.4, -4);
  scene.add(backWall);
  const sideWall = new THREE.Mesh(new THREE.PlaneGeometry(8, 2.8), wallMaterial.clone());
  sideWall.rotation.y = Math.PI / 2;
  sideWall.position.set(-4, 1.4, 0);
  scene.add(sideWall);

  const zoneGroup = new THREE.Group();
  const objectGroup = new THREE.Group();
  scene.add(zoneGroup, objectGroup);

  objectLayout.forEach((item) => {
    const marker = new THREE.Mesh(
      new THREE.BoxGeometry(0.34, 0.34, 0.34),
      new THREE.MeshStandardMaterial({ color: item.color, emissive: item.color, emissiveIntensity: 0.18 })
    );
    marker.position.set(layoutToWorld(item.x), 0.2, layoutToWorld(item.y));
    objectGroup.add(marker);
  });

  state.room3d = {
    scene,
    camera,
    renderer,
    container,
    zoneGroup,
    objectGroup
  };

  resizeRoom3D();
  animateRoom3D();
}

function layoutToWorld(value) {
  return value * 8 - 4;
}

function makeZoneColumn(match, activeName) {
  const layout = zoneLayout[match.name] || zoneLayout.Custom;
  const height = 0.15 + (match.score / 100) * 2.4;
  const hot = match.name === activeName;
  const color = hot ? 0xffc85a : 0xb59cff;
  const group = new THREE.Group();

  const column = new THREE.Mesh(
    new THREE.CylinderGeometry(0.22, 0.36, height, 24),
    new THREE.MeshStandardMaterial({
      color,
      emissive: color,
      emissiveIntensity: hot ? 0.42 : 0.18,
      transparent: true,
      opacity: hot ? 0.88 : 0.42
    })
  );
  column.position.y = height / 2;
  group.add(column);

  const glow = new THREE.Mesh(
    new THREE.SphereGeometry(0.42 + match.score / 180, 32, 16),
    new THREE.MeshBasicMaterial({
      color,
      transparent: true,
      opacity: hot ? 0.16 : 0.08
    })
  );
  glow.position.y = height + 0.22;
  group.add(glow);

  group.position.set(layoutToWorld(layout.x), 0.02, layoutToWorld(layout.y));
  return group;
}

function renderRoom3D(sample) {
  initRoom3D();
  const room = state.room3d;
  if (!room) return;

  const zone = zoneMatch(sample);
  $("map3dState").textContent = zone.name === "Unknown" ? "Uncalibrated" : zone.name;
  room.zoneGroup.clear();

  const matches = zone.matches.length
    ? zone.matches
    : [{ name: "Custom", score: privacyAnalysis(sample).score }];
  matches.forEach((match) => {
    room.zoneGroup.add(makeZoneColumn(match, zone.name));
  });
}

function resizeRoom3D() {
  const room = state.room3d;
  if (!room) return;
  const rect = room.container.getBoundingClientRect();
  const width = Math.max(320, Math.floor(rect.width));
  const height = Math.max(320, Math.floor(rect.height));
  room.camera.aspect = width / height;
  room.camera.updateProjectionMatrix();
  room.renderer.setSize(width, height, false);
}

function animateRoom3D() {
  const room = state.room3d;
  if (!room) return;
  room.objectGroup.rotation.y += 0.002;
  room.renderer.render(room.scene, room.camera);
  requestAnimationFrame(animateRoom3D);
}

function renderTrend() {
  const canvas = $("trendChart");
  const ctx = canvas.getContext("2d");
  const width = canvas.width;
  const height = canvas.height;
  ctx.clearRect(0, 0, width, height);
  ctx.strokeStyle = "rgba(255,255,255,0.08)";
  ctx.lineWidth = 1;
  for (let i = 1; i < 4; i += 1) {
    const y = (height / 4) * i;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
    ctx.stroke();
  }
  drawSeries(ctx, state.trend.map((item) => item.motionEnergy), "#5fb4ff", 0, 100);
  drawSeries(ctx, state.trend.map((item) => item.breathingProxy * 100), "#55d98b", 0, 100);
  drawSeries(ctx, state.trend.map((item) => privacyAnalysis(item).score), "#ffc85a", 0, 100);
}

function drawSeries(ctx, values, color, min, max) {
  if (values.length < 2) return;
  const span = max - min;
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.beginPath();
  values.forEach((value, index) => {
    const x = (index / (maxTrend - 1)) * ctx.canvas.width;
    const y = ctx.canvas.height - ((value - min) / span) * ctx.canvas.height;
    if (index === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
}

function setConnectionState(label) {
  $("connectionState").textContent = label;
}

function renderEventLog() {
  $("eventCountValue").textContent = String(state.events.length);
  const root = $("eventLog");
  root.innerHTML = "";
  if (!state.events.length) {
    const empty = document.createElement("p");
    empty.className = "empty-log";
    empty.textContent = "No privacy events yet. Walk through the monitored space after baseline learning.";
    root.appendChild(empty);
    return;
  }

  state.events.forEach((event) => {
    const row = document.createElement("div");
    row.className = "event-row";
    row.innerHTML = `
      <strong>${event.type}</strong>
      <span>${event.at} · ${event.nodeId} · ${event.score}/100</span>
      <small>${event.note}</small>
    `;
    root.appendChild(row);
  });
}

function connectSocket() {
  const url = $("socketUrl").value.trim();
  if (!url) return;
  disconnectSocket();
  state.simulation = false;
  $("toggleSimulation").textContent = "Resume Simulation";
  setConnectionState("Connecting");
  try {
    state.socket = new WebSocket(url);
    state.socket.addEventListener("open", () => setConnectionState("Live RF"));
    state.socket.addEventListener("message", (event) => {
      try {
        processSample(normalizeIncoming(JSON.parse(event.data)));
      } catch {
        setConnectionState("Bad sample");
      }
    });
    state.socket.addEventListener("close", () => setConnectionState(state.simulation ? "Simulated" : "Disconnected"));
    state.socket.addEventListener("error", () => setConnectionState("Connection error"));
  } catch {
    setConnectionState("Connection error");
  }
}

function disconnectSocket() {
  if (state.socket) state.socket.close();
  state.socket = null;
}

function registerServiceWorker() {
  if (!("serviceWorker" in navigator)) return;
  navigator.serviceWorker.register("./sw.js").catch(() => {
    // The app still works without offline caching.
  });
}

function configureInstallButton() {
  const installButton = $("installApp");
  if (!installButton) return;

  const standalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone;
  if (standalone) {
    installButton.textContent = "Installed";
    installButton.disabled = true;
    return;
  }

  installButton.addEventListener("click", async () => {
    if (state.installPrompt) {
      state.installPrompt.prompt();
      await state.installPrompt.userChoice;
      state.installPrompt = null;
      installButton.textContent = "Use Share -> Add";
      return;
    }

    installButton.textContent = "Use Share -> Add";
    setTimeout(() => {
      installButton.textContent = "Install App";
    }, 3600);
  });
}

function configureSocketDefault() {
  const input = $("socketUrl");
  if (!input || !window.location.hostname) return;
  input.value = `ws://${window.location.hostname}:5006`;
}

window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  state.installPrompt = event;
});

$("toggleSimulation").addEventListener("click", () => {
  state.simulation = !state.simulation;
  if (state.simulation) {
    disconnectSocket();
    setConnectionState("Simulated");
  } else {
    setConnectionState("Paused");
  }
  $("toggleSimulation").textContent = state.simulation ? "Pause Simulation" : "Resume Simulation";
});

$("resetBaseline").addEventListener("click", () => {
  state.baseline = [];
  state.stillnessSeconds = 0;
  state.events = [];
  state.eventStreak = 0;
  state.lastEventType = "Quiet";
  state.lastLoggedAt = 0;
});

$("captureZone").addEventListener("click", () => {
  const name = $("zoneSelect").value;
  const recent = state.trend.slice(-12);
  const fingerprint = fingerprintFromSamples(recent);
  const zone = {
    name,
    fingerprint,
    capturedAt: Date.now()
  };
  state.zones = state.zones.filter((item) => item.name !== name);
  state.zones.push(zone);
  saveZones();
  if (state.latest) render(state.latest);
});

$("clearZones").addEventListener("click", () => {
  state.zones = [];
  saveZones();
  if (state.latest) render(state.latest);
});

$("sensitivity").addEventListener("input", () => {
  const value = sensitivityFactor();
  $("sensitivityValue").textContent = value < 0.9 ? "Calm" : value > 1.2 ? "Alert" : "Normal";
  if (state.latest) render(state.latest);
});

$("connectSocket").addEventListener("click", connectSocket);
$("disconnectSocket").addEventListener("click", () => {
  disconnectSocket();
  state.simulation = true;
  $("toggleSimulation").textContent = "Pause Simulation";
  setConnectionState("Simulated");
});

window.addEventListener("resize", resizeRoom3D);
registerServiceWorker();
configureInstallButton();
configureSocketDefault();

setInterval(() => {
  if (!state.simulation) return;
  processSample(simulatedSample());
}, 1000);

processSample(simulatedSample());
