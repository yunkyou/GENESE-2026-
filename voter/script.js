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
showBtn.addEventListener("click", () => {
  const hidden = password.type === "password";
  password.type = hidden ? "text" : "password";
  showBtn.textContent = hidden ? "Hide" : "Show";
  showBtn.setAttribute("aria-label", hidden ? "Hide password" : "Show password");
});

