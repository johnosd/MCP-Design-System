/* Accessible, local navigation. No request or operation is cancelled by a tab. */
(() => {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  function select(panelId, focus = false) {
    for (const tab of tabs) {
      const active = tab.getAttribute('aria-controls') === panelId;
      tab.setAttribute('aria-selected', String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
      if (active && focus) tab.focus();
    }
  }
  for (const [index, tab] of tabs.entries()) {
    tab.addEventListener('click', () => select(tab.getAttribute('aria-controls')));
    tab.addEventListener('keydown', event => {
      const next = {ArrowRight: (index + 1) % tabs.length,
        ArrowLeft: (index + tabs.length - 1) % tabs.length,
        Home: 0, End: tabs.length - 1}[event.key];
      if (next === undefined) return;
      event.preventDefault();
      select(tabs[next].getAttribute('aria-controls'), true);
    });
  }
  window.selectAppTab = name => select('panel-' + name);
})();
