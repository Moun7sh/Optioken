/** The calculator page. */

import {
  $,
  ask,
  busy,
  post,
  problem,
  read,
  start,
  toast,
  write,
} from "./dom.ts";
import { clean, type Draft, GUESS, type Model, totals } from "./draft.ts";
import { money, price } from "./format.ts";
import {
  catalogue,
  complete,
  lines,
  mayReplace,
  replace,
  setModel,
  submission,
} from "./planner.ts";
import { readUsage } from "./usage.ts";

start();

/** One entry of a list in a dialog, with buttons. */
function entry(
  title: string,
  text: string,
  actions: Record<string, () => void>,
) {
  const item = document.createElement("li");
  const words = document.createElement("div");
  const name = document.createElement("b");
  const small = document.createElement("small");
  name.textContent = title;
  small.textContent = text;
  words.append(name, small);
  item.append(words);
  for (const [label, action] of Object.entries(actions)) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "link";
    button.textContent = label;
    button.ariaLabel = `${label} ${title}`;
    button.onclick = action;
    item.append(button);
  }
  return item;
}

/** Fills in the form for the user, who then has to check it. */
function fillIn(drafts: Draft[], findings: string): void {
  replace(drafts, findings);
  $("review").scrollIntoView({ block: "center" });
  $("confirm").focus({ preventScroll: true });
}

// Describe your usage in words.

/** One workload as the server read it from the text. */
interface Reading {
  values: Record<string, unknown>;
  guesses: string[];
  quotes: Record<string, string>;
}

const words = $<HTMLTextAreaElement>("words");

$("example").onclick = () => {
  words.value =
    "We run a support bot on GPT-4-class models, about 40k chats a month, long system prompt, and a nightly job that tags 200k tickets.";
  words.focus();
};

$("read").onclick = async () => {
  problem("read-problem");
  problem("usage-problem");
  if (words.value.trim().length < 5) {
    problem("read-problem", "Describe what you use AI for first.");
    words.focus();
    return;
  }
  if (!(await mayReplace("Replace the workloads below?", "Replace"))) return;
  $("form").inert = true;
  let found: Draft[] = [];
  await busy($<HTMLButtonElement>("read"), "Reading…", async () => {
    try {
      const { lines } = await post<{ lines: Reading[] }>("/parse", {
        text: words.value,
      });
      found = lines.map(({ values, guesses, quotes }) => {
        const marks = Object.fromEntries(guesses.map((name) => [name, GUESS]));
        const notes = Object.fromEntries(
          Object.entries(quotes).map(([name, words]) => [
            name,
            `From “${words}”.`,
          ]),
        );
        return clean({ ...values, marks, notes }, catalogue);
      });
    } catch (error) {
      problem("read-problem", (error as Error).message);
    }
  });
  $("form").inert = false;
  if (found.length)
    fillIn(
      found,
      "AI read this from your text. Fields marked “our guess” are not in it.",
    );
};

// Read a usage export. The file stays in this browser.

const usage = $<HTMLInputElement>("usage");
const LARGEST = 10; // megabytes, about 120,000 rows

$("choose").onclick = () => usage.click();
usage.onchange = async () => {
  problem("read-problem");
  problem("usage-problem");
  const file = usage.files?.[0];
  if (!file) return;
  try {
    if (file.size > LARGEST * 1e6)
      throw new Error(
        `This file is larger than ${LARGEST} MB. Export a shorter period, grouped by model only.`,
      );
    const { drafts, findings } = readUsage(await file.text(), catalogue);
    if (await mayReplace("Replace the workloads below?", "Replace"))
      fillIn(drafts, findings);
  } catch (error) {
    problem("usage-problem", (error as Error).message);
  }
  usage.value = ""; // choosing the same file again should count as a change
};

// Create a report.

$("form").onsubmit = async (event) => {
  event.preventDefault();
  problem("form-problem");
  await busy($<HTMLButtonElement>("calculate"), "Calculating…", async () => {
    try {
      const { id } = await post<{ id: string }>("/reports", submission());
      const mine = read("mine");
      write("mine", [id, ...(Array.isArray(mine) ? mine : [])].slice(0, 200));
      location.href = `/r/${id}`;
    } catch (error) {
      problem("form-problem", (error as Error).message);
    }
  });
};

// Browse models.

const search = $<HTMLInputElement>("search");
const byProvider = $<HTMLSelectElement>("by-provider");
const sort = $<HTMLSelectElement>("sort");
const target = $<HTMLSelectElement>("target");

function listModels(): void {
  const term = search.value.trim().toLowerCase();
  const key = sort.value as "input" | "output" | "name";
  const found = catalogue.models
    .filter(
      (model) =>
        (!byProvider.value || model.provider === byProvider.value) &&
        `${model.provider} ${model.name}`.toLowerCase().includes(term),
    )
    .sort((a: Model, b: Model) =>
      key === "name" || a[key] === b[key]
        ? a.name.localeCompare(b.name)
        : a[key] - b[key],
    );
  $("count").textContent = found.length
    ? `${found.length} ${found.length === 1 ? "model" : "models"}`
    : "No model matches. Try another name or provider.";
  $("results").replaceChildren(
    ...found.map((model) => {
      const status = model.status === "current" ? "" : `, ${model.status}`;
      return entry(
        model.name,
        `${model.provider}${status}. ${price(model.input)} prompt, ${price(model.output)} answer`,
        {
          Use: () => {
            setModel(Number(target.value), model.id);
            $<HTMLDialogElement>("models").close();
            toast(
              `Workload ${Number(target.value) + 1} now uses ${model.name}.`,
            );
          },
        },
      );
    }),
  );
}

$("browse").onclick = () => {
  target.replaceChildren(
    ...lines().map(
      (_, index) => new Option(`Workload ${index + 1}`, `${index}`),
    ),
  );
  $("target-field").hidden = lines().length === 1;
  listModels();
  $<HTMLDialogElement>("models").showModal();
};
search.oninput = listModels;
byProvider.onchange = listModels;
if (["input", "output", "name"].includes(String(read("sort"))))
  sort.value = String(read("sort"));
sort.onchange = () => {
  write("sort", sort.value);
  listModels();
};

// Save and compare scenarios.

interface Scenario {
  name: string;
  rows: Draft[];
}

function scenarios(): Scenario[] {
  const saved = read("scenarios");
  if (!Array.isArray(saved)) return [];
  return saved.map(({ name, rows }) => ({
    name: String(name),
    rows: (Array.isArray(rows) ? rows : []).map((row) => clean(row, catalogue)),
  }));
}

const spend = (sum: ReturnType<typeof totals>) => sum && sum.input + sum.output;

function listScenarios(): void {
  const all = scenarios();
  const now = spend(complete());
  $("save-form").hidden = now === null;
  $("cannot-save").hidden = now !== null;
  $("scenarios").replaceChildren(
    ...all.map(({ name, rows }, index) => {
      const cost = spend(totals(rows, catalogue.models));
      const parts = [`${rows.length} workload${rows.length === 1 ? "" : "s"}`];
      if (cost !== null) parts.push(`${money(cost)} a month`);
      if (cost !== null && now !== null && Math.abs(cost - now) >= 0.01)
        parts.push(
          `${money(Math.abs(cost - now))} ${cost < now ? "less" : "more"} than now`,
        );
      return entry(name, parts.join(", "), {
        Restore: async () => {
          if (
            !(await mayReplace(
              `Replace your workloads with “${name}”?`,
              "Replace",
            ))
          )
            return;
          replace(rows);
          $<HTMLDialogElement>("saved").close();
          toast(`Restored “${name}”.`);
        },
        Delete: async () => {
          if (!(await ask(`Delete “${name}”?`, "Delete"))) return;
          write("scenarios", all.toSpliced(index, 1));
          listScenarios();
        },
      });
    }),
  );
}

$("open-saved").onclick = () => {
  listScenarios();
  $<HTMLDialogElement>("saved").showModal();
};
$("save-form").onsubmit = (event) => {
  event.preventDefault();
  const name = $<HTMLInputElement>("scenario-name");
  write("scenarios", [
    { name: name.value.trim(), rows: lines() },
    ...scenarios(),
  ]);
  name.value = "";
  listScenarios();
};
