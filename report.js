$("print").onclick = () => window.print();
$("export").onclick = () => {
  const data = [
    [
      "Task",
      "Current model",
      "Requests",
      "Input",
      "Output",
      "Quality",
      "Repeated %",
      "Delay %",
      "Recommended",
      "Current USD",
      "Optimized USD",
      "Monthly savings USD",
      "Annual savings USD",
      "Switch",
      "Cache",
      "Batch",
      "Route",
    ],
  ];
  for (const row of snapshot.rows) {
    const w = row.work;
    data.push([
      w.task,
      w.model,
      w.requests,
      w.input,
      w.output,
      w.requirement,
      w.repeated,
      w.delay,
      row.name,
      ...[
        row.start,
        row.cost,
        row.start - row.cost,
        12 * (row.start - row.cost),
        ...row.changes,
      ].map((v) => v.toFixed(6)),
    ]);
  }
  const csv = data
    .map((r) =>
      r.map((v) => '"' + String(v).replaceAll('"', '""') + '"').join(","),
    )
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([csv], { type: "text/csv;charset=utf-8" }),
  );
  a.download = "TokenPilot-" + location.pathname.split("/").pop() + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  notify("CSV prepared");
};
