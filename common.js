const money = (n) =>
  n.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: n !== 0 && Math.abs(n) < 0.01 ? 6 : 2,
  });
let timer;
function notify(text, error = false) {
  clearTimeout(timer);
  const el = $("toast");
  el.classList.toggle("error", error);
  el.textContent = text;
  timer = setTimeout(() => (el.textContent = ""), 4500);
}
function read(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem(key)) ?? fallback;
  } catch {
    return fallback;
  }
}
function write(key, data) {
  try {
    localStorage.setItem(key, JSON.stringify(data));
    return true;
  } catch {
    notify("Storage unavailable. Changes are temporary.", true);
    return false;
  }
}
function busy(button, state, text) {
  if (state) button.dataset.original = button.textContent;
  button.disabled = state;
  button.setAttribute("aria-busy", String(state));
  button.textContent = state ? text : button.dataset.original;
}
function verify(message, action) {
  const dialog = $("confirmBox");
  $("question").textContent = message;
  $("proceed").textContent = action;
  dialog.returnValue = "";
  dialog.showModal();
  return new Promise(
    (resolve) => (dialog.onclose = () => resolve(dialog.returnValue === "yes")),
  );
}
document
  .querySelectorAll("[data-close]")
  .forEach((b) => (b.onclick = () => b.closest("dialog").close()));
function theme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  $("theme").textContent = dark ? "☀" : "☾";
  $("theme").ariaLabel = dark ? "Switch to light mode" : "Switch to dark mode";
}
theme(read("dark", false));
$("theme").onclick = () => {
  const next = !document.documentElement.classList.contains("dark");
  theme(next);
  write("dark", next);
};
