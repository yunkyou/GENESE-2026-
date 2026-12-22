// Dashboard: shows live results from the API. Analysts only ever receive totals.
const $ = (id) => document.getElementById(id);
const colors = { Red: "#e5484d", Blue: "#1470da", Gold: "#e4b841", Green: "#288b0f" };
const fmt = (n) => n.toLocaleString("en-ZA");
let chart;

// Ranked list with a bar for each party
function rankingHtml(group) {
  return group.ranking.map(({ party, votes }) => {
    const share = group.votes_cast ? (100 * votes) / group.votes_cast : 0;
    return `<div class="row"><span>${party}</span><span>${fmt(votes)} (${share.toFixed(1)}%)</span>
      <i><b style="width:${share}%;background:${colors[party]}"></b></i></div>`;
  }).join("");
}

// Who is ahead, including ties and no votes yet
function leader({ ranking }) {
  if (!ranking[0].votes) return "No votes yet";
  return ranking[0].votes === ranking[1].votes ? "Tie" : ranking[0].party;
}

// Redraw everything when new results arrive
function render({ overall, provinces }) {
  const kpis = [["Registered voters", fmt(overall.registered)], ["Votes cast", fmt(overall.votes_cast)],
                ["Turnout", overall.turnout + "%"], ["Leading party", leader(overall)]];
  $("kpis").innerHTML = kpis.map(([label, value]) => `<div class="card"><b>${value}</b>${label}</div>`).join("");
  $("ranking").innerHTML = rankingHtml(overall);
  $("provinceCards").innerHTML = Object.entries(provinces).map(([name, p]) =>
    `<div class="card"><h2>${name}</h2>
     <p class="sub">${fmt(p.votes_cast)} of ${fmt(p.registered)} voted (${p.turnout}%). Leading: ${leader(p)}</p>
     ${rankingHtml(p)}</div>`).join("");

  // Bar chart (skipped if the Chart.js library could not load)
  if (!window.Chart) return;
  const names = Object.keys(colors);
  chart ??= new Chart($("chart"), {
    type: "bar",
    data: { labels: names, datasets: [{ data: [], backgroundColor: names.map((n) => colors[n]) }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } },
               scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
  });
  chart.data.datasets[0].data = names.map((n) => overall.votes[n]);
  chart.update();
}

// Show the tab named in the address, e.g. #audit
function showView() {
  const view = ["provinces", "audit"].includes(location.hash.slice(1)) ? location.hash.slice(1) : "overview";
  document.querySelectorAll("main section").forEach((s) => (s.hidden = s.id !== view));
  document.querySelectorAll(".tabs a").forEach((a) => a.classList.toggle("on", a.hash === "#" + view));
  if (view === "audit") loadLogs();
}

// Fill the recent events list
async function loadLogs() {
  const { logs } = await api("/api/analyst/audit-logs");
  $("logs").innerHTML = logs.map((l) => `<li>${l.event.replaceAll("_", " ")}
    <span>${new Date(l.at.includes("+") ? l.at : l.at + "Z").toLocaleString("en-ZA")}</span></li>`).join("");
}

// Tamper check button
$("auditBtn").addEventListener("click", async () => {
  const report = await api("/api/analyst/audit");
  $("auditResult").textContent = report.intact
    ? "✔ Passed. No ballot has been changed or removed."
    : "✖ Failed. The stored ballots do not match the original record.";
  $("auditResult").className = report.intact ? "ok" : "bad";
  loadLogs();
});

// Live updates: ask for new totals every 2 seconds (works through Netlify)
async function poll() {
  try {
    render(await api("/api/analyst/results"));
    $("status").textContent = "● Live";
  } catch (error) {
    // Not logged in, or the session ended: go to the login page
    if (error.status === 401) return location.replace("analyst_Login.html");
    $("status").textContent = "Reconnecting…";
  }
  setTimeout(poll, 2000); // wait for one answer before asking again
}
poll();

window.addEventListener("hashchange", showView);
showView();
