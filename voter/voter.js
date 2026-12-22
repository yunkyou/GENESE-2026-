// Ballot page: choose, review, confirm
const $ = (id) => document.getElementById(id);
let choice = null;

// Show one step of the ballot and hide the others
function show(step) {
  ["stepSelect", "stepReview", "stepDone"].forEach((id) => ($(id).hidden = id !== step));
  $(step).querySelector("h1").focus();
}

// Only logged-in voters may see the ballot.
window.addEventListener("pageshow", async () => {
  try {
    const { province } = await api("/api/voter/session");
    document.querySelector("#stepSelect .intro").textContent =
      `You are voting in ${province}. You may vote for one party.`;
  } catch {
    location.replace("login.html");
  }
});

// Step 1 to 2: show the choice for review
$("ballotForm").addEventListener("submit", (e) => {
  e.preventDefault();
  choice = document.querySelector('input[name="party"]:checked');
  $("ballotError").textContent = choice ? "" : "Please choose a party.";
  if (!choice) return;
  const card = choice.closest(".party");
  $("reviewEmblem").style.cssText = card.getAttribute("style");
  $("reviewEmblem").textContent = card.querySelector(".emblem").textContent;
  $("reviewName").textContent = choice.value;
  $("reviewError").textContent = "";
  show("stepReview");
});

// Go back to change the choice
$("changeBtn").addEventListener("click", () => show("stepSelect"));

// Step 2 to 3: send the vote to the server
$("confirmBtn").addEventListener("click", async () => {
  $("confirmBtn").disabled = true;
  try {
    await api("/api/voter/vote", { party: choice.value });
    document.querySelector(".logout").hidden = true;
    show("stepDone");
  } catch (error) {
    $("reviewError").textContent = error.message;
    $("confirmBtn").disabled = false;
  }
});
