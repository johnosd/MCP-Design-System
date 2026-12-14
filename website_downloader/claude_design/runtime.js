/* Claude catalog interactions, v1. Authored by the app; no external effects. */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  for (const list of document.querySelectorAll('[role="tablist"]')) {
    const tabs = [...list.querySelectorAll('[role="tab"][aria-controls]')];
    const enabled = tabs.filter(tab => !tab.disabled && tab.getAttribute('aria-disabled') !== 'true');
    function activate(selected, focus) {
      for (const tab of tabs) {
        const active = tab === selected;
        tab.setAttribute('aria-selected', String(active)); tab.tabIndex = active ? 0 : -1;
        const panel = byId(tab.getAttribute('aria-controls'));
        if (panel) panel.hidden = !active;
      }
      if (focus) selected?.focus();
    }
    for (const tab of enabled) {
      tab.addEventListener('click', () => activate(tab, false));
      tab.addEventListener('keydown', event => {
        const index = enabled.indexOf(tab);
        const next = {ArrowRight: (index + 1) % enabled.length, ArrowLeft: (index + enabled.length - 1) % enabled.length,
          Home: 0, End: enabled.length - 1}[event.key];
        if (next !== undefined) { event.preventDefault(); activate(enabled[next], true); }
      });
    }
    activate(enabled.find(tab => tab.getAttribute('aria-selected') === 'true') || enabled[0], false);
  }
  const openers = new WeakMap();
  for (const trigger of document.querySelectorAll('[data-ds-open]')) trigger.addEventListener('click', () => {
    const dialog = byId(trigger.getAttribute('data-ds-open'));
    if (dialog?.tagName === 'DIALOG' && !dialog.open) { openers.set(dialog, trigger); dialog.showModal(); }
  });
  for (const close of document.querySelectorAll('[data-ds-close]')) close.addEventListener('click', () => close.closest('dialog')?.close());
  for (const dialog of document.querySelectorAll('dialog')) dialog.addEventListener('close', () => openers.get(dialog)?.focus());
  const menus = [];
  for (const trigger of document.querySelectorAll('[data-ds-menu]')) {
    const menu = trigger.nextElementSibling;
    if (menu?.getAttribute('role') !== 'menu') continue;
    const items = [...menu.querySelectorAll('[role="menuitem"]')].filter(item => !item.disabled && item.getAttribute('aria-disabled') !== 'true');
    function toggle(open, focus = false) {
      menu.hidden = !open; trigger.setAttribute('aria-expanded', String(open));
      if (open && focus) items[0]?.focus();
    }
    toggle(false); menus.push({trigger, menu, toggle});
    trigger.addEventListener('click', () => toggle(menu.hidden));
    trigger.addEventListener('keydown', event => {
      if (event.key === 'ArrowDown') { event.preventDefault(); toggle(true, true); }
      if (event.key === 'Escape') toggle(false);
    });
    menu.addEventListener('keydown', event => {
      const current = items.indexOf(document.activeElement);
      if (event.key === 'Escape') { event.preventDefault(); toggle(false); trigger.focus(); }
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault(); items[(current + (event.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length]?.focus();
      }
    });
  }
  document.addEventListener('click', event => {
    for (const {trigger, menu, toggle} of menus) if (!menu.contains(event.target) && !trigger.contains(event.target)) toggle(false);
    const dismiss = event.target.closest('[data-ds-dismiss]');
    if (dismiss) { const notice = dismiss.closest('.notice'); if (notice) notice.hidden = true; }
    const anchor = event.target.closest('a[href]');
    if (anchor && !anchor.getAttribute('href').startsWith('#')) event.preventDefault();
  });
  document.addEventListener('submit', event => event.preventDefault());
})();
