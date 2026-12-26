/** Shows a report inside someone else's page. Nothing else of ours runs there. */

const tag = document.currentScript as HTMLScriptElement;
const id = encodeURIComponent(tag.dataset.report ?? "example");
const frame = document.createElement("iframe");
frame.src = new URL(`/embed/${id}`, tag.src).href;
frame.title = "An AI bill before and after, by Optioken";
frame.loading = "lazy";
Object.assign(frame.style, {
  display: "block",
  width: "100%",
  maxWidth: "640px",
  height: "260px",
  border: "0",
  borderRadius: "16px",
});
tag.after(frame);
