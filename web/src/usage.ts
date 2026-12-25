/** Turns a usage export from the OpenAI or Claude console into workloads, in the browser. */

import {
  average,
  type Catalogue,
  clean,
  type Draft,
  GUESS,
  type Model,
} from "./draft.ts";

const DAY = 86_400_000; // milliseconds
const MONTH = 365 / 12; // days

/** What a file says about one model. Batch jobs are kept apart, because they cost less. */
interface Usage {
  model: Model;
  names: Set<string>; // what the file calls it
  batch: boolean;
  requests: number;
  prompt: number; // tokens, including the cached ones
  cached: number;
  answer: number;
}

export interface Import {
  drafts: Draft[]; // the most expensive first
  findings: string; // what the user should know before they confirm
}

/** Splits CSV text into cells. A quoted cell can hold commas, quotes and line breaks. */
export function cells(text: string): string[][] {
  const rows: string[][] = [];
  let row: string[] = [];
  let cell = "";
  let quoted = false;
  for (let at = 0; at < text.length; at++) {
    const char = text[at] as string;
    if (char === '"') {
      if (quoted && text[at + 1] === '"') {
        cell += char;
        at++;
      } else quoted = !quoted;
    } else if (quoted || !",\r\n".includes(char)) {
      cell += char;
    } else if (char !== "\r") {
      row.push(cell);
      cell = "";
      if (char === "\n") {
        rows.push(row);
        row = [];
      }
    }
  }
  rows.push([...row, cell]);
  return rows.filter((row) => row.some((cell) => cell.trim()));
}

/** Reads a file. Throws an error with a message for the user if we cannot use it. */
export function readUsage(text: string, catalogue: Catalogue): Import {
  const [titles = [], ...rows] = cells(text);
  if (!titles.length) throw new Error("This file is empty.");

  const names = titles.map((title) =>
    title.toLowerCase().replace(/[^a-z0-9]+/g, "_"),
  );
  const where = (name: RegExp) =>
    names.flatMap((title, column) => (name.test(title) ? column : []));

  // Neither provider documents these columns. ARCHITECTURE.md says where they come from.
  const [model = -1] = where(/^_?model(_version)?$/);
  const [date = -1] = where(/^_?(start_time_iso|usage_date.*)$/);
  const batch = where(/^(batch|usage_type|service_tier)$/);
  const requests = where(/^num_model_requests$/);
  // Claude splits a prompt into parts, which all have this in their name. OpenAI has one
  // column with this name for the whole prompt, and repeats the cached part in another.
  const prompt = where(/input_tokens/);
  const cached = where(/input_cached_tokens|cache_read/);
  const answer = where(/output_tokens/);

  if (model < 0 || !prompt.length || !answer.length)
    throw new Error(
      "We do not know this file. Choose the usage CSV from your OpenAI or Claude console, just as you downloaded it.",
    );
  if (rows.length && rows.every((row) => !row[model]?.trim()))
    throw new Error(
      "This file does not say which models you used. Group the usage by model, then export it again.",
    );

  const known = new Map<string, Usage>();
  const unknown = new Map<string, number>(); // tokens for each name
  let first = Number.POSITIVE_INFINITY;
  let last = Number.NEGATIVE_INFINITY;
  let tokens = 0;
  for (const row of rows) {
    const sum = (columns: number[]) =>
      columns.reduce((total, column) => total + count(row[column]), 0);
    const day = toDay(row[date]);
    if (day < first) first = day;
    if (day > last) last = day;

    const used = {
      requests: sum(requests),
      prompt: sum(prompt),
      cached: sum(cached),
      answer: sum(answer),
    };
    const size = used.prompt + used.answer;
    if (!size) continue;
    tokens += size;

    const name = row[model]?.trim() || "rows without a model";
    const match = find(name, catalogue.models);
    if (!match) {
      unknown.set(name, (unknown.get(name) ?? 0) + size);
      continue;
    }
    // Flex requests are slower and cost as much as batch jobs.
    const cheap = batch.some((column) =>
      /^true$|batch|flex/i.test(row[column] ?? ""),
    );
    const key = `${match.id} ${cheap}`;
    const usage = known.get(key) ?? {
      model: match,
      names: new Set(),
      batch: cheap,
      requests: 0,
      prompt: 0,
      cached: 0,
      answer: 0,
    };
    usage.names.add(name);
    usage.requests += used.requests;
    usage.prompt += used.prompt;
    usage.cached += used.cached;
    usage.answer += used.answer;
    known.set(key, usage);
  }

  const missing = [...unknown].sort((a, b) => b[1] - a[1]);
  if (!known.size)
    throw new Error(
      missing.length
        ? `We have no prices for the models in this file: ${list(missing.map(([name]) => name))}.`
        : "This file has no usage in it. Export a period in which you used the API.",
    );

  const cost = ({ model, prompt, answer }: Usage) =>
    prompt * model.input + answer * model.output;
  const all = [...known.values()].sort((a, b) => cost(b) - cost(a));
  const used = all.slice(0, catalogue.most);
  const rest = all.slice(catalogue.most);

  const days = last - first + 1;
  // A calendar month counts as one, so that the numbers match the user's own bill.
  const scale = days > 0 && (days < 28 || days > 31) ? MONTH / days : 1;
  const findings = [
    days > 0
      ? `Your file covers ${period(first, last)}${scale === 1 ? "" : ", which we scaled to a month"}.`
      : "Your file has no dates we can read, so we took it as one month.",
  ];
  if (used.some(({ requests }) => !requests))
    findings.push(
      "It does not say how many requests you made. Type that in, and we work out the tokens per request.",
    );
  if (missing.length) {
    const lost = missing.reduce((total, [, size]) => total + size, 0);
    findings.push(
      `We have no prices for ${list(missing.map(([name]) => name))}, so we left out ${Math.ceil((100 * lost) / tokens)}% of the tokens.`,
    );
  }
  if (rest.length)
    findings.push(
      `Only ${catalogue.most} workloads fit. We left out the cheapest: ${list(rest.map(({ model, batch }) => model.name + (batch ? " (batch)" : "")))}.`,
    );
  findings.push("Fields marked “our guess” are not in the file.");

  return {
    drafts: used.map((usage) => toDraft(usage, scale, days, catalogue)),
    findings: findings.join(" "),
  };
}

function toDraft(
  { model, names, batch, requests, prompt, cached, answer }: Usage,
  scale: number,
  days: number,
  catalogue: Catalogue,
): Draft {
  const marks: Draft["marks"] = { task: GUESS, requirement: GUESS };
  const notes: Draft["notes"] = { model: `From “${list(names)}”.` };
  const monthly: Draft["monthly"] = {};
  if (requests && scale !== 1) {
    marks.requests = "scaled to a month";
    notes.requests = `${whole(requests)} in ${days} ${days === 1 ? "day" : "days"}.`;
  }
  if (!requests) {
    monthly.input = prompt * scale;
    monthly.output = answer * scale;
    notes.requests = "Your file does not count them.";
    notes.input = `${whole(monthly.input)} a month in your file.`;
    notes.output = `${whole(monthly.output)} a month in your file.`;
  }
  // A prompt that repeats is not always found in the cache, so this is a lower limit.
  const repeated = prompt ? Math.floor((100 * cached) / prompt) : 0;
  marks.repeated = repeated ? "at least" : GUESS;
  if (repeated) notes.repeated = "This much came from the cache.";
  if (batch) notes.delay = "These already run at batch prices.";
  else marks.delay = GUESS;
  return clean(
    {
      model: model.id,
      requirement: "Good enough",
      requests: requests ? Math.round(requests * scale) : null,
      input: requests ? average(prompt, requests) : null,
      output: requests ? average(answer, requests) : null,
      repeated,
      delay: batch ? 100 : 0,
      batch_on: batch,
      // Claude caches only what you ask it to. OpenAI does it for everyone.
      caching_on: cached > 0 && model.provider === "Anthropic",
      marks,
      notes,
      monthly,
    },
    catalogue,
  );
}

/** The model a file means. It can name a dated version, such as gpt-4o-2024-08-06. */
function find(name: string, models: Model[]): Model | undefined {
  const plain = name
    .toLowerCase()
    .replace(/-(\d{8}|\d{4}-\d\d-\d\d|latest)$/, "");
  return models.find(
    (model) => plain === model.id || plain === model.name.toLowerCase(),
  );
}

/** An empty cell counts as zero. We do not guess what anything else could mean. */
function count(cell = ""): number {
  const value = Number(cell.replaceAll(",", ""));
  if (value >= 0) return value;
  throw new Error(`This file has “${cell}” where we expect a number.`);
}

/** The day of a date such as 2026-11-01T00:00:00Z, or NaN if it is written another way. */
function toDay(cell = ""): number {
  return /^\d{4}-\d\d-\d\d/.test(cell)
    ? Date.parse(cell.slice(0, 10)) / DAY
    : Number.NaN;
}

function period(first: number, last: number): string {
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "long",
    timeZone: "UTC",
  }).formatRange(first * DAY, last * DAY);
}

const whole = (value: number) => Math.round(value).toLocaleString("en-US");

/** “a, b and c”, or “a, b, c and 4 more”. */
function list(names: Iterable<string>): string {
  const all = [...new Set(names)];
  const shown =
    all.length > 4 ? [...all.slice(0, 3), `${all.length - 3} more`] : all;
  return new Intl.ListFormat("en-GB").format(shown);
}
