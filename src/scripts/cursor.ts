// Minimal custom cursor: one small dot that tracks the pointer exactly and
// grows a little over things you can click.
import { finePointer, pointer, recruiterMode } from './core';

export function initCursor() {
  if (!finePointer() || recruiterMode()) return;
  const dot = document.getElementById('cursor-dot');
  if (!dot) return;
  document.documentElement.classList.add('has-cursor');

  window.addEventListener('pointermove', () => dot.classList.add('on'));
  document.documentElement.addEventListener('pointerleave', () => dot.classList.remove('on'));
  window.addEventListener('pointerdown', () => dot.classList.add('down'));
  window.addEventListener('pointerup', () => dot.classList.remove('down'));

  document.addEventListener('pointerover', (e) => {
    const t = e.target as Element;
    dot.classList.toggle('hover', !!t.closest('a, button, [role="button"], [data-hover], [data-cursor], label, summary'));
    // Typing fields keep the normal text cursor.
    dot.classList.toggle('typing', !!t.closest('input, textarea, [contenteditable="true"]'));
  });

  const loop = () => {
    dot.style.transform = `translate3d(${pointer.x}px, ${pointer.y}px, 0)`;
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}
