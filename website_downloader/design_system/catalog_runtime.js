(() => {
  'use strict';
  // Catalog runtime: the only script of design-system.html. It never runs a script of the captured site;
  // it wires the derived samples (modal, tabs, dropdown, notice) and keeps every sample inert for navigation.
  const openers = new WeakMap();

  const items = (root, selector) => Array.from(root.querySelectorAll(selector));
  const closeMenu = (menu, restore) => {
    if (!menu || menu.hidden) return;
    const trigger = menu.previousElementSibling;
    menu.hidden = true;
    if (trigger) {
      trigger.setAttribute('aria-expanded', 'false');
      if (restore) trigger.focus();
    }
  };

  function selectTab(tab, focus) {
    const root = tab.getRootNode();
    const list = tab.closest('[role="tablist"]');
    if (!list) return;
    items(list, '[role="tab"]').forEach((other) => {
      const on = other === tab;
      other.setAttribute('aria-selected', String(on));
      other.tabIndex = on ? 0 : -1;
      const panel = root.getElementById(other.getAttribute('aria-controls') || '');
      if (panel) panel.hidden = !on;
    });
    if (focus) tab.focus();
  }

  function onTabKey(event, tab) {
    const tabs = items(tab.closest('[role="tablist"]'), '[role="tab"]:not([disabled])');
    const at = tabs.indexOf(tab);
    const next = { ArrowRight: tabs[(at + 1) % tabs.length], ArrowLeft: tabs[(at - 1 + tabs.length) % tabs.length], Home: tabs[0], End: tabs[tabs.length - 1] }[event.key];
    if (next) {
      event.preventDefault();
      selectTab(next, true);
    }
  }

  function openMenu(trigger, focusFirst) {
    const menu = trigger.nextElementSibling;
    if (!menu) return;
    menu.hidden = false;
    trigger.setAttribute('aria-expanded', 'true');
    if (focusFirst) {
      const first = menu.querySelector('[role="menuitem"]');
      if (first) first.focus();
    }
  }

  function onMenuKey(event, item) {
    const menu = item.closest('[role="menu"]');
    const entries = items(menu, '[role="menuitem"]');
    const at = entries.indexOf(item);
    if (event.key === 'Escape') {
      event.preventDefault();
      closeMenu(menu, true);
      return;
    }
    if (event.key === 'Tab') {
      closeMenu(menu, false);
      return;
    }
    const next = { ArrowDown: entries[(at + 1) % entries.length], ArrowUp: entries[(at - 1 + entries.length) % entries.length], Home: entries[0], End: entries[entries.length - 1] }[event.key];
    if (next) {
      event.preventDefault();
      next.focus();
    }
  }

  function wire(root) {
    root.addEventListener('click', (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (!target) return;
      if (target.closest('a[href], form')) event.preventDefault();
      const open = target.closest('[data-ds-open]');
      if (open) {
        const dialog = root.querySelector('dialog');
        if (dialog && !dialog.open) {
          openers.set(dialog, open);
          dialog.showModal();
        }
        return;
      }
      if (target.closest('[data-ds-close]')) {
        const dialog = target.closest('dialog');
        if (dialog) dialog.close();
        return;
      }
      const tab = target.closest('[role="tab"]');
      if (tab && !tab.disabled) {
        selectTab(tab, false);
        return;
      }
      const trigger = target.closest('[data-ds-menu]');
      if (trigger) {
        const menu = trigger.nextElementSibling;
        if (menu && menu.hidden) openMenu(trigger, false);
        else closeMenu(menu, false);
        return;
      }
      const choice = target.closest('[role="menuitem"]');
      if (choice) {
        closeMenu(choice.closest('[role="menu"]'), true);
        return;
      }
      if (target.closest('[data-ds-dismiss]')) {
        const notice = target.closest('.notice');
        const show = root.querySelector('[data-ds-show]');
        if (notice) notice.hidden = true;
        if (show) {
          show.hidden = false;
          show.focus();
        }
        return;
      }
      if (target.closest('[data-ds-show]')) {
        const notice = root.querySelector('.notice');
        const show = target.closest('[data-ds-show]');
        if (notice) notice.hidden = false;
        show.hidden = true;
        const close = root.querySelector('[data-ds-dismiss]');
        if (close) close.focus();
      }
    });
    root.addEventListener('keydown', (event) => {
      const target = event.target instanceof Element ? event.target : null;
      if (!target) return;
      const tab = target.closest('[role="tab"]');
      if (tab) {
        onTabKey(event, tab);
        return;
      }
      const trigger = target.closest('[data-ds-menu]');
      if (trigger && (event.key === 'ArrowDown' || event.key === 'ArrowUp')) {
        event.preventDefault();
        openMenu(trigger, true);
        return;
      }
      const item = target.closest('[role="menuitem"]');
      if (item) onMenuKey(event, item);
    });
    root.addEventListener('submit', (event) => event.preventDefault());
    items(root, 'dialog').forEach((dialog) => {
      dialog.addEventListener('close', () => {
        const opener = openers.get(dialog);
        if (opener) opener.focus();
      });
    });
  }

  const samples = Array.from(document.querySelectorAll('[data-ds-sample]'));
  samples.forEach((host) => {
    if (host.shadowRoot) wire(host.shadowRoot);
  });
  document.addEventListener('click', (event) => {
    const path = event.composedPath();
    samples.forEach((host) => {
      const root = host.shadowRoot;
      if (!root) return;
      items(root, '[role="menu"]:not([hidden])').forEach((menu) => {
        if (!path.includes(menu) && !path.includes(menu.previousElementSibling)) closeMenu(menu, false);
      });
    });
  });
  document.documentElement.setAttribute('data-ds-ready', '');
})();
