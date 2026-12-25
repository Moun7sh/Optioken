let pending = read("pending", false);
let scenarios = read("scenarios", []);
const compact = new Intl.NumberFormat("en-US", {
  notation: "compact",
  maximumFractionDigits: 2,
});
function totals(rows) {
  let input = 0,
    output = 0,
    volume = 0,
    tokens = 0;
  for (const row of rows) {
    const [, a, b] = models[row.model];
    volume += row.requests;
    tokens += row.requests * (row.input + row.output);
    input += (row.input * row.requests * a) / 1e6;
    output += (row.output * row.requests * b) / 1e6;
  }
  return { volume, tokens, input, amount: input + output };
}
function update() {
  const valid = $("calc").matches(":valid") && !pending;
  $("review").hidden = !pending;
  $("store").disabled = $("generate").disabled = pending;
  const info = valid ? totals(lines) : null;
  $("spend").textContent = valid ? money(info.amount) : "—";
  $("volume").textContent = valid ? compact.format(info.volume) : "—";
  $("tokens").textContent = valid ? compact.format(info.tokens) : "—";
  const percent = valid ? Math.round((info.input / info.amount) * 100) : 0;
  $("distribution").textContent = valid
    ? "Input " + percent + "%  /  Output " + (100 - percent) + "%"
    : pending
      ? "Awaiting review"
      : "Complete all fields";
  $("split").firstChild.style.width = percent + "%";
  $("split").lastChild.style.width = (valid ? 100 - percent : 0) + "%";
}
$("accept").onclick = () => {
  if (!$("calc").reportValidity()) return;
  pending = false;
  save();
  notify("Workloads confirmed");
};
function entry(parent, name, caption, actions) {
  const row = document.createElement("article"),
    heading = document.createElement("b"),
    desc = document.createElement("small"),
    bar = document.createElement("div");
  heading.textContent = name;
  desc.textContent = caption;
  bar.className = "row";
  row.append(heading, document.createElement("br"), desc, bar);
  for (const [label, fn] of actions) {
    const btn = document.createElement("button");
    btn.className = "link";
    btn.textContent = label;
    btn.onclick = fn;
    bar.append(btn);
  }
  parent.append(row);
}
for (const p of new Set(Object.values(models).map((r) => r[0])))
  $("provider").add(new Option(p, p));
$("sort").value = read("sort", "1");
function filter() {
  const term = $("query").value.trim().toLowerCase(),
    provider = $("provider").value,
    key = Number($("sort").value);
  const matches = Object.keys(models).filter(
    (n) =>
      (!provider || models[n][0] === provider) &&
      (models[n][0] + " " + n).toLowerCase().includes(term),
  );
  matches.sort(
    (a, b) => (key ? models[a][key] - models[b][key] : 0) || a.localeCompare(b),
  );
  $("results").replaceChildren();
  $("count").textContent = matches.length
    ? matches.length + " models"
    : "No models found. Clear the search or change provider.";
  for (const n of matches) {
    const [p, a, b] = models[n];
    entry(
      $("results"),
      n,
      p + " · " + money(a) + " in / " + money(b) + " out",
      [
        [
          "Use model →",
          () => {
            const field =
              $("items").children[Number($("target").value)].querySelector(
                "select",
              );
            field.value = n;
            field.dispatchEvent(new Event("input"));
            $("modelsDialog").close();
            field.focus();
            notify("Selected " + n);
          },
        ],
      ],
    );
  }
}
$("query").oninput = $("provider").onchange = filter;
$("sort").onchange = () => {
  write("sort", $("sort").value);
  filter();
};
$("catalog").onclick = () => {
  $("target").replaceChildren(
    ...lines.map((l, i) => new Option(i + 1 + " · " + l.model, i)),
  );
  filter();
  $("modelsDialog").showModal();
  $("query").focus();
};
$("store").onclick = () => {
  if ($("calc").reportValidity()) {
    $("nameForm").reset();
    $("naming").showModal();
    $("titleBox").focus();
  }
};
$("nameForm").onsubmit = (e) => {
  e.preventDefault();
  const next = [
    { name: $("titleBox").value.trim(), rows: structuredClone(lines) },
    ...scenarios,
  ];
  $("naming").close();
  if (write("scenarios", next)) {
    scenarios = next;
    notify("Scenario saved on this device");
  }
};
$("library").onclick = () => {
  const list = $("entries");
  list.replaceChildren();
  if (!scenarios.length)
    list.textContent =
      "No saved scenarios yet. Save your first workload to compare costs.";
  scenarios.forEach(({ name, rows }, index) => {
    const amount = totals(rows).amount;
    const diff =
      pending || !$("calc").matches(":valid")
        ? ""
        : " · " + money(amount - totals(lines).amount) + " vs draft";
    entry(
      list,
      name,
      rows.length + " workloads · " + money(amount) + "/mo" + diff,
      [
        [
          "Restore",
          async () => {
            if (
              !(await verify(
                "Replace your current draft with “" + name + "”?",
                "Restore",
              ))
            )
              return;
            lines = structuredClone(rows);
            pending = false;
            draw();
            $("saved").close();
            notify("Scenario restored");
          },
        ],
        [
          "Delete",
          async () => {
            if (
              !(await verify(
                "Delete “" + name + "” from this device?",
                "Delete",
              ))
            )
              return;
            const next = scenarios.filter((_, i) => i !== index);
            $("saved").close();
            if (write("scenarios", next)) {
              scenarios = next;
              notify("Scenario deleted");
            }
          },
        ],
      ],
    );
  });
  $("saved").showModal();
};
