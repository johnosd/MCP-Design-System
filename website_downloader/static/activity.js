/* One truthful activity view across tabs. No inferred completion or fake percentage. */
(() => {
  const $ = id => document.getElementById(id);
  const kinds = {capture: 'Captura', recapture: 'Recaptura', generation: 'Design system', reprocess: 'Reprocessamento', complement: 'Complementação', claude: 'Versão do Claude'};
  const local = new Map(), elements = new Map();
  let rows = [], fetching = false, attached = false, lastFetch = 0;
  function node(tag, text, className) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    if (className) element.className = className;
    return element;
  }
  function duration(seconds) {
    const n = Math.max(0, Math.floor(seconds || 0));
    return n < 60 ? n + 's' : Math.floor(n / 60) + 'min ' + String(n % 60).padStart(2, '0') + 's';
  }
  function target(row) {
    try { const url = new URL(row.target); return url.host + (url.pathname === '/' ? '' : url.pathname); }
    catch { return row.target || ''; }
  }
  function state(row) {
    if (row.status === 'processing') return row.job_phase === 'queued' ? 'Na fila' : row.job_phase === 'starting' ? 'Iniciando' : 'Em andamento';
    return {complete: row.quality === 'partial' ? 'Concluída com limitações' : 'Concluída', error: 'Não concluída', cancelled: 'Cancelada', interrupted: 'Interrompida'}[row.status] || row.status;
  }
  function stage(row) {
    if (row.status === 'error') return String(row.error || row.reason || 'A operação falhou. Abra os detalhes para consultar o diagnóstico.');
    if (row.status === 'interrupted') return 'O servidor foi encerrado. Confira os arquivos salvos antes de tentar novamente.';
    if (row.status === 'cancelled') return 'A geração foi cancelada. A versão anterior foi preservada.';
    if (row.status === 'complete') return row.quality === 'partial' ? 'Arquivos salvos com limitações. Confira o relatório.' : 'Arquivos salvos. O resultado está disponível.';
    if (row.job_phase === 'queued') return 'Aguardando uma vaga. A captura ainda não começou.';
    const text = String(row.stage || 'Preparando a operação…');
    if (/valid|Verifica/i.test(text)) return 'Validando os arquivos e a referência offline…';
    if (/reesc|Preparando arquivos|Gravando|Publicando|Salvo em/i.test(text)) return 'Preparando e salvando os arquivos…';
    if (/restaura|estado|interaç|rolando|screenshot/i.test(text)) return 'Capturando os estados e as interações da página…';
    if (/recurso|Navegando|Coletando HTML|Preparando navegador|Iniciando captura/i.test(text)) return 'Abrindo a página e coletando conteúdo…';
    return text;
  }
  function follow(row, details = true) {
    const name = target(row);
    if (row.kind === 'generation') {
      if (details) window.selectAppTab('design-systems');
      $('dsTarget').textContent = 'Design system de ' + name;
      if (!row.local) window.generationUI.resume(row.id);
      else { $('dsResult').hidden = true; $('dsLogs').replaceChildren(); $('dsProgress').hidden = false; $('dsProgress').textContent = stage(row); }
      if (details) $('dsLogDetails').open = true;
    } else if (row.kind === 'claude') {
      window.claudeDesign?.resume(row.id); if (details) $('claudeLogDetails').open = true;
    } else {
      if (details) window.selectAppTab('sites');
      $('captureTarget').textContent = 'Captura de ' + name;
      if (!row.local) window.followCaptureOperation({session_id: row.id});
      else { $('successMessage').classList.remove('active'); $('logContainer').replaceChildren(); $('captureProgress').hidden = false; $('captureProgress').textContent = stage(row); }
      if (details) document.querySelector('.capture-logs').open = true;
    }
    if (details) {
      const panel = row.kind === 'generation' ? $('dsLogDetails') : row.kind === 'claude' ? $('claudeLogDetails') : document.querySelector('.capture-logs');
      panel.scrollIntoView({block: 'center'}); panel.querySelector('summary').focus({preventScroll: true});
    }
  }
  function element(row) {
    let li = elements.get(row.id);
    if (!li) {
      li = node('li'); li.dataset.id = row.id;
      const info = node('div', undefined, 'operation-info');
      info.append(node('p', '', 'operation-title'), node('p', '', 'operation-stage'), node('div', undefined, 'operation-track'));
      info.querySelector('.operation-track').setAttribute('aria-hidden', 'true');
      const button = node('button', 'Ver detalhes'); button.type = 'button';
      button.addEventListener('click', () => { const current = rows.find(item => item.id === li.dataset.id); if (current) follow(current); });
      li.append(info, button); elements.set(row.id, li);
    }
    const name = kinds[row.kind] || 'Operação', nameTarget = target(row);
    li.dataset.state = row.status; li.dataset.phase = row.job_phase || '';
    li.querySelector('.operation-title').textContent = name + (nameTarget ? ' · ' + nameTarget : '') + ' — ' + state(row);
    li.querySelector('.operation-stage').textContent = stage(row) + ' · ' + duration(row.elapsed_seconds);
    li.querySelector('.operation-track').hidden = row.status !== 'processing';
    li.querySelector('button').hidden = row.local || row.status === 'interrupted';
    return li;
  }
  function fill(container, items) {
    const wanted = new Set(items.map(row => row.id));
    for (const child of [...container.children]) if (!wanted.has(child.dataset.id)) child.remove();
    items.forEach((row, index) => {
      const li = element(row);
      if (container.children[index] !== li) container.insertBefore(li, container.children[index] || null);
    });
  }
  function render() {
    const all = [...local.values(), ...rows];
    const active = all.filter(row => row.status === 'processing');
    const finished = all.filter(row => row.status !== 'processing').sort((a, b) => (b.finished_at || b.started_at) - (a.finished_at || a.started_at));
    const latest = finished[0];
    $('operationsSummary').hidden = all.length === 0;
    const status = active.length ? 'processing' : latest?.status === 'complete' && latest.quality === 'partial' ? 'partial' : latest?.status || 'idle';
    $('operationsSummary').dataset.state = status;
    let heading = 'Nenhuma operação em andamento';
    if (active.length) {
      const queued = active.filter(row => row.job_phase === 'queued').length;
      heading = active.length === 1 ? state(active[0]) + ': ' + (kinds[active[0].kind] || 'operação').toLowerCase() : active.length + ' operações em andamento';
      if (queued && active.length > 1) heading += ' · ' + queued + ' na fila';
    } else if (latest) heading = latest.status === 'complete' ? state(latest) : state(latest) + ': ' + (kinds[latest.kind] || 'operação').toLowerCase();
    $('activeOperationsHeading').textContent = heading;
    $('appActivityState').dataset.state = active.length ? 'processing' : 'idle';
    $('appActivityState').textContent = active.length ? active.length + (active.length === 1 ? ' operação em andamento' : ' operações em andamento') : 'Nenhuma operação em andamento';
    const shown = active.length ? active : latest ? [latest] : [];
    fill($('operationSummaries'), shown);
    const history = active.length ? finished : finished.slice(1);
    $('operationHistory').hidden = history.length === 0;
    $('operationHistory').querySelector('summary').textContent = 'Histórico recente (' + history.length + ')';
    fill($('operationHistoryItems'), history);
    const present = new Set(all.map(row => row.id));
    for (const key of elements.keys()) if (!present.has(key)) elements.delete(key);
    window.dispatchEvent(new Event('activity-change'));
  }
  async function refresh(force = false) {
    if (fetching || (!force && Date.now() - lastFetch < 600)) return;
    fetching = true;
    try {
      const response = await fetch('/api/operations');
      if (!response.ok) throw new Error('Andamento indisponível.');
      const incoming = (await response.json()).operations;
      rows = incoming.map(row => {
        const known = rows.find(item => item.id === row.id);
        return row.status === 'processing' && known && known.status !== 'processing' ? known : row;
      }); lastFetch = Date.now();
      $('activityConnection').hidden = true; render();
      if (!attached) {
        attached = true;
        for (const row of rows.filter(item => item.status === 'processing')) {
          const key = row.kind === 'generation' ? 'generation-session' : row.kind === 'claude' ? 'claude-session' : 'capture-session';
          if (row.id === sessionStorage.getItem(key)) follow(row, false);
        }
      }
    } catch {
      $('operationsSummary').hidden = false;
      $('activityConnection').hidden = false;
      $('activityConnection').textContent = 'Sem conexão para atualizar o andamento. Tentando novamente; o resultado ainda não foi confirmado.';
      $('appActivityState').textContent = 'Reconectando…';
      $('activeOperationsHeading').textContent = 'Verificando o andamento';
    } finally { fetching = false; }
  }
  window.activityUI = {
    refresh, open: follow, operations: () => [...local.values(), ...rows],
    begin(key, kind, targetValue, reference = {}) {
      local.set(key, {...reference, id: 'local-' + key, kind, target: targetValue, status: 'processing', job_phase: 'starting', stage: 'Enviando a solicitação…', started_at: Date.now() / 1000, elapsed_seconds: 0, local: true}); render();
    },
    settle(key, error, identifier) {
      const item = local.get(key);
      if (item && error) Object.assign(item, {status: 'error', reason: error.message || String(error), finished_at: Date.now() / 1000});
      else {
        if (item && identifier && !rows.some(row => row.id === identifier)) rows.unshift({...item, id: identifier, local: false});
        local.delete(key);
      }
      render(); refresh(true);
    },
    update(id, data) {
      const item = rows.find(row => row.id === id);
      if (item && !(item.status !== 'processing' && data.status === 'processing')) { Object.assign(item, data); render(); }
      else refresh();
    }
  };
  const timer = setInterval(refresh, 1500);
  window.addEventListener('pagehide', () => clearInterval(timer), {once: true});
  refresh(true);
})();
