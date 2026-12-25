import type { Line } from "./draft.ts";

export interface Report {
  work: { lines: Line[]; providers: string[] };
  rows: Row[];
}

export interface Row {
  work: Line;
  name: string;
  new_name: string;
  start: number;
  cost: number;
  save: number;
  steps: { lever: string; saving: number }[];
}

/** One line per workload. Amounts are dollars a month unless a header says otherwise. */
export function toCsv({ rows }: Report): string {
  const columns: [string, (row: Row) => string | number | null][] = [
    ["Task", (row) => row.work.task],
    ["Current model", (row) => row.name],
    ["Requests a month", (row) => row.work.requests],
    ["Prompt tokens", (row) => row.work.input],
    ["Answer tokens", (row) => row.work.output],
    ["Repeated prompt %", (row) => row.work.repeated],
    ["Can wait a day %", (row) => row.work.delay],
    ["Quality needed", (row) => row.work.requirement],
    ["Recommended model", (row) => row.new_name],
    ["Current cost", (row) => row.start],
    ["Optimised cost", (row) => row.cost],
    ["Saving", (row) => row.save],
    ["Saving a year", (row) => Math.round(row.save * 1200) / 100],
    ...(rows[0]?.steps ?? []).map(
      ({ lever }, index): [string, (row: Row) => number] => [
        `Saved by ${lever.toLowerCase()}`,
        (row) => row.steps[index]?.saving ?? 0,
      ],
    ),
  ];
  const lines = [
    columns.map(([title]) => title),
    ...rows.map((row) => columns.map(([, value]) => value(row))),
  ];
  return lines
    .map((line) =>
      line
        .map((cell) => `"${String(cell ?? "").replaceAll('"', '""')}"`)
        .join(","),
    )
    .join("\r\n");
}
