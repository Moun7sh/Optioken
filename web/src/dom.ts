/** Small helpers shared by both pages. Text always goes in as text, never as HTML. */

export function $<T extends HTMLElement = HTMLElement>(id: string): T {
  const element = document.getElementById(id);
  if (!element) throw new Error(`#${id} is missing from the page`);
  return element as T;
}

/** Data the server put in the page. */
export function data<T>(id: string): T {
  return JSON.parse($(id).textContent) as T;
}

export function read(key: string): unknown {
  try {
    return JSON.parse(localStorage.getItem(key) ?? "null");
  } catch {
    return null;
  }
}

export function write(key: string, value: unknown): boolean {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    toast("This browser does not let us save, so changes are lost on reload.");
    return false;
  }
}

let timer = 0;

export function toast(text: string): void {
  clearTimeout(timer);
  $("toast").textContent = text;
  timer = window.setTimeout(() => {
    $("toast").textContent = "";
  }, 5000);
}

/** Shows a problem next to what caused it, or clears it. */
export function problem(id: string, text = ""): void {
  $(id).textContent = text;
  $(id).hidden = !text;
}

/** Runs a slow task while its button shows that something is happening. */
export async function busy(
  button: HTMLButtonElement,
  label: string,
  task: () => Promise<void>,
): Promise<void> {
  const before = button.textContent;
  button.disabled = true;
  button.textContent = label;
  try {
    await task();
  } finally {
    button.disabled = false;
    button.textContent = before;
  }
}

/** Asks the user to confirm. Closing the dialog in any other way means no. */
export function ask(question: string, action: string): Promise<boolean> {
  const dialog = $<HTMLDialogElement>("ask");
  $("question").textContent = question;
  $("yes").textContent = action;
  dialog.returnValue = "no";
  dialog.showModal();
  return new Promise((resolve) => {
    dialog.onclose = () => resolve(dialog.returnValue === "yes");
  });
}

export async function post<T>(path: string, body: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(30_000),
    });
  } catch {
    throw new Error(
      "We could not reach the server. Check your connection and try again.",
    );
  }
  const answer = await response.json().catch(() => null);
  if (!response.ok)
    throw new Error(
      answer?.detail ?? "Something went wrong. Please try again.",
    );
  return answer as T;
}

/** Wires up what every page has. */
export function start(): void {
  const theme = $("theme");
  const root = document.documentElement;
  const show = () =>
    theme.setAttribute("aria-pressed", String(root.classList.contains("dark")));
  theme.onclick = () => {
    write("dark", root.classList.toggle("dark"));
    show();
  };
  show();
  for (const button of document.querySelectorAll<HTMLElement>("[data-close]"))
    button.onclick = () => button.closest("dialog")?.close();
}
