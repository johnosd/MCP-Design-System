/* Inventory controls use server-owned ids; captured text is never interpreted as markup. */
(() => {
  const $ = id => document.getElementById(id);
  const kinds = {generated: 'Gerado', legacy: 'Antigo', composed: 'Composto'};
  const qualities = {complete: 'Completa', partial: 'Parcial', unknown: 'Sem avaliação', incomplete: 'Publicação interrompida'};
  let siteRows = [], dsRows = [], sitesSignature = '', dsSignature = '';
  let siteLimit = 6, dsLimit = 6;
  let renderVersion = 0;
  let generating = false;
  const renderedRows = new WeakMap();
  function node(tag, text, className) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    if (className) element.className = className;
    return element;
  }
  function link(text, url) {
    const element = node('a', text);
    try {
      const parsed = new URL(url, location.href);
      if (!['http:', 'https:'].includes(parsed.protocol)) return node('span', text);
      element.href = parsed.href; element.target = '_blank'; element.rel = 'noopener';
    } catch { return node('span', text); }
    return element;
  }
  const size = value => value < 1048576 ? Math.ceil(value / 1024) + ' KiB' : (value / 1048576).toFixed(1) + ' MiB';
  const date = value => value && !Number.isNaN(Date.parse(value)) ? new Date(value).toLocaleString('pt-BR') : 'Data desconhecida';
  async function api(url, method = 'GET', body) {
    const response = await fetch(url, {method, headers: {'Content-Type': 'application/json'},
      ...(body !== undefined ? {body: JSON.stringify(body)} : {})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Não foi possível concluir a ação.');
    return data;
  }
  function button(text, action, identifier, callback, disabled = false) {
    const element = node('button', text, 'secondary');
    element.type = 'button'; element.dataset.action = action; element.dataset.id = identifier; element.disabled = disabled;
    element.addEventListener('click', async () => {
      const menu = element.closest('.action-menu');
      if (menu) { menu.open = false; menu.querySelector('summary').focus({preventScroll: true}); }
      element.disabled = true;
      try { await callback(); } catch (error) { $('sitesError').textContent = error.message; $('dsLibraryError').textContent = error.message; }
      finally { if (element.isConnected) element.disabled = disabled; }
    });
    return element;
  }
  function confirm(title, message, related = false, action = 'Excluir definitivamente') {
    const dialog = $('libraryConfirm'); dialog.returnValue = '';
    const origin = document.activeElement?.closest('.action-menu > summary') || document.querySelector('.action-menu[open] > summary');
    const originId = origin?.closest('[data-item-id]')?.dataset.itemId;
    $('confirmTitle').textContent = title; $('confirmMessage').textContent = message;
    $('confirmAction').textContent = action; $('confirmRelatedLabel').hidden = !related; $('confirmRelated').checked = false;
    return new Promise(resolve => {
      dialog.addEventListener('close', () => {
        const destination = origin?.isConnected ? origin : originId ? document.querySelector('[data-item-id="' + CSS.escape(originId) + '"] .action-menu > summary') : null;
        if (destination) { destination.parentElement.open = false; destination.focus({preventScroll: true}); }
        resolve(dialog.returnValue === 'confirm' ? {related: $('confirmRelated').checked} : null);
      }, {once: true});
      dialog.showModal();
    });
  }
  function originEditor(card, row) {
    if (card.querySelector('.origin-editor')) return;
    const form = node('form', undefined, 'origin-editor');
    const label = node('label', 'URL de origem'), input = node('input');
    input.type = 'url'; input.required = true; input.id = 'origin-' + row.id; label.htmlFor = input.id;
    input.placeholder = 'https://exemplo.com';
    const save = node('button', 'Salvar origem'); save.type = 'submit';
    const cancel = button('Cancelar', 'cancel-origin', row.id, () => form.remove());
    const error = node('p'); error.setAttribute('role', 'alert');
    form.append(label, input, save, cancel, error);
    form.addEventListener('submit', async event => {
      event.preventDefault(); save.disabled = true;
      try { await api('/api/library/sites/' + row.id + '/origin', 'PUT', {url: input.value}); await refreshSites(); }
      catch (failure) { error.textContent = failure.message; save.disabled = false; }
    });
    card.append(form); input.focus();
  }
  async function generate(sourceId) {
    if (generating || window.generationUI.isRunning()) throw new Error('Há uma geração em andamento. Clique no indicador desse site para acompanhar.');
    generating = true;
    const row = siteRows.find(item => item.id === sourceId);
    window.activityUI?.begin('generation', 'generation', row?.origin_url || row?.name, {source_item_id: sourceId});
    try {
      if (!await window.generationUI.select(sourceId, false)) return;
      await window.generationUI.start({reveal: false, sourceItemId: sourceId});
    } catch (error) { window.activityUI?.settle('generation', error); throw error; }
    finally { generating = false; }
  }
  function operationFor(row, kind) {
    return window.activityUI?.operations().find(operation => operation.status === 'processing' &&
      (kind === 'generation' ? operation.kind === kind : ['capture', 'recapture'].includes(operation.kind)) &&
      (operation.source_item_id === (row.source_item_id || row.id) ||
        (kind === 'generation' && row.site_id && operation.site_id === row.site_id)));
  }
  function operationButton(row, kind, label, action, callback) {
    const operation = operationFor(row, kind);
    const text = operation ? (operation.job_phase === 'queued' ? 'Na fila…' : operation.job_phase === 'starting' ? 'Iniciando…' : kind === 'generation' ? 'Gerando…' : 'Capturando…') : label;
    const element = button(text, action, row.id, operation ? () => window.activityUI.open(operation) : callback, !operation && row.busy);
    element.className = 'secondary item-operation';
    if (operation) {
      element.dataset.operationId = operation.id;
      element.classList.add('is-processing');
      element.title = 'Ver logs de ' + displayName(row);
      element.setAttribute('aria-label', text + ' Ver logs de ' + displayName(row));
      const spinner = node('span', undefined, 'spinner'); spinner.setAttribute('aria-hidden', 'true'); element.prepend(spinner);
    } else if (action === 'recapture') element.title = 'Baixar novamente e substituir a captura atual';
    return element;
  }
  function displayName(row) {
    try { const url = new URL(row.origin_url); return url.host + (url.pathname === '/' ? '' : url.pathname); }
    catch { return row.name; }
  }
  function badge(text, state) { const tag = node('span', text, 'status-badge'); tag.dataset.state = state; return tag; }
  function itemFrame(row, title, status, state) {
    const card = node('article', undefined, 'library-item'); card.dataset.itemId = row.id;
    card.dataset.busy = String(row.busy);
    const content = node('div', undefined, 'item-content'), heading = node('div', undefined, 'item-title');
    heading.append(node('h3', title), badge(row.busy ? 'Em uso' : status, row.busy ? 'busy' : state));
    content.append(heading);
    const actions = node('div', undefined, 'item-actions');
    const menu = node('details', undefined, 'action-menu'), summary = node('summary', 'Mais');
    summary.setAttribute('aria-label', 'Ações de ' + title);
    const more = node('div', undefined, 'action-list');
    menu.append(summary, more); actions.append(menu); card.append(content, actions);
    return {card, content, heading, actions, more};
  }
  function origin(content, row) {
    if (row.origin_url) { const source = link(row.origin_url, row.origin_url); source.className = 'item-origin'; source.title = row.origin_url; content.append(source); }
    else content.append(node('p', 'Origem desconhecida', 'item-meta'));
  }
  function siteCard(row) {
    const {card, content, actions: primary, more: actions} = itemFrame(row, displayName(row), qualities[row.quality] || row.quality, row.quality);
    origin(content, row);
    content.append(node('p', [date(row.created_at), {desktop: 'Desktop', mobile: 'Mobile', both: 'Desktop e mobile', unknown: 'Modo desconhecido'}[row.mode] || row.mode, size(row.size_bytes)].join(' · '), 'item-meta'));
    actions.append(node('p', 'Pasta: ' + row.name, 'menu-note'));
    if (row.final_url && row.final_url !== row.origin_url) actions.append(link('Destino final', row.final_url));
    if (row.quality !== 'incomplete') {
      if (!row.origin_url) actions.append(button('Informar origem', 'origin', row.id, () => originEditor(card, row), row.busy));
      if (row.origin_url) { const open = link('Abrir URL', row.origin_url); open.className = 'item-open'; primary.append(open); }
      if (row.open_url) { const open = link('Abrir site baixado', row.open_url); open.className = 'item-open'; primary.append(open); }
      actions.append(link('Exportar ZIP', '/api/library/sites/' + row.id + '/archive'));
      if (row.capture_id) {
        actions.append(link('Relatório', '/captures/' + row.capture_id + '/report'));
        for (const label of ['Reprocessar', 'Complementar']) actions.append(button(label, label.toLowerCase(), row.id, async () => {
          window.selectAppTab('sites'); $('captureOperationsPanel').open = true;
          await window.captureOperations.refresh(row.capture_id); $('operationsHeading').scrollIntoView({block: 'start'});
          $(label === 'Reprocessar' ? 'operationKind' : 'operationGaps').focus();
        }, row.busy));
      }
      primary.append(operationButton(row, 'capture', 'Baixar novamente', 'recapture', async () => {
        if (!row.origin_url) { originEditor(card, row); return; }
        if (!await confirm('Recapturar ' + row.name, 'A nova captura substituirá a atual (' + size(row.size_bytes) + '), mesmo quando for parcial. Erro preserva a anterior. A substituição não pode ser desfeita.', false, 'Recapturar e substituir')) return;
        window.activityUI?.begin('capture','recapture',row.origin_url,{source_item_id: row.id});
        try {
          const started = await api('/api/library/sites/' + row.id + '/recapture', 'POST', {});
          window.followCaptureOperation(started); await refresh();
        } catch (failure) { window.activityUI?.settle('capture',failure); throw failure; }
      }));
      primary.append(operationButton(row, 'generation', row.design_systems.length ? 'Recriar design system' : 'Gerar design system', 'generate', () => generate(row.id)));
      const catalog = dsRows.find(item => row.design_systems.some(linked => linked.id === item.id));
      if (catalog) { const open = link('Abrir design system', catalog.open_url); open.className = 'item-open'; primary.append(open); }
    }
    primary.append(primary.querySelector('.action-menu'));
    actions.append(button('Excluir', 'delete-site', row.id, async () => {
      const approved = await confirm('Excluir ' + row.name, size(row.size_bytes) + ' serão apagados definitivamente. Não há lixeira nem desfazer.', row.design_systems.length > 0);
      if (!approved) return;
      await api('/api/library/sites/' + row.id, 'DELETE', {confirm: true, delete_design_systems: approved.related}); await refresh();
    }, row.busy));
    window.claudeDesign?.decorateSite(card, row); return card;
  }
  function designSystemCard(row) {
    const {card, content, heading, actions: primary, more: actions} = itemFrame(row, displayName(row), kinds[row.kind], row.kind);
    origin(content, row); content.append(node('p', date(row.updated_at), 'item-meta'));
    const open = link('Abrir catálogo', row.open_url); open.className = 'item-open'; primary.prepend(open);
    if (row.warnings.includes('extra_files')) actions.append(node('p', 'A exclusão inclui os arquivos adicionais desta pasta.', 'menu-note'));
    if (row.kind === 'generated') actions.append(link('Relatório', '/design-system-api/sites/' + row.site_id + '/report'));
    if (row.source_item_id) primary.append(operationButton(row, 'generation', 'Recriar design system', 'regenerate', () => generate(row.source_item_id)));
    primary.append(primary.querySelector('.action-menu'));
    actions.append(button('Excluir', 'delete-ds', row.id, async () => {
      const manual = row.kind === 'generated' ? '' : ' Este catálogo foi feito fora do gerador e não pode ser recriado pelo app.';
      if (!await confirm('Excluir ' + row.name, 'O catálogo e sua versão do Claude serão apagados definitivamente, sem desfazer.' + manual)) return;
      await api('/api/library/design-systems/' + row.id, 'DELETE', {confirm: true}); await refresh();
    }, row.busy));
    if (row.llm && row.llm.status !== 'none') actions.append(window.renderRefinementControls(row));
    if (row.claude) {
      heading.append(badge(row.claude.status === 'current' ? 'Claude atual' : 'Claude anterior', 'claude'));
      actions.prepend(link('Abrir versão do Claude', row.claude.open_url), link('O que mudou', row.claude.changes_url));
      for (const warning of row.claude.warnings || []) actions.append(node('p', warning.message, 'menu-note'));
      actions.append(button('Excluir versão do Claude', 'delete-claude', row.id, async () => {
        if (!await confirm('Excluir versão do Claude', 'A versão de ' + row.name + ' será apagada definitivamente. O catálogo original será mantido.')) return;
        await api('/api/library/design-systems/' + row.id + '/claude', 'DELETE', {confirm: true}); await refreshDesignSystems();
      }, row.busy));
    }
    window.claudeDesign?.decorate(card, row);
    return card;
  }
  function render(container, rows, factory, empty) {
    const focus = document.activeElement;
    const key = focus?.dataset.action, identifier = focus?.dataset.id;
    const summaryId = focus?.matches('.action-menu > summary') ? focus.closest('[data-item-id]').dataset.itemId : null;
    const opened = new Set([...container.querySelectorAll('.action-menu[open]')].map(menu => menu.closest('[data-item-id]').dataset.itemId));
    const previous = new Map([...container.querySelectorAll(':scope > [data-item-id]')].map(card => [card.dataset.itemId, card]));
    const next = rows.map(row => {
      const signature = renderVersion + ':' + JSON.stringify(row) + ':' + JSON.stringify(
        ['capture', 'generation'].map(kind => { const op = operationFor(row, kind); return op ? [op.id, op.job_phase] : null; }));
      let card = previous.get(row.id);
      if (!card || renderedRows.get(card) !== signature) { card = factory(row); renderedRows.set(card, signature); }
      return card;
    });
    if (!next.length) next.push(node('p', empty, 'hint'));
    const wanted = new Set(next);
    for (const child of [...container.children]) if (!wanted.has(child)) child.remove();
    next.forEach((card, index) => { if (container.children[index] !== card) container.insertBefore(card, container.children[index] || null); });
    for (const item of container.querySelectorAll('[data-item-id]')) if (opened.has(item.dataset.itemId)) item.querySelector('.action-menu').open = true;
    if (key && identifier) container.querySelector(`[data-action="${CSS.escape(key)}"][data-id="${CSS.escape(identifier)}"]`)?.focus({preventScroll: true});
    else if (summaryId) container.querySelector('[data-item-id="' + CSS.escape(summaryId) + '"] .action-menu > summary')?.focus({preventScroll: true});
  }
  const normalized = value => value.toLocaleLowerCase('pt-BR').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  function filtered(rows, field) { const query = normalized($(field).value.trim()); return rows.filter(row => normalized([row.name, row.origin_url || '', row.final_url || ''].join(' ')).includes(query)); }
  function drawSites() {
    const rows = filtered(siteRows, 'sitesSearch');
    const visible = rows.slice(0, siteLimit);
    $('sitesCount').textContent = visible.length === siteRows.length ? '(' + visible.length + ')' : '(' + visible.length + ' de ' + siteRows.length + ')';
    $('sitesSearch').closest('.library-search').hidden = siteRows.length === 0;
    $('sitesMore').hidden = visible.length >= rows.length;
    $('sitesMore').textContent = 'Mostrar mais sites (' + (rows.length - visible.length) + ')';
    render($('sitesLibrary'), visible, siteCard, siteRows.length ? 'Nenhum site encontrado. Tente outro nome ou endereço.' : 'Nenhum site salvo. Cole uma URL acima para começar.');
  }
  function drawDesignSystems() {
    const rows = filtered(dsRows, 'dsSearch');
    const visible = rows.slice(0, dsLimit);
    $('dsCount').textContent = visible.length === dsRows.length ? '(' + visible.length + ')' : '(' + visible.length + ' de ' + dsRows.length + ')';
    $('dsSearch').closest('.library-search').hidden = dsRows.length === 0;
    $('dsMore').hidden = visible.length >= rows.length;
    $('dsMore').textContent = 'Mostrar mais catálogos (' + (rows.length - visible.length) + ')';
    render($('dsSaved'), visible, designSystemCard, dsRows.length ? 'Nenhum catálogo encontrado. Tente outro nome ou endereço.' : 'Nenhum catálogo salvo. Use Gerar novo design system para começar.');
  }
  async function refreshSites() {
    try { const data = await api('/api/library/sites'); const signature = JSON.stringify(data.sites);
      siteRows = data.sites; if (signature !== sitesSignature) { sitesSignature = signature; drawSites(); }
      $('sitesError').textContent = '';
    } catch (error) { $('sitesError').textContent = error.message; }
  }
  async function refreshDesignSystems() {
    try { const data = await api('/api/library/design-systems'); const signature = JSON.stringify(data.design_systems);
      dsRows = data.design_systems; if (signature !== dsSignature) { dsSignature = signature; renderVersion++; drawDesignSystems(); drawSites(); }
      $('dsLibraryError').textContent = '';
    } catch (error) { $('dsLibraryError').textContent = error.message; }
  }
  async function refresh() { await Promise.all([refreshSites(), refreshDesignSystems(), window.activityUI?.refresh()]); }
  $('sitesSearch').addEventListener('input', () => { siteLimit = 6; drawSites(); });
  $('dsSearch').addEventListener('input', () => { dsLimit = 6; drawDesignSystems(); });
  $('sitesMore').addEventListener('click', () => { siteLimit += 6; drawSites(); });
  $('dsMore').addEventListener('click', () => { dsLimit += 6; drawDesignSystems(); });
  document.addEventListener('toggle', event => {
    const menu = event.target;
    if (!menu.matches('.action-menu[open]')) return;
    for (const other of document.querySelectorAll('.action-menu[open]')) if (other !== menu) other.open = false;
  }, true);
  document.addEventListener('click', event => {
    if (document.querySelector('dialog[open]')) return;
    for (const menu of document.querySelectorAll('.action-menu[open]')) {
      if (!menu.contains(event.target)) menu.open = false;
      else if (event.target.closest('.action-list a')) { menu.open = false; menu.querySelector('summary').focus(); }
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    if (document.querySelector('dialog[open]')) return;
    const menu = document.querySelector('.action-menu[open]');
    if (menu) { event.preventDefault(); menu.open = false; menu.querySelector('summary').focus(); }
  });
  $('sitesRefresh').addEventListener('click', refreshSites);
  window.addEventListener('library-change', () => { sitesSignature = ''; dsSignature = ''; refresh(); });
  window.addEventListener('activity-change', () => { drawSites(); drawDesignSystems(); });
  window.libraryUI = {refresh, refreshDesignSystems, confirm, api, generate,
    invalidate() { renderVersion++; sitesSignature = ''; dsSignature = ''; return refresh(); }};
  refresh(); const timer = setInterval(refresh, 4000);
  window.addEventListener('pagehide', () => clearInterval(timer), {once: true});
})();
