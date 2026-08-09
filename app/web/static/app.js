const adviceForm = document.getElementById("adviceForm");
const adviceOut = document.getElementById("adviceOut");
const checkBtn = document.getElementById("checkBtn");
const checkOut = document.getElementById("checkOut");
const scanBtn = document.getElementById("scanBtn");
const scanOut = document.getElementById("scanOut");
const speedtestBtn = document.getElementById("speedtestBtn");
const speedtestOut = document.getElementById("speedtestOut");
const historyBtn = document.getElementById("historyBtn");
const historyOut = document.getElementById("historyOut");
const chat = document.getElementById("chat");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");

function addMsg(role, text) {
  const d = document.createElement("div");
  d.className = `msg ${role}`;
  d.textContent = text;
  chat.appendChild(d);
  chat.scrollTop = chat.scrollHeight;
}

addMsg("bot", "Salam! Ev Wi‑Fi sualların üçün buradayam. Məsələn: kanal, 2.4 vs 5, mesh, təhlükəsizlik.");

adviceForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(adviceForm);
  const body = {
    rooms: Number(fd.get("rooms")),
    floors: Number(fd.get("floors")),
    device_count: Number(fd.get("device_count")),
    main_use: fd.get("main_use"),
    thick_walls: fd.get("thick_walls") === "on",
    apartment_dense: fd.get("apartment_dense") === "on",
    has_wifi6e_devices: fd.get("has_wifi6e_devices") === "on",
  };
  adviceOut.textContent = "Hesablanır…";
  const res = await fetch("/api/advice", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  adviceOut.textContent =
    `${data.summary_az}\n\n` +
    `Primary: ${data.primary_band}\n` +
    `Secondary: ${data.secondary_band}\n` +
    `Nəsil: ${data.generation_suggest}\n` +
    `Score: ${data.score}/100\n\n` +
    `Yerləşdirmə:\n- ${data.router_placement.join("\n- ")}\n\n` +
    `Kanal tips:\n- ${data.channel_tips.join("\n- ")}\n\n` +
    `Upgrade:\n- ${data.upgrade_path.join("\n- ")}`;
});

checkBtn.addEventListener("click", async () => {
  checkOut.textContent = "Yoxlanır…";
  const res = await fetch("/api/selfcheck", { method: "POST" });
  const data = await res.json();
  checkOut.textContent = JSON.stringify(data, null, 2);
});

scanBtn.addEventListener("click", async () => {
  scanOut.textContent = "Skan edilir… (admin icazəsi tələb oluna bilər)";
  const res = await fetch("/api/wifi-scan");
  const data = await res.json();
  
  if (!data.success) {
    scanOut.textContent = `❌ Uğursuz: ${data.error || 'Bilinməyən xəta'}\n\n💡 Tövsiyələr:\n- ${data.fallback_advice ? data.fallback_advice.join("\n- ") : "Router panelinə daxil ol (192.168.1.1)"}`;
    return;
  }
  
  let output = `✅ Tapıldı: ${data.total_aps} Wi-Fi şəbəkəsi\n`;
  output += `🖥️ Platforma: ${data.platform}\n\n`;
  
  if (data.congestion_analysis) {
    const ca = data.congestion_analysis;
    output += `📊 Band paylanması:\n`;
    output += `   2.4 GHz: ${ca.band_distribution["2.4"]} AP\n`;
    output += `   5 GHz: ${ca.band_distribution["5"]} AP\n`;
    output += `   6 GHz: ${ca.band_distribution["6"]} AP\n\n`;
    output += `🎯 Ən yaxşı kanallar:\n`;
    output += `   2.4 GHz: Kanal ${ca.best_channel_24}\n`;
    output += `   5 GHz: Kanal ${ca.best_channel_5}\n\n`;
  }
  
  if (data.recommendations && data.recommendations.length > 0) {
    output += `💡 Tövsiyələr:\n`;
    data.recommendations.forEach(r => {
      output += `   • ${r}\n`;
    });
    output += `\n`;
  }
  
  if (data.access_points && data.access_points.length > 0) {
    output += `📡 Şəbəkələr (ilk 10):\n`;
    data.access_points.slice(0, 10).forEach((ap, i) => {
      const signal = ap.rssi ? `${ap.rssi} dBm` : '?';
      const ch = ap.channel ? `Kanal ${ap.channel}` : '?';
      const band = ap.band ? `${ap.band} GHz` : '?';
      output += `   ${i + 1}. ${ap.ssid || '(Gizli)'} — ${band}, ${ch}, ${signal}\n`;
    });
  }
  
  output += `\n🔒 Qeyd: Yalnız passiv skan. Heç bir paket göndərilmir.`;
  scanOut.textContent = output;
});

speedtestBtn.addEventListener("click", async () => {
  speedtestOut.textContent = "⏳ Sürət testi başlayır… (10-30 saniyə çəkə bilər)";
  historyOut.textContent = "Tarixçə boşdur…";
  
  const res = await fetch("/api/speedtest", { method: "POST" });
  const data = await res.json();
  
  if (!data.success) {
    speedtestOut.textContent = `❌ Uğursuz: ${data.error || 'Bilinməyən xəta'}\n\n💡 Tövsiyə:\n- İnternet bağlantınızı yoxlayın\n- Başqa cihazda da test edin\n- Server problemi ola bilər`;
    return;
  }
  
  let output = `✅ Speedtest Nəticəsi:\n\n`;
  output += `📥 Download: ${data.download_mbps} Mbps\n`;
  output += `📤 Upload: ${data.upload_mbps} Mbps\n`;
  output += `⏱️ Ping: ${data.ping_ms} ms\n`;
  output += `🖥️ Server: ${data.server}\n`;
  output += `🌐 ISP: ${data.isp}\n`;
  output += `⏰ Vaxt: ${new Date(data.timestamp).toLocaleString('az-AZ')}\n`;
  output += `⚡ Test müddəti: ${data.elapsed_ms} ms\n`;
  
  // Qiymətləndirmə
  if (data.download_mbps >= 100) {
    output += `\n🎉 Əla sürət! 4K streaming və gaming üçün idealdır.`;
  } else if (data.download_mbps >= 50) {
    output += `\n👍 Yaxşı sürət! HD streaming və iş üçün kifayətdir.`;
  } else if (data.download_mbps >= 10) {
    output += `\n⚠️ Orta sürət. Əsas istifadə üçün uyğundur, amma 4K çətin olar.`;
  } else {
    output += `\n🔴 Zəif sürət! Router yerini dəyişin və ya ISP ilə əlaqə saxlayın.`;
  }
  
  speedtestOut.textContent = output;
});

historyBtn.addEventListener("click", async () => {
  historyOut.textContent = "Tarixçə yüklənir…";
  
  const res = await fetch("/api/speedtest-history?limit=10");
  const data = await res.json();
  
  if (!data.has_data || data.count === 0) {
    historyOut.textContent = "📭 Tarixçə boşdur. Əvvəlcə speedtest keçirin.";
    return;
  }
  
  let output = `📊 Cəmi ${data.count} test tarixçədə:\n\n`;
  
  data.recent.forEach((test, index) => {
    const date = new Date(test.timestamp).toLocaleString('az-AZ');
    output += `${index + 1}. ${date}\n`;
    output += `   📥 ${test.download_mbps} Mbps | 📤 ${test.upload_mbps} Mbps | ⏱️ ${test.ping_ms} ms\n`;
    output += `   🖥️ ${test.server} (${test.isp})\n\n`;
  });
  
  historyOut.textContent = output;
});

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  addMsg("user", message);
  chatInput.value = "";
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  const data = await res.json();
  addMsg("bot", `[${data.mode}] ${data.reply}`);
});

// ===================== MESH PLANNER =====================
const meshCanvas = document.getElementById("meshCanvas");
const meshOut = document.getElementById("meshOut");
const nodeCountEl = document.getElementById("nodeCount");
const wallCountEl = document.getElementById("wallCount");
const addNodeBtn = document.getElementById("addNodeBtn");
const addWallBtn = document.getElementById("addWallBtn");
const calcHeatmapBtn = document.getElementById("calcHeatmapBtn");
const clearMeshBtn = document.getElementById("clearMeshBtn");
const wallMaterialSelect = document.getElementById("wallMaterial");

let meshNodes = [];
let meshWalls = [];
let meshMode = null; // 'node' or 'wall'
let wallStart = null;

function updateMeshInfo() {
  nodeCountEl.textContent = meshNodes.length;
  wallCountEl.textContent = meshWalls.length;
}

function renderMeshElements() {
  // Clear existing elements except the placeholder
  Array.from(meshCanvas.children).forEach(el => {
    if (el.id !== 'meshPlaceholder') el.remove();
  });
  
  // Render nodes
  meshNodes.forEach((node, idx) => {
    const el = document.createElement("div");
    el.style.position = "absolute";
    el.style.left = node.x + "%";
    el.style.top = node.y + "%";
    el.style.width = "24px";
    el.style.height = "24px";
    el.style.background = node.freq === "5.0" ? "#8b5cf6" : (node.freq === "6.0" ? "#06b6d4" : "#3b82f6");
    el.style.borderRadius = "50%";
    el.style.transform = "translate(-50%, -50%)";
    el.style.cursor = "pointer";
    el.style.boxShadow = "0 0 10px rgba(0,0,0,0.3)";
    el.title = `Node ${idx+1}: ${node.node_id} (${node.freq}GHz)`;
    el.onclick = () => {
      if (confirm(`Silinsin ${node.node_id}?`)) {
        meshNodes.splice(idx, 1);
        updateMeshInfo();
        renderMeshElements();
      }
    };
    meshCanvas.appendChild(el);
    
    // Label
    const label = document.createElement("div");
    label.style.position = "absolute";
    label.style.left = (node.x + 2) + "%";
    label.style.top = (node.y + 2) + "%";
    label.style.fontSize = "12px";
    label.style.fontWeight = "bold";
    label.style.color = "#333";
    label.textContent = node.node_id;
    meshCanvas.appendChild(label);
  });
  
  // Render walls
  meshWalls.forEach((wall, idx) => {
    const length = Math.sqrt(Math.pow(wall.x2 - wall.x1, 2) + Math.pow(wall.y2 - wall.y1, 2));
    const angle = Math.atan2(wall.y2 - wall.y1, wall.x2 - wall.x1) * 180 / Math.PI;
    
    const el = document.createElement("div");
    el.style.position = "absolute";
    el.style.left = wall.x1 + "%";
    el.style.top = wall.y1 + "%";
    el.style.width = length + "%";
    el.style.height = "6px";
    el.style.background = wall.material === "concrete" ? "#7f1d1d" : (wall.material === "brick" ? "#b91c1c" : "#92400e");
    el.style.transformOrigin = "left center";
    el.style.transform = `rotate(${angle}deg)`;
    el.style.borderRadius = "3px";
    el.style.cursor = "pointer";
    el.title = `${wall.material} divar`;
    el.onclick = () => {
      if (confirm('Divar silinsin?')) {
        meshWalls.splice(idx, 1);
        updateMeshInfo();
        renderMeshElements();
      }
    };
    meshCanvas.appendChild(el);
  });
}

addNodeBtn.addEventListener("click", () => {
  meshMode = 'node';
  meshCanvas.style.cursor = 'crosshair';
  alert('Plan üzərində klikləyərək router/node əlavə edin.');
});

addWallBtn.addEventListener("click", () => {
  meshMode = 'wall';
  wallStart = null;
  meshCanvas.style.cursor = 'crosshair';
  alert('Divar üçün başlanğıc nöqtəyə klikləyin, sonra son nöqtəyə.');
});

meshCanvas.addEventListener("click", (e) => {
  const rect = meshCanvas.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100;
  const y = ((e.clientY - rect.top) / rect.height) * 100;
  
  if (meshMode === 'node') {
    const nodeId = `Node_${meshNodes.length + 1}`;
    meshNodes.push({
      node_id: nodeId,
      x: Math.round(x),
      y: Math.round(y),
      power: 20,
      freq: "2.4"
    });
    updateMeshInfo();
    renderMeshElements();
  } else if (meshMode === 'wall') {
    if (!wallStart) {
      wallStart = { x: Math.round(x), y: Math.round(y) };
      // Add temporary marker
      const marker = document.createElement("div");
      marker.style.position = "absolute";
      marker.style.left = x + "%";
      marker.style.top = y + "%";
      marker.style.width = "10px";
      marker.style.height = "10px";
      marker.style.background = "#ef4444";
      marker.style.borderRadius = "50%";
      marker.style.transform = "translate(-50%, -50%)";
      marker.id = "wallStartMarker";
      meshCanvas.appendChild(marker);
    } else {
      meshWalls.push({
        x1: wallStart.x,
        y1: wallStart.y,
        x2: Math.round(x),
        y2: Math.round(y),
        material: wallMaterialSelect.value
      });
      wallStart = null;
      const marker = document.getElementById("wallStartMarker");
      if (marker) marker.remove();
      updateMeshInfo();
      renderMeshElements();
    }
  }
});

calcHeatmapBtn.addEventListener("click", async () => {
  if (meshNodes.length === 0) {
    alert('Ən azı bir node əlavə edin!');
    return;
  }
  
  meshOut.textContent = "Hesablanır...";
  
  const payload = {
    nodes: meshNodes,
    walls: meshWalls,
    resolution: 10
  };
  
  try {
    const res = await fetch("/api/mesh-plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    
    let summary = `Heatmap Hesablandı:\n`;
    summary += `Signal aralığı: ${data.min} dBm ... ${data.max} dBm\n`;
    summary += `Grid ölçüsü: ${data.grid.length}x${data.grid[0]?.length || 0}\n\n`;
    
    // Show sample points
    summary += "Nümunə nöqtələr:\n";
    for (let i = 0; i < Math.min(5, data.grid.length); i++) {
      for (let j = 0; j < Math.min(5, data.grid[i].length); j++) {
        const pt = data.grid[i][j];
        const quality = pt.rssi > -50 ? "Əla" : (pt.rssi > -65 ? "Yaxşı" : (pt.rssi > -75 ? "Orta" : "Zəif"));
        summary += `(${pt.x}%, ${pt.y}%): ${pt.rssi} dBm [${quality}]\n`;
      }
    }
    
    meshOut.textContent = summary;
    
    // Visualize heatmap on canvas (simple overlay)
    visualizeHeatmap(data);
    
  } catch (err) {
    meshOut.textContent = "Xəta: " + err.message;
  }
});

function visualizeHeatmap(data) {
  // Remove old heatmap overlay
  const oldOverlay = document.getElementById("heatmapOverlay");
  if (oldOverlay) oldOverlay.remove();
  
  const overlay = document.createElement("canvas");
  overlay.id = "heatmapOverlay";
  overlay.style.position = "absolute";
  overlay.style.top = "0";
  overlay.style.left = "0";
  overlay.style.width = "100%";
  overlay.style.height = "100%";
  overlay.style.pointerEvents = "none";
  overlay.style.opacity = "0.6";
  
  const rect = meshCanvas.getBoundingClientRect();
  overlay.width = rect.width;
  overlay.height = rect.height;
  
  const ctx = overlay.getContext("2d");
  const cellW = rect.width / (data.grid[0]?.length || 1);
  const cellH = rect.height / data.grid.length;
  
  for (let i = 0; i < data.grid.length; i++) {
    for (let j = 0; j < data.grid[i].length; j++) {
      const rssi = data.grid[i][j].rssi;
      // Color mapping: green (-30) -> yellow (-60) -> red (-100)
      let color;
      if (rssi > -50) color = `rgba(34, 197, 94, 0.7)`; // Green
      else if (rssi > -65) color = `rgba(234, 179, 8, 0.7)`; // Yellow
      else if (rssi > -75) color = `rgba(249, 115, 22, 0.7)`; // Orange
      else color = `rgba(239, 68, 68, 0.7)`; // Red
      
      ctx.fillStyle = color;
      ctx.fillRect(j * cellW, i * cellH, cellW + 1, cellH + 1);
    }
  }
  
  meshCanvas.appendChild(overlay);
}

clearMeshBtn.addEventListener("click", () => {
  meshNodes = [];
  meshWalls = [];
  meshMode = null;
  wallStart = null;
  meshCanvas.style.cursor = 'default';
  updateMeshInfo();
  renderMeshElements();
  meshOut.textContent = "Heatmap hələ hesablanmayıb…";
  const oldOverlay = document.getElementById("heatmapOverlay");
  if (oldOverlay) oldOverlay.remove();
});

// ============================================
// WALKTEST MODULE - REAL WIFI MEASUREMENTS
// ============================================
let walktestActive = false;
let walktestSessionId = null;
let walktestMeasurements = [];
let pendingCoords = null;

const walktestCanvas = document.getElementById('walktestCanvasEl');
const walktestCtx = walktestCanvas ? walktestCanvas.getContext('2d') : null;

// Initialize Walktest
function initWalktest() {
  if (!walktestCanvas || !walktestCtx) return;
  
  // Clear canvas
  walktestCtx.fillStyle = '#ffffff';
  walktestCtx.fillRect(0, 0, walktestCanvas.width, walktestCanvas.height);
  
  // Draw grid
  walktestCtx.strokeStyle = '#e5e7eb';
  walktestCtx.lineWidth = 1;
  for (let x = 0; x <= walktestCanvas.width; x += 50) {
    walktestCtx.beginPath();
    walktestCtx.moveTo(x, 0);
    walktestCtx.lineTo(x, walktestCanvas.height);
    walktestCtx.stroke();
  }
  for (let y = 0; y <= walktestCanvas.height; y += 50) {
    walktestCtx.beginPath();
    walktestCtx.moveTo(0, y);
    walktestCtx.lineTo(walktestCanvas.width, y);
    walktestCtx.stroke();
  }
  
  // Click handler
  walktestCanvas.addEventListener('click', handleWalktestClick);
}

function handleWalktestClick(e) {
  if (!walktestActive) {
    alert('Zəhmət olmasa əvvəlcə "▶️ Yeni Walktest Başla" düyməsinə klikləyin.');
    return;
  }
  
  const rect = walktestCanvas.getBoundingClientRect();
  const x = Math.round(((e.clientX - rect.left) / rect.width) * 100);
  const y = Math.round(((e.clientY - rect.top) / rect.height) * 100);
  
  pendingCoords = { x, y };
  showWalktestModal(x, y);
}

function showWalktestModal(x, y) {
  document.getElementById('modalCoords').textContent = `X: ${x}, Y: ${y}`;
  document.getElementById('modalRssi').textContent = 'Oxunur...';
  document.getElementById('walktestModal').style.display = 'block';
  document.getElementById('walktestOverlay').style.display = 'block';
  
  // Auto-read WiFi signal
  measureWiFiSignal(x, y);
}

async function measureWiFiSignal(x, y) {
  try {
    const res = await fetch('/api/walktest/measure', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ x, y })
    });
    const data = await res.json();
    
    if (data.success && data.measurement.rssi !== null) {
      document.getElementById('modalRssi').textContent = `${data.measurement.rssi} dBm`;
      document.getElementById('modalReading').style.background = getRssiColor(data.measurement.rssi);
    } else {
      document.getElementById('modalRssi').textContent = '❌ Oxuma alınmadı. Əl ilə daxil edin.';
      document.getElementById('modalReading').style.background = '#fee2e2';
    }
  } catch (err) {
    document.getElementById('modalRssi').textContent = '❌ Xəta: ' + err.message;
  }
}

function getRssiColor(rssi) {
  if (rssi >= -50) return '#dcfce7'; // Əla
  if (rssi >= -65) return '#fef3c7'; // Yaxşı
  if (rssi >= -75) return '#fed7aa'; // Orta
  return '#fee2e2'; // Zəif
}

async function confirmMeasurement() {
  if (!pendingCoords) return;
  
  const rssiText = document.getElementById('modalRssi').textContent;
  let rssi = null;
  
  // Extract numeric value if present
  const match = rssiText.match(/(-?\d+)/);
  if (match) {
    rssi = parseInt(match[1]);
  }
  
  if (rssi === null) {
    alert('Siqnal oxunmadı. Zəhmət olmasa əl ilə RSSI dəyərini daxil edin (məs: -65).');
    return;
  }
  
  // Add to measurements
  walktestMeasurements.push({ x: pendingCoords.x, y: pendingCoords.y, rssi });
  updateWalktestUI();
  closeWalktestModal();
  
  pendingCoords = null;
}

function cancelMeasurement() {
  closeWalktestModal();
  pendingCoords = null;
}

function closeWalktestModal() {
  document.getElementById('walktestModal').style.display = 'none';
  document.getElementById('walktestOverlay').style.display = 'none';
}

function updateWalktestUI() {
  document.getElementById('walktestCount').textContent = walktestMeasurements.length;
  document.getElementById('saveWalktestBtn').disabled = walktestMeasurements.length === 0;
  document.getElementById('heatmapWalktestBtn').disabled = walktestMeasurements.length < 3;
  
  // Update list
  const list = document.getElementById('measurementList');
  list.innerHTML = '';
  walktestMeasurements.forEach((m, i) => {
    const li = document.createElement('li');
    li.style.cssText = 'padding: 4px 8px; margin: 2px 0; background: ' + getRssiColor(m.rssi) + '; border-radius: 4px;';
    li.textContent = `#${i+1}: (${m.x}, ${m.y}) → ${m.rssi} dBm`;
    list.appendChild(li);
  });
  
  // Draw point on canvas
  drawWalktestPoint(pendingCoords?.x || walktestMeasurements[walktestMeasurements.length-1].x, 
                    pendingCoords?.y || walktestMeasurements[walktestMeasurements.length-1].y,
                    walktestMeasurements[walktestMeasurements.length-1].rssi);
}

function drawWalktestPoint(x, y, rssi) {
  if (!walktestCtx) return;
  
  const canvasX = (x / 100) * walktestCanvas.width;
  const canvasY = (y / 100) * walktestCanvas.height;
  
  // Draw circle
  walktestCtx.beginPath();
  walktestCtx.arc(canvasX, canvasY, 8, 0, Math.PI * 2);
  walktestCtx.fillStyle = getRssiDotColor(rssi);
  walktestCtx.fill();
  walktestCtx.strokeStyle = '#000';
  walktestCtx.lineWidth = 2;
  walktestCtx.stroke();
  
  // Draw label
  walktestCtx.fillStyle = '#000';
  walktestCtx.font = '10px Arial';
  walktestCtx.textAlign = 'center';
  walktestCtx.fillText(`${rssi}`, canvasX, canvasY - 12);
}

function getRssiDotColor(rssi) {
  if (rssi >= -50) return '#22c55e';
  if (rssi >= -65) return '#eab308';
  if (rssi >= -75) return '#f97316';
  return '#ef4444';
}

async function startWalktest() {
  try {
    const res = await fetch('/api/walktest/status');
    const data = await res.json();
    
    walktestActive = true;
    walktestSessionId = data.session_id;
    walktestMeasurements = [];
    
    document.getElementById('walktestStatus').innerHTML = `
      Status: <strong>Aktiv (${data.session_id})</strong> | 
      Ölçmə sayı: <span id="walktestCount">0</span>
    `;
    
    initWalktest();
    document.getElementById('walktestOut').textContent = 'Walktest başlandı. Otaqda gəzin və nöqtələrə klikləyin...';
    
    alert('✅ Walktest başlandı!\n\nİndi:\n1. Laptopu/telefonu götürün\n2. Otaqda gəzin\n3. Plan üzərində hər dayandığınız nöqtəyə klikləyin\n4. Sistem avtomatik Wi-Fi signalını oxuyacaq');
  } catch (err) {
    alert('Xəta: ' + err.message);
  }
}

async function saveWalktest() {
  if (walktestMeasurements.length === 0) return;
  
  try {
    const res = await fetch('/api/walktest/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    const data = await res.json();
    
    if (data.success) {
      alert(`✅ Walktest yadda saxlanıldı!\nSessiya ID: ${data.session_saved.session_id}\nÖlçmələr: ${data.session_saved.measurements.length}`);
      
      walktestActive = false;
      walktestMeasurements = [];
      document.getElementById('walktestStatus').innerHTML = 'Status: <strong>Yadda saxlanıldı</strong>';
      document.getElementById('saveWalktestBtn').disabled = true;
      document.getElementById('heatmapWalktestBtn').disabled = true;
    } else {
      alert('❌ Xəta: ' + data.error);
    }
  } catch (err) {
    alert('Xəta: ' + err.message);
  }
}

async function showWalktestHeatmap() {
  if (walktestMeasurements.length < 3) {
    alert('Heatmap üçün ən azı 3 ölçmə lazımdır.');
    return;
  }
  
  try {
    const res = await fetch('/api/walktest/heatmap?resolution=10', {
      method: 'POST'
    });
    const data = await res.json();
    
    if (data.heatmap && data.heatmap.length > 0) {
      drawHeatmap(data.heatmap);
      document.getElementById('walktestOut').textContent = 
        `✅ Heatmap yaradıldı!\nÖlçmə sayı: ${data.measurement_count}\nGrid: ${data.heatmap.length}x${data.heatmap[0]?.length || 0}`;
    } else {
      alert('❌ Heatmap yaradıla bilmədi: ' + (data.error || 'Bilinməyən xəta'));
    }
  } catch (err) {
    alert('Xəta: ' + err.message);
  }
}

function drawHeatmap(grid) {
  if (!walktestCtx) return;
  
  // Clear and redraw grid
  initWalktest();
  
  const cellWidth = walktestCanvas.width / (grid[0]?.length || 1);
  const cellHeight = walktestCanvas.height / grid.length;
  
  for (let row = 0; row < grid.length; row++) {
    for (let col = 0; col < grid[row].length; col++) {
      const cell = grid[row][col];
      if (cell.rssi === null) continue;
      
      const x = col * cellWidth;
      const y = row * cellHeight;
      
      walktestCtx.fillStyle = getRssiDotColor(cell.rssi);
      walktestCtx.globalAlpha = 0.6;
      walktestCtx.fillRect(x, y, cellWidth + 1, cellHeight + 1);
      walktestCtx.globalAlpha = 1.0;
    }
  }
  
  // Redraw measurement points on top
  walktestMeasurements.forEach(m => {
    drawWalktestPoint(m.x, m.y, m.rssi);
  });
}

async function showWalktestHistory() {
  try {
    const res = await fetch('/api/walktest/history?limit=5');
    const data = await res.json();
    
    if (data.sessions && data.sessions.length > 0) {
      let output = '📜 TARİXÇƏ:\n\n';
      data.sessions.forEach((session, i) => {
        output += `--- Sessiya #${i+1} ---\n`;
        output += `ID: ${session.session_id}\n`;
        output += `Tarix: ${session.created_at}\n`;
        output += `Ölçmələr: ${session.measurements.length}\n`;
        if (session.measurements.length > 0) {
          const avgRssi = Math.round(session.measurements.reduce((sum, m) => sum + (m.rssi || 0), 0) / session.measurements.length);
          output += `Orta RSSI: ${avgRssi} dBm\n`;
        }
        output += '\n';
      });
      document.getElementById('walktestOut').textContent = output;
    } else {
      document.getElementById('walktestOut').textContent = 'Tarixçə boşdur.';
    }
  } catch (err) {
    alert('Xəta: ' + err.message);
  }
}

// Event listeners
document.addEventListener('DOMContentLoaded', () => {
  const startBtn = document.getElementById('startWalktestBtn');
  const saveBtn = document.getElementById('saveWalktestBtn');
  const heatmapBtn = document.getElementById('heatmapWalktestBtn');
  const historyBtn = document.getElementById('historyWalktestBtn');
  const confirmBtn = document.getElementById('confirmMeasureBtn');
  const cancelBtn = document.getElementById('cancelMeasureBtn');
  
  if (startBtn) startBtn.addEventListener('click', startWalktest);
  if (saveBtn) saveBtn.addEventListener('click', saveWalktest);
  if (heatmapBtn) heatmapBtn.addEventListener('click', showWalktestHeatmap);
  if (historyBtn) historyBtn.addEventListener('click', showWalktestHistory);
  if (confirmBtn) confirmBtn.addEventListener('click', confirmMeasurement);
  if (cancelBtn) cancelBtn.addEventListener('click', cancelMeasurement);
});
