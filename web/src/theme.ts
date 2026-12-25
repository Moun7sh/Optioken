// Runs inside <head>, before the first paint, so a page never flashes in the wrong
// colours or shows a visitor what is meant for the owner of a report.

function stored(key: string): unknown {
  try {
    return JSON.parse(localStorage.getItem(key) ?? "null");
  } catch {
    return null;
  }
}

const root = document.documentElement;
const system = matchMedia("(prefers-color-scheme: dark)").matches;
root.classList.toggle("dark", (stored("dark") ?? system) === true);

const mine = stored("mine");
const id = location.pathname.split("/").pop();
root.classList.toggle("mine", Array.isArray(mine) && mine.includes(id));
