/** The report page: sharing, exporting, reusing the inputs and leaving contact details. */

import { type Report, toCsv } from "./csv.ts";
import { $, ask, busy, data, post, read, start, toast, write } from "./dom.ts";

start();

const report = data<Report>("report");
const id = location.pathname.split("/").pop() ?? "";

async function copy(text: string, done: string, blocked: string) {
  try {
    await navigator.clipboard.writeText(text);
    toast(done);
  } catch {
    toast(`Copying is blocked here. ${blocked}`);
  }
}
for (const button of document.querySelectorAll<HTMLElement>("#copy, .copy"))
  button.onclick = () =>
    copy(
      location.href.split("#")[0] ?? "",
      "Link copied.",
      "Copy the address from the address bar.",
    );

const code = $<HTMLTextAreaElement>("embed");
$("copy-embed").onclick = () => {
  code.select();
  copy(code.value, "Code copied.", "Press Ctrl+C or Cmd+C.");
};

$("print").onclick = () => window.print();

$("export").onclick = () => {
  const file = new Blob([toCsv(report)], { type: "text/csv;charset=utf-8" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(file);
  link.download = "optioken-report.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};

for (const button of document.querySelectorAll<HTMLElement>(".reuse"))
  button.onclick = async () => {
    const { lines, providers } = report.work;
    const draft = read("optioken");
    const same =
      Array.isArray(draft) &&
      draft.length === lines.length &&
      lines.every((line, index) =>
        Object.entries(line).every(
          ([key, value]) => draft[index][key] === value,
        ),
      );
    if (
      draft &&
      !same &&
      !(await ask("Replace the workloads in your calculator?", "Replace"))
    )
      return;
    write("optioken", lines);
    write("providers", providers);
    write("pending", false);
    location.href = `/?from=${id}#form`;
  };

const form = document.querySelector<HTMLFormElement>("#lead");
if (form)
  form.onsubmit = async (event) => {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(form));
    const wantsAlerts = form.dataset.alerts === "true" || "alerts" in values;
    const button = form.querySelector("button") as HTMLButtonElement;
    await busy(button, "Sending…", async () => {
      try {
        const answer = await post<{ message: string }>(`/lead/${id}`, {
          ...values,
          alerts: wantsAlerts,
          call: form.dataset.call === "true",
        });
        $("lead-result").textContent = answer.message;
      } catch (error) {
        $("lead-result").textContent = (error as Error).message;
      }
    });
  };
