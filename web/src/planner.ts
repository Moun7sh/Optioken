/** The workload form. Keeps drafts on the page and in this browser's storage in step. */

import { $, ask, data, read, write } from "./dom.ts";
import {
  type Catalogue,
  clean,
  type Draft,
  divide,
  EXAMPLE,
  example,
  type Field,
  isNumberField,
  toLine,
  totals,
} from "./draft.ts";
import { compact, money } from "./format.ts";

export const catalogue = data<Catalogue>("catalogue");

const form = $<HTMLFormElement>("form");
const template = $<HTMLTemplateElement>("workload");

let drafts = [example(catalogue)];
let review = ""; // what the user must check first, if we filled in the form for them
let untouched = true; // still our example, so it can be replaced without asking

const saved = read("optioken");
if (Array.isArray(saved) && saved.length) {
  drafts = saved.slice(0, catalogue.most).map((line) => clean(line, catalogue));
  const pending = read("pending");
  if (typeof pending === "string") review = pending;
  untouched = false;
}

export const lines = (): Draft[] => drafts;

/** The workloads' list-price totals, or null while something is missing or unchecked. */
export function complete() {
  return !review && form.matches(":valid")
    ? totals(drafts, catalogue.models)
    : null;
}

/** Marks this draft as new, so the server does not take it for one it already has. */
function changed(): void {
  untouched = false;
  write("optioken", drafts);
  write("pending", review);
  write("draft", Date.now().toString(36) + Math.random().toString(36).slice(2));
  update();
}

export async function mayReplace(question: string, action: string) {
  return untouched || (await ask(question, action));
}

/** Shows other workloads. With `findings`, the user has to confirm the values first. */
export function replace(next: Draft[], findings = ""): void {
  drafts = next;
  review = findings;
  draw();
  changed();
}

export function setModel(index: number, id: string): void {
  const draft = drafts[index];
  if (!draft) return;
  draft.model = id;
  settle(draft, "model");
  draw();
  changed();
}

/** A value the user typed is theirs, not an example or a guess. */
function settle(draft: Draft, field: Field): void {
  delete draft.marks[field];
  delete draft.notes[field];
  delete draft.monthly[field as keyof Draft["monthly"]];
}

function update(): void {
  const sum = complete();
  const spend = sum && sum.input + sum.output;
  $("spend").textContent = spend === null ? "–" : money(spend);
  $("requests").textContent = sum ? compact(sum.requests) : "–";
  $("tokens").textContent = sum ? compact(sum.tokens) : "–";
  const share = sum && spend ? Math.round((100 * sum.input) / spend) : 0;
  $("split-text").textContent = sum
    ? `Prompts ${share}%, answers ${spend ? 100 - share : 0}%`
    : review
      ? "Confirm the values below"
      : "Fill in every field";
  const [prompt, answer] = document.querySelectorAll("#split rect");
  prompt?.setAttribute("width", `${Math.max(0, share - 0.5)}%`);
  answer?.setAttribute("x", `${share}%`);
  answer?.setAttribute("width", `${spend ? 100 - share : 0}%`);

  $("review").hidden = !review;
  $("findings").textContent = review;
  $("sample-note").hidden = !drafts.some(({ marks }) =>
    Object.values(marks).includes(EXAMPLE),
  );
  $<HTMLButtonElement>("calculate").disabled = review !== "";
  for (const [index, card] of cards().entries()) {
    const one = drafts[index];
    const cost = one && !review ? totals([one], catalogue.models) : null;
    const text = cost ? `${money(cost.input + cost.output)} a month` : "";
    (card.querySelector(".cost") as HTMLElement).textContent = text;
  }
}

const cards = () => [
  ...document.querySelectorAll<HTMLElement>("#workloads .workload"),
];

function card(draft: Draft, index: number): HTMLElement {
  const copy = template.content.cloneNode(true) as DocumentFragment;
  const box = copy.querySelector(".workload") as HTMLElement;
  const title = `Workload ${index + 1}`;
  box.ariaLabel = title;
  (box.querySelector("h3") as HTMLElement).textContent = title;

  const remove = box.querySelector(".remove") as HTMLButtonElement;
  remove.hidden = drafts.length === 1;
  remove.ariaLabel = `Remove ${title.toLowerCase()}`;
  remove.onclick = async () => {
    if (!(await ask(`Remove ${title.toLowerCase()}?`, "Remove"))) return;
    drafts.splice(index, 1);
    draw();
    changed();
    $("add").focus();
  };

  const show: Partial<Record<Field, () => void>> = {};
  for (const holder of box.querySelectorAll<HTMLElement>(".field")) {
    const input = holder.querySelector("input, select") as HTMLInputElement;
    const label = holder.querySelector("label") as HTMLLabelElement;
    const mark = holder.querySelector(".mark") as HTMLElement;
    const hint = holder.querySelector("small") as HTMLElement;
    const usual = hint.textContent;
    const field = input.name as Field;
    input.id = `${field}-${index}`;
    label.htmlFor = input.id;
    hint.id = `${field}-${index}-hint`;
    input.setAttribute("aria-describedby", hint.id);

    const annotate = () => {
      const missing =
        field in draft.monthly ? "we work this out" : "please fill in";
      const note = draft.notes[field];
      mark.textContent =
        review && !input.value ? missing : (draft.marks[field] ?? "");
      mark.classList.toggle("alert", review !== "");
      hint.textContent = note ? `${note} ${usual}` : usual;
    };
    show[field] = () => {
      input.value = String(draft[field] ?? "");
      annotate();
    };
    show[field]();
    input.oninput = () => {
      if (isNumberField(field))
        draft[field] = input.value === "" ? null : Number(input.value);
      else Object.assign(draft, { [field]: input.value });
      settle(draft, field);
      annotate();
      if (field === "requests") {
        divide(draft);
        show.input?.();
        show.output?.();
      }
      changed();
    };
  }
  for (const tick of box.querySelectorAll<HTMLInputElement>(".ticks input")) {
    const field = tick.name as "caching_on" | "batch_on" | "routing_ok";
    tick.checked = draft[field];
    tick.onchange = () => {
      draft[field] = tick.checked;
      changed();
    };
  }
  return box;
}

function draw(): void {
  $("workloads").replaceChildren(...drafts.map(card));
  $<HTMLButtonElement>("add").disabled = drafts.length >= catalogue.most;
}

$("add").onclick = () => {
  drafts.push(example(catalogue));
  draw();
  changed();
  cards().at(-1)?.querySelector("select")?.focus();
};

$("confirm").onclick = () => {
  if (!form.reportValidity()) return;
  review = "";
  for (const draft of drafts) {
    draft.marks = {};
    draft.notes = {};
    draft.monthly = {};
  }
  draw();
  changed();
  $("calculate").focus();
};

/** The body of the request that creates a report. */
export function submission() {
  const providers = document.querySelectorAll<HTMLInputElement>(
    "#limits input:checked",
  );
  return {
    lines: drafts.map(toLine),
    providers: [...providers].map(({ value }) => value),
    draft: String(read("draft") ?? ""),
    parent: new URLSearchParams(location.search).get("from") ?? "",
  };
}

const allowed = read("providers");
for (const tick of document.querySelectorAll<HTMLInputElement>(
  "#limits input",
)) {
  if (Array.isArray(allowed)) tick.checked = allowed.includes(tick.value);
  tick.onchange = () => {
    write("providers", submission().providers);
    changed();
  };
}

draw();
update();
