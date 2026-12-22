// side bar
const body = document.querySelector("body");
const sidebar = body.querySelector(".sidebar");
const toggle = body.querySelector(".toggle");
const modeSwitch = body.querySelector(".toggle-switch");
const modeText = body.querySelector(".mode-text");

// Collapse / expand
toggle.addEventListener("click", () => sidebar.classList.toggle("close"));

/* ===================== Data ===================== */
// Sample numbers: replace with real results for each province.
const parties = [
  { name: "Blue",  color: "#1470da" },
  { name: "Red",   color: "#e5484d" },
  { name: "Gold",  color: "#e4b841" },
  { name: "Green", color: "#288b0f" },
];

const provinces = {
  Ballotia:   { registered: 3200, votes: { Blue: 820, Red: 640, Gold: 380, Green: 260 } },
  Liberia:    { registered: 2800, votes: { Blue: 540, Red: 610, Gold: 420, Green: 230 } },
  Votara:     { registered: 4100, votes: { Blue: 700, Red: 560, Gold: 910, Green: 480 } },
  Franchisia: { registered: 2500, votes: { Blue: 380, Red: 330, Gold: 290, Green: 470 } },
};

/* ===================== Helpers ===================== */
const $ = (id) => document.getElementById(id);
const fmt = (n) => n.toLocaleString("en-ZA");
const css = (name) => getComputedStyle(document.body).getPropertyValue(name).trim();

/* ===================== Bar chart ===================== */
const chart = new Chart($("resultsChart"), {
  type: "bar",
  data: {
    labels: parties.map((p) => p.name),
    datasets: [{ data: [], backgroundColor: parties.map((p) => p.color), borderRadius: 6, maxBarThickness: 70 }],
  },
  options: {
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    animation: { duration: 500 },
    scales: {
      x: { grid: { display: false }, ticks: { color: css("--text-color") } },
      y: { beginAtZero: true, ticks: { precision: 0, color: css("--text-color") }, grid: { color: css("--track-color") } },
    },
  },
});

/* ===================== Show a province ===================== */
function showProvince(name) {
  const p = provinces[name];
  const cast = Object.values(p.votes).reduce((sum, v) => sum + v, 0);
  const pct = (cast / p.registered) * 100;

  // Statistics
  $("provinceName").textContent = name;
  $("registered").textContent = fmt(p.registered);
  $("cast").textContent = fmt(cast);
  $("turnout").textContent = pct.toFixed(1) + "%";
  $("turnoutBar").style.width = pct + "%";

  // Chart
  chart.data.datasets[0].data = parties.map((x) => p.votes[x.name]);
  chart.update();

  // Ranking
  const ranked = parties.map((x) => ({ ...x, votes: p.votes[x.name] })).sort((a, b) => b.votes - a.votes);
  const top = ranked[0].votes || 1;
  $("ranking").innerHTML = ranked
    .map(
      (x, i) => `<li>
        <span class="pos">${i + 1}</span>
        <span class="pname"><span class="dot" style="background:${x.color}"></span>${x.name}</span>
        <span class="pvotes">${fmt(x.votes)} (${((x.votes / cast) * 100).toFixed(1)}%)</span>
        <span class="bar"><i style="width:${(x.votes / top) * 100}%; background:${x.color}"></i></span>
      </li>`
    )
    .join("");

  // Tabs
  document.querySelectorAll(".tab").forEach((tab) => {
    const selected = tab.dataset.province === name;
    tab.setAttribute("aria-selected", selected);
    tab.tabIndex = selected ? 0 : -1;
  });
}

/* ===================== Tabs ===================== */
const tabs = [...document.querySelectorAll(".tab")];
tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => showProvince(tab.dataset.province));

  // Left / Right arrow keys move between tabs
  tab.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    const next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
    next.focus();
    showProvince(next.dataset.province);
  });
});

showProvince("Ballotia");