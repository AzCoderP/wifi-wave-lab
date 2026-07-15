const adviceForm = document.getElementById("adviceForm");
const adviceOut = document.getElementById("adviceOut");
const checkBtn = document.getElementById("checkBtn");
const checkOut = document.getElementById("checkOut");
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
