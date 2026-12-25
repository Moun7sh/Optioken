import assert from "node:assert/strict";
import { test } from "node:test";
import {
  type Catalogue,
  clean,
  EXAMPLE,
  example,
  type Line,
  toLine,
  totals,
} from "../src/draft.ts";

const sample: Line = {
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
};
const catalogue: Catalogue = {
  models: [model("big", "Big 1", 4, 20), model("small", "Small 1", 0.1, 0.5)],
  tasks: ["Chat", "Code"],
  requirements: ["Good enough", "Must stay frontier"],
  sample,
  most: 8,
};

function model(id: string, name: string, input: number, output: number) {
  const status = "current" as const;
  return { id, name, provider: "Acme", input, output, status };
}

test("a saved draft comes back unchanged", () => {
  const draft = {
    ...sample,
    marks: { input: "our guess" },
    notes: {},
    monthly: {},
  };
  assert.deepEqual(clean(JSON.parse(JSON.stringify(draft)), catalogue), draft);
});

test("drafts from older versions named models instead of using their id", () => {
  const old = { ...sample, model: "Small 1", inferred: ["input"] };
  assert.equal(clean(old, catalogue).model, "small");
});

test("values we cannot use become empty, never a wrong number", () => {
  const broken = {
    model: "gone",
    task: "Poetry",
    requests: -1,
    input: "2000",
    output: Number.NaN,
    repeated: null,
    caching_on: "yes",
  };
  const draft = clean(broken, catalogue);
  assert.equal(draft.model, "");
  assert.equal(draft.task, "Chat");
  for (const field of ["requests", "input", "output", "repeated"] as const)
    assert.equal(draft[field], null);
  assert.equal(draft.caching_on, false);
});

test("something that is not a draft at all is survivable", () => {
  for (const junk of [null, undefined, 7, "text", []])
    assert.equal(clean(junk, catalogue).model, "");
});

test("every value of the example is marked as ours", () => {
  const { marks } = example(catalogue);
  assert.equal(Object.keys(marks).length, 8);
  assert.ok(Object.values(marks).every((mark) => mark === EXAMPLE));
});

test("our notes about a draft are not sent to the server", () => {
  assert.deepEqual(toLine(example(catalogue)), sample);
});

test("totals add up requests, tokens and list prices", () => {
  // 1,000 x 2,000 tokens at $4 is $8, and 1,000 x 500 at $20 is $10.
  assert.deepEqual(totals([sample], catalogue.models), {
    requests: 1000,
    tokens: 2_500_000,
    input: 8,
    output: 10,
  });
  const small = { ...sample, model: "small" };
  assert.equal(totals([sample, small], catalogue.models)?.requests, 2000);
});

test("there is no total while a value is missing", () => {
  for (const gap of [{ requests: null }, { output: null }, { model: "" }]) {
    const lines = [sample, { ...sample, ...gap }];
    assert.equal(totals(lines, catalogue.models), null);
  }
  const idle = { ...sample, requests: 0 };
  assert.equal(totals([idle], catalogue.models)?.input, 0);
});
