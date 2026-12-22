// Shared by the voter and analyst login pages
// Page elements used below
const roleSwitch = document.querySelector(".role-switch");
const form = document.getElementById("loginForm");
const identifier = document.getElementById("identifier");
const password = document.getElementById("password");
const showBtn = document.getElementById("showPassword");
const errorBox = document.getElementById("formError");

/* Role switch*/
roleSwitch.addEventListener("click", (e) => {
  e.preventDefault();
  const target = roleSwitch.href;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  roleSwitch.classList.toggle("is-analyst");
  setTimeout(() => { window.location.href = target; }, reduceMotion ? 0 : 280);
});

// If the user presses Back, make sure the switch shows this page's role again
window.addEventListener("pageshow", () => {
  roleSwitch.classList.toggle("is-analyst", roleSwitch.dataset.role === "analyst");
});

/* ---------- Show / hide password ---------- */
showBtn?.addEventListener("click", () => {
  const hidden = password.type === "password";
  password.type = hidden ? "text" : "password";
  showBtn.textContent = hidden ? "Hide" : "Show";
  showBtn.setAttribute("aria-label", hidden ? "Hide password" : "Show password");
});


/* ---------- Log in through the API ---------- */
const isAnalyst = roleSwitch.dataset.role === "analyst";

api("/api/logout", {}).catch(() => {}); // opening a login page ends any earlier session

// Send the login to the server, then open the next page
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorBox.textContent = "";
  try {
    if (isAnalyst) {
      await api("/api/analyst/login", { analyst_id: identifier.value, password: password.value });
      location.href = "dashboard.html";
    } else {
      await api("/api/voter/login", { id_number: identifier.value });
      location.href = "ballot.html";
    }
  } catch (error) {
    errorBox.textContent = error.message;
  }
});

/* ---------- Terminal province (voter page only) ---------- */
if (!isAnalyst) {
  const box = document.getElementById("terminal");
  const select = document.getElementById("terminalProvince");
  const note = document.getElementById("terminalNote");
  api("/api/terminal").then(({ province, provinces }) => {
    provinces.forEach((name) => select.add(new Option(name, name, false, name === province)));
    note.textContent = `This terminal: ${province}`;
  });
  box.querySelector("button").addEventListener("click", async () => {
    try {
      const pin = document.getElementById("terminalPin");
      const { province } = await api("/api/terminal", { province: select.value, pin: pin.value });
      pin.value = "";
      note.textContent = `This terminal: ${province}`;
      box.open = false;
      errorBox.textContent = "";
    } catch (error) {
      errorBox.textContent = error.message;
    }
  });
}
