import assert from "node:assert/strict";
import { test } from "node:test";
import { type Row, toCsv } from "../src/csv.ts";
import { compact, money, price } from "../src/format.ts";

test("money shows cents only for small amounts", () => {
  assert.equal(money(1234.56), "$1,235");
  assert.equal(money(9.5), "$9.50");
  assert.equal(money(0), "$0.00");
});

test("list prices keep every decimal that matters", () => {
  assert.equal(price(4), "$4.00");
  assert.equal(price(1.1), "$1.10");
  assert.equal(price(0.075), "$0.075");
});

test("large counts are shortened", () => {
  assert.equal(compact(120_000), "120K");
  assert.equal(compact(6_083_333), "6.1M");
});

test("a report exports one line per workload, with a column per lever", () => {
  const row: Row = {
    work: {
      model: "big",
      requests: 1000,
      input: 2000,
      output: 500,
      task: "Chat",
      requirement: "Good enough",
      repeated: 50,
      delay: 0,
      caching_on: false,
      batch_on: false,
      routing_ok: false,
    },
    name: 'Big "1"',
    new_name: "Small 1",
    start: 18,
    cost: 0.45,
    save: 17.55,
    steps: [
      { lever: "Prompt caching", saving: 1.5 },
      { lever: "Model switch", saving: 16.05 },
    ],
  };
  const work = { lines: [row.work], providers: [] };
  const csv = toCsv({ work, rows: [row, row] });
  const [header = "", first = "", ...rest] = csv.split("\r\n");
  assert.equal(rest.length, 1);
  assert.ok(
    header.endsWith('"Saved by prompt caching","Saved by model switch"'),
  );
  assert.ok(first.startsWith('"Chat","Big ""1""","1000",'));
  assert.ok(first.endsWith('"17.55","210.6","1.5","16.05"'));
});
