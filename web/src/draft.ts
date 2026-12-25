/** Workloads as the form holds them: possibly incomplete, possibly filled in by us. */

export interface Model {
  id: string;
  name: string;
  provider: string;
  input: number;
  output: number;
  status: "current" | "preview" | "older";
}

export interface Catalogue {
  models: Model[];
  tasks: string[];
  requirements: string[];
  sample: Line;
  most: number; // workloads per report
}

const NUMBERS = ["requests", "input", "output", "repeated", "delay"] as const;
const TICKS = ["caching_on", "batch_on", "routing_ok"] as const;

type NumberField = (typeof NUMBERS)[number];
type Tick = (typeof TICKS)[number];

/** What we send to the server. A number is null while its field is empty. */
export type Line = {
  model: string;
  task: string;
  requirement: string;
} & Record<NumberField, number | null> &
  Record<Tick, boolean>;

export type Field = keyof Line;

export type Draft = Line & {
  marks: Record<string, string>; // values that are not the user's own, and why
  notes: Record<string, string>; // where a value comes from, in a sentence
  // Tokens a month from a file that does not count requests, see divide().
  monthly: { input?: number; output?: number };
};

export const EXAMPLE = "example";
export const GUESS = "our guess";

export function isNumberField(field: string): field is NumberField {
  return (NUMBERS as readonly string[]).includes(field);
}

/** Turns anything, such as a draft saved by an older version, into a draft we can show. */
export function clean(raw: unknown, catalogue: Catalogue): Draft {
  const from = (typeof raw === "object" && raw ? raw : {}) as Record<
    string,
    unknown
  >;
  // Older versions saved the name of a model instead of its id.
  const model = catalogue.models.find(
    ({ id, name }) => from.model === id || from.model === name,
  );
  const draft = {
    model: model?.id ?? "",
    task: oneOf(catalogue.tasks, from.task, catalogue.sample.task),
    requirement: oneOf(
      catalogue.requirements,
      from.requirement,
      catalogue.sample.requirement,
    ),
    marks: { ...(from.marks as Draft["marks"] | undefined) },
    notes: { ...(from.notes as Draft["notes"] | undefined) },
    monthly: { ...(from.monthly as Draft["monthly"] | undefined) },
  } as Draft;
  for (const field of NUMBERS) {
    const value = from[field];
    draft[field] =
      typeof value === "number" && Number.isFinite(value) && value >= 0
        ? value
        : null;
  }
  for (const field of TICKS) draft[field] = from[field] === true;
  return draft;
}

/** Our example workload, with every value marked as one. */
export function example(catalogue: Catalogue): Draft {
  const fields = ["model", "task", "requirement", ...NUMBERS];
  const marks = Object.fromEntries(fields.map((field) => [field, EXAMPLE]));
  return clean({ ...catalogue.sample, marks }, catalogue);
}

function oneOf(allowed: string[], value: unknown, otherwise: string): string {
  return allowed.find((item) => item === value) ?? otherwise;
}

/** The workload without our notes about where its values came from. */
export function toLine(draft: Draft): Line {
  const { marks: _, notes: __, monthly: ___, ...line } = draft;
  return line;
}

/** Tokens per request. A small average keeps one decimal: 1.4 is far from 1. */
export function average(tokens: number, requests: number): number {
  const each = tokens / requests;
  return each < 100 ? Math.round(each * 10) / 10 : Math.round(each);
}

/** Splits the tokens of a month over the requests, once the user has typed those. */
export function divide(draft: Draft): void {
  for (const field of ["input", "output"] as const) {
    const tokens = draft.monthly[field];
    if (tokens !== undefined)
      draft[field] = draft.requests ? average(tokens, draft.requests) : null;
  }
}

export interface Totals {
  requests: number;
  tokens: number;
  input: number; // dollars a month at list price
  output: number;
}

/** Adds up complete workloads. Returns null if a value is missing. */
export function totals(lines: Line[], models: Model[]): Totals | null {
  const sum = { requests: 0, tokens: 0, input: 0, output: 0 };
  for (const line of lines) {
    const model = models.find(({ id }) => id === line.model);
    const { requests, input, output } = line;
    if (!model || requests === null || input === null || output === null)
      return null;
    sum.requests += requests;
    sum.tokens += requests * (input + output);
    sum.input += (requests * input * model.input) / 1e6;
    sum.output += (requests * output * model.output) / 1e6;
  }
  return sum;
}
