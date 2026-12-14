/* Claude is invoked only by an explicit, consented action. */
(() => {
  const $ = id => document.getElementById(id);
  let availability = null, active = null, stream = null, timer = null;
  const api = (...args) => window.libraryUI.api(...args);
  function error(failure) {
    $('claudeProgressPanel').hidden = false; $('claudeProgress').textContent = failure.message;
    $('claudeCancel').hidden = true;
  }
  async function check() {
    try {
      availability = await api('/api/claude/status');
      const message = availability.available ? 'Claude Code ' + availability.version + ' disponível.' : availability.reason;
      $('claudeStatus').textContent = message; $('claudeAvailability').textContent = message;
      await window.libraryUI.invalidate();
    } catch (failure) { $('claudeStatus').textContent = failure.message; }
    return availability;
  }
  function addButton(card, label, callback, busy) {
    const button = document.createElement('button'); button.type = 'button'; button.className = 'secondary claude-action';
    button.textContent = label; button.disabled = busy || !availability?.available;
    button.dataset.action = 'claude'; button.dataset.id = card.dataset.itemId;
    button.title = availability?.reason || '';
    button.addEventListener('click', async () => {
      const menu = button.closest('.action-menu');
      if (menu) { menu.open = false; menu.querySelector('summary').focus({preventScroll: true}); }
      button.disabled = true;
      try { await callback(); } catch (failure) { error(failure); }
      finally { if (button.isConnected) button.disabled = busy || !availability?.available; }
    });
    (card.querySelector('.action-list') || card).append(button);
  }
  async function start(dsId) {
    window.activityUI?.begin('claude','claude','Preparando referências');
    try {
    const status = await check();
    if (!status?.available) throw new Error(status?.reason || 'Claude Code indisponível.');
    let consent = false;
    if (!status.consented) {
      consent = Boolean(await window.libraryUI.confirm('Enviar referências ao Claude',
        'Conteúdo do site, capturas visuais e catálogo serão enviados ao Claude Code local e consumirão o uso do seu plano. A referência ao vivo será coletada pelo app quando habilitada. Leia o conteúdo antes de autorizar.', false, 'Concordar e gerar'));
      if (!consent) { window.activityUI?.settle('claude'); return; }
    }
    const data = await api('/api/claude/design-systems/' + dsId, 'POST', consent ? {consent: true} : {});
    window.activityUI?.settle('claude',null,data.operation_id);
    availability.consented = true; $('claudeLogs').replaceChildren(); $('claudeResult').hidden = true;
    sessionStorage.setItem('claude-session', data.operation_id); resume(data.operation_id);
    await window.libraryUI.refresh();
    } catch (failure) { window.activityUI?.settle('claude',failure); throw failure; }
  }
  function progress(state) {
    window.activityUI?.update(active,state);
    $('claudeProgressPanel').hidden = false;
    $('claudeProgress').textContent = Math.round(state.elapsed_seconds || 0) + 's · ' + (state.stage || '') +
      (state.status === 'error' ? ' · ' + state.reason : state.status === 'cancelled' ? ' · Geração cancelada.' : '');
    $('claudeCancel').hidden = state.status !== 'processing';
  }
  async function poll() {
    clearTimeout(timer);
    try {
      const state = await api('/api/claude/operations/' + active); progress(state);
      if (state.status === 'processing') { timer = setTimeout(poll, 1500); return; }
      stream?.close();
      if (state.status === 'complete') {
        $('claudeResult').hidden = false; $('claudeOpen').href = state.open_url; $('claudeChanges').href = state.changes_url;
        $('claudeWarnings').replaceChildren();
        for (const warning of state.warnings || []) { const li = document.createElement('li'); li.textContent = warning.message; $('claudeWarnings').append(li); }
        const rows = (await api('/api/library/design-systems')).design_systems;
        const original = rows.find(row => row.id === state.ds_id);
        $('claudeOriginal').hidden = !original; if (original) $('claudeOriginal').href = original.open_url;
      }
      await window.libraryUI.invalidate();
    } catch (failure) {
      error(failure); stream?.close();
    }
  }
  function resume(identifier) {
    active = identifier; sessionStorage.setItem('claude-session', identifier); window.selectAppTab('design-systems');
    $('claudeProgressPanel').hidden = false; $('claudeResult').hidden = true;
    stream?.close(); stream = new EventSource('/api/claude/operations/' + identifier + '/events');
    stream.addEventListener('log', event => {
      const line = document.createElement('p'); line.className = 'log-entry'; line.textContent = event.data;
      $('claudeLogs').append(line); while ($('claudeLogs').childElementCount > 1000) $('claudeLogs').firstChild.remove();
    });
    stream.addEventListener('progress', event => progress(JSON.parse(event.data)));
    stream.addEventListener('done', () => { stream.close(); poll(); });
    poll();
  }
  $('claudeCancel').addEventListener('click', async () => {
    try { await api('/api/claude/operations/' + active, 'DELETE'); $('claudeProgress').textContent = 'Cancelamento solicitado; aguardando encerramento.'; }
    catch (failure) { error(failure); }
  });
  $('claudeCheck').addEventListener('click', check);
  window.claudeDesign = {start, resume, decorate(card, row) {
    if (row.source_item_id) addButton(card, row.claude ? 'Regerar versão do Claude' : 'Gerar versão do Claude', () => start(row.id), row.busy);
  }, decorateSite(card, row) {
    if (row.quality === 'incomplete') return;
    const existing = row.design_systems[0];
    if (!existing) return;
    addButton(card, existing ? 'Gerar versão do Claude' : 'Gerar catálogo para usar Claude', async () => {
      if (existing) return start(existing.id);
      if (await window.libraryUI.confirm('Gerar catálogo primeiro', 'A versão do Claude precisa do catálogo automático como referência. Gere o catálogo e depois escolha Gerar versão do Claude.', false, 'Gerar catálogo')) await window.libraryUI.generate(row.id);
    }, row.busy);
  }};
  check().then(async () => {
    const id = sessionStorage.getItem('claude-session');
    if (id) { const rows = (await api('/api/operations')).operations; if (rows.some(row => row.id === id && row.status === 'processing')) resume(id); }
  }).catch(error);
})();
