// Listing Desk V2 DOM Helpers, Toast Stack & Modals

export function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k === 'style' && typeof v === 'string') node.style.cssText = v;
    else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2), v);
    else if (k === 'checked' || k === 'disabled' || k === 'selected') node[k] = Boolean(v);
    else node.setAttribute(k, String(v));
  }
  for (const ch of children.flat(Infinity)) {
    if (ch === null || ch === undefined || ch === false) continue;
    node.append(typeof ch === 'string' || typeof ch === 'number' ? document.createTextNode(String(ch)) : ch);
  }
  return node;
}

export function showToast(message, { error = false, duration = 3800 } = {}) {
  const stack = document.getElementById('toast-stack');
  if (!stack) return;
  const item = el('div', { class: `toast${error ? ' error' : ''}`, text: message });
  stack.append(item);
  setTimeout(() => item.remove(), duration);
}

export function openDialog(contentNode) {
  const dlg = document.getElementById('ld2-dialog');
  if (!dlg) return;
  dlg.replaceChildren(contentNode);
  if (!dlg.open) dlg.showModal();
}

export function closeDialog() {
  const dlg = document.getElementById('ld2-dialog');
  if (dlg?.open) dlg.close();
}

export function formatBytes(bytes) {
  const n = Number(bytes || 0);
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}

export function formatDateDe(iso) {
  if (!iso) return '—';
  try {
    return new Date(iso).toLocaleDateString('de-DE');
  } catch {
    return iso;
  }
}

export function formatEur(val) {
  if (val === null || val === undefined || val === '') return '—';
  const num = Number(val);
  if (Number.isNaN(num)) return '—';
  return num.toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
}
