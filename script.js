const $ = (id) => document.getElementById(id);

const state = {
  simulation: true,
  socket: null,
  tick: 0,
  stillnessSeconds: 0,
  baseline: [],
  trend: [],
  events: [],
  eventStreak: 0,
  lastEventType: "Quiet",
  lastLoggedAt: 0,
  lastSampleAt: Date.now(),
  latest: null
};

const maxTrend = 120;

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
  const mapTrust = nodes >= 3 ? "Good" : nodes === 2 ? "Fair" : "Basic";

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
  $("mapTrustNote").textContent = nodes >= 3
    ? `${nodes} nodes seen. Zone estimate is stronger.`
    : `${nodes} node seen. Treat map as intensity, not exact position.`;
  $("activityState").textContent = activityLabel(sample);
  $("confidenceValue").textContent = `${Math.round(sample.confidence)}%`;
  $("nodeValue").textContent = sample.nodeId;
  $("rssiValue").textContent = sample.rssi == null ? "-- dBm" : `${Math.round(sample.rssi)} dBm`;
  $("motionEnergyValue").textContent = `${Math.round(sample.motionEnergy)}/100`;
  $("breathingProxyValue").textContent = sample.breathingProxy.toFixed(2);
  $("deviationValue").textContent = `${deviation >= 0 ? "+" : ""}${deviation.toFixed(1)}%`;
  $("noiseFloorValue").textContent = state.baseline.length < 40 ? "Learning" : `${analysis.noise.toFixed(1)} RF units`;

  renderHeatmap(sample);
  renderTrend();
  renderEventLog();
}

function renderHeatmap(sample) {
  const root = $("heatmap");
  root.innerHTML = "";
  const analysis = privacyAnalysis(sample);
  const rssiShift = sample.rssi == null ? 0 : clamp((sample.rssi + 82) / 36, 0, 1);
  const sourceX = 3.5 + Math.sin((state.tick + rssiShift * 18) / 12) * (nodeCount() > 1 ? 2.4 : 1.2);
  const sourceY = 3.5 + Math.cos((state.tick + sample.motionEnergy / 7) / 16) * (nodeCount() > 1 ? 2.4 : 1.2);

  for (let row = 0; row < 8; row += 1) {
    for (let col = 0; col < 8; col += 1) {
      const distance = Math.hypot(col - sourceX, row - sourceY);
      const ripple = Math.sin(state.tick / 5 + row * 0.8 + col * 0.5);
      const intensity = clamp(
        0.1 + analysis.score / 150 + sample.breathingProxy * 0.16 + ripple * 0.06 - distance * 0.065,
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

function colorForIntensity(intensity) {
  if (intensity > 0.72) return `rgba(255, 105, 120, ${intensity})`;
  if (intensity > 0.48) return `rgba(255, 200, 90, ${intensity})`;
  return `rgba(95, 180, 255, ${intensity})`;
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

setInterval(() => {
  if (!state.simulation) return;
  processSample(simulatedSample());
}, 1000);

processSample(simulatedSample());
