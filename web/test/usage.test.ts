import assert from "node:assert/strict";
import { test } from "node:test";
import { type Catalogue, divide, type Model } from "../src/draft.ts";
import { cells, readUsage } from "../src/usage.ts";

// The columns of the exports. The numbers are made up.
const OPENAI =
  "start_time_iso,project_name,api_key_name,model,batch,input_tokens,input_cached_tokens,output_tokens,num_model_requests";
const CLAUDE =
  "usage_date_utc,model_version,api_key,workspace,usage_type,context_window,usage_input_tokens_no_cache,usage_input_tokens_cache_write_5m,usage_input_tokens_cache_write_1h,usage_input_tokens_cache_read,usage_output_tokens,web_search_count,inference_geo,speed";

const names = ["Mini", "Pro", "Max", "Air", "Nano", "Base", "Plus", "Lite"];
const catalogue: Catalogue = {
  models: [
    model("gpt-big", "GPT Big", "OpenAI", 4, 20),
    model("gpt-big-mini", "GPT Big mini", "OpenAI", 0.1, 0.5),
    model("claude-mid-5-6", "Claude Mid 5.6", "Anthropic", 2, 10),
    ...names.map((name, at) => model(`x-${at}`, `X ${name}`, "Acme", at, at)),
  ],
  tasks: ["Chat", "Code"],
  requirements: ["Good enough", "Must stay frontier"],
  sample: {
    model: "gpt-big",
    task: "Chat",
    requirement: "Good enough",
    requests: 1,
    input: 1,
    output: 1,
    repeated: 0,
    delay: 0,
    caching_on: false,
    batch_on: false,
    routing_ok: false,
  },
  most: 8,
};

function model(
  id: string,
  name: string,
  provider: string,
  input: number,
  output: number,
): Model {
  return { id, name, provider, input, output, status: "current" };
}

const file = (...lines: string[]) => lines.join("\n");
const read = (...lines: string[]) => readUsage(file(...lines), catalogue);

/** One OpenAI row per model for a day in November. */
function day(date: number, model: string, tokens = "1000,0,100", count = 10) {
  const start = `2026-11-${String(date).padStart(2, "0")}T00:00:00Z`;
  return `${start},bot,key,${model},false,${tokens},${count}`;
}

test("an OpenAI export becomes one workload per model, with batch jobs apart", () => {
  const { drafts, findings } = read(
    OPENAI,
    "2026-11-01T00:00:00Z,bot,key,gpt-big-2026-08-06,false,2000000,1000000,200000,1000",
    "2026-11-01T00:00:00Z,tags,key,gpt-big-mini,true,900000,0,20000,3000",
    "2026-11-30T00:00:00Z,bot,key,gpt-big,false,1000000,480000,100000,500",
    "2026-11-30T00:00:00Z,app,key,gpt-big-mini,false,5000,0,70,50",
  );
  const [chat, tags, app, ...more] = drafts;
  assert.equal(more.length, 0);
  assert.deepEqual(
    [chat?.model, chat?.requests, chat?.input, chat?.output],
    ["gpt-big", 1500, 2000, 200],
  );
  // 1.48 of 3 million prompt tokens were cached. That is 49.3%, so at least 49%.
  assert.deepEqual([chat?.repeated, chat?.marks.repeated], [49, "at least"]);
  assert.equal(chat?.notes.model, "From “gpt-big-2026-08-06 and gpt-big”.");
  assert.equal(chat?.caching_on, false); // OpenAI caches by itself
  assert.deepEqual([tags?.batch_on, tags?.delay], [true, 100]);
  assert.deepEqual([tags?.input, tags?.output], [300, 6.7]);
  assert.deepEqual([app?.batch_on, app?.delay], [false, 0]);
  assert.match(findings, /^Your file covers 1\s?–\s?30 November 2026\. Fields/);
});

test("what an export cannot know is marked as our guess", () => {
  const { marks } = read(OPENAI, day(1, "gpt-big")).drafts[0] ?? {};
  assert.deepEqual(marks, {
    task: "our guess",
    requirement: "our guess",
    repeated: "our guess",
    delay: "our guess",
    requests: "scaled to a month",
  });
});

test("part of a month is scaled up, and a longer file down", () => {
  const two = read(OPENAI, day(1, "gpt-big"), day(10, "gpt-big"));
  // 20 requests in 10 days are 60.8 in a month of 30.4 days.
  assert.equal(two.drafts[0]?.requests, 61);
  assert.equal(two.drafts[0]?.input, 100);
  assert.equal(two.drafts[0]?.notes.requests, "20 in 10 days.");
  assert.match(
    two.findings,
    / 1\s?–\s?10 November 2026, which we scaled to a month\./,
  );

  const [row] = [day(1, "gpt-big", "1000,0,100", 1000)];
  const later = row.replace("2026-11-01", "2026-12-31");
  const long = read(OPENAI, row, later); // 2,000 in 61 days
  assert.equal(long.drafts[0]?.requests, 997);
});

test("a Claude export has no request count, so tokens wait for the user's number", () => {
  const { drafts, findings } = read(
    CLAUDE,
    "2026-11-01 00:00,claude-mid-5-6,key,Default,standard,≤ 200k,400000,100000,0,1500000,90000,0,global,standard",
    "2026-11-30 00:00,claude-mid-5-6,key,Default,standard,≤ 200k,400000,0,100000,1500000,110000,0,global,standard",
  );
  const [draft] = drafts;
  assert.ok(draft);
  assert.equal(draft.requests, null);
  assert.equal(draft.input, null);
  assert.deepEqual(draft.monthly, { input: 4_000_000, output: 200_000 });
  assert.deepEqual([draft.repeated, draft.caching_on], [75, true]);
  assert.match(findings, /does not say how many requests/);

  draft.requests = 1600;
  divide(draft);
  assert.deepEqual([draft.input, draft.output], [2500, 125]);
  draft.requests = null;
  divide(draft);
  assert.deepEqual([draft.input, draft.output], [null, null]);
});

test("models we have no price for are named, with their share of the tokens", () => {
  const { drafts, findings } = read(
    OPENAI,
    day(1, "gpt-big", "8000,0,1000"),
    day(1, "gpt-big-mini-audio", "400,0,100"),
    day(1, "embed-3", "500,0,0"),
  );
  assert.equal(drafts.length, 1);
  assert.match(
    findings,
    /no prices for gpt-big-mini-audio and embed-3, so we left out 10% of the tokens/,
  );
});

test("the most expensive workloads are kept when a file has too many", () => {
  const rows = catalogue.models.map(({ id }) => day(1, id));
  const { drafts, findings } = read(OPENAI, ...rows);
  assert.equal(drafts.length, 8);
  assert.equal(drafts[0]?.model, "x-7");
  assert.match(
    findings,
    /Only 8 workloads fit\. We left out the cheapest: X Pro, GPT Big mini and X Mini\./,
  );
});

test("quotes, a byte order mark and Windows line ends are read correctly", () => {
  assert.deepEqual(cells('a,"b, ""c""\nd",\r\n\r\n"",e'), [
    ["a", 'b, "c"\nd', ""],
    ["", "e"],
  ]);
  const { drafts } = readUsage(
    `\uFEFF"start_time_iso","model","input_tokens","output_tokens","num_model_requests"\r\n"2026-11-01T00:00:00Z","gpt-big","1,000","100","10"\r\n`,
    catalogue,
  );
  assert.equal(drafts[0]?.input, 100);
});

test("a file without dates counts as one month, and says so", () => {
  const { drafts, findings } = read(
    "model,input_tokens,output_tokens,num_model_requests",
    "gpt-big,1000,100,10",
  );
  assert.equal(drafts[0]?.requests, 10);
  assert.match(findings, /no dates we can read, so we took it as one month/);
});

test("a file we cannot use says what to do instead", () => {
  const refused: [string, RegExp][] = [
    ["", /empty/],
    ["Date,Amount\n1 May,12", /do not know this file/],
    ["PK\u0003\u0004\u0000\u0001", /do not know this file/],
    [OPENAI, /no usage in it/],
    [file(OPENAI, day(1, "gpt-big", "0,0,0", 0)), /no usage in it/],
    [file(OPENAI, day(1, "")), /Group the usage by model/],
    [file(OPENAI, day(1, "embed-3")), /no prices for .* embed-3/],
    [file(OPENAI, day(1, "gpt-big", "many,0,1")), /“many” where we expect/],
    [file(OPENAI, day(1, "gpt-big", "-5,0,1")), /“-5” where we expect/],
  ];
  for (const [text, message] of refused)
    assert.throws(() => readUsage(text, catalogue), { message });
});
