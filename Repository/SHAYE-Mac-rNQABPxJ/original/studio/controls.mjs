// Plain text nodes only. No draft fields are interpreted as HTML.
export function el(tag, props = {}, ...nodes) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...nodes.filter((v) => v != null));
  return node;
}
export const $ = (id) => document.getElementById(id);
export const box = (className, ...nodes) => el("div", { className }, ...nodes);
export const button = (text, onclick, props = {}) =>
  el("button", { type: "button", onclick, ...props }, text);
export const select = (label, items, value, change, id = "") =>
  el(
    "label",
    {},
    label,
    el(
      "select",
      {
        id,
        onchange: (e) => change(e.target.value),
      },
      ...items.map(([id, text]) =>
        el("option", { value: id, selected: id === value }, text),
      ),
    ),
  );
export function ask(question, detail, action) {
  const dialog = $("dialog");
  $("question").textContent = question;
  $("detail").textContent = detail;
  $("accept").textContent = action;
  dialog.returnValue = "";
  return new Promise((resolve) => {
    dialog.onclose = () => resolve(dialog.returnValue === "ok");
    dialog.showModal();
  });
}
