/* Persisted defaults. Operations flush edits before submitting their minimal body. */
(() => {
  const $ = id => document.getElementById(id);
  const capture = {captureMode: 'mode', deviceSelect: 'device_name', includeInternal: 'include_internal',
    maxPages: 'max_pages', maxDepth: 'max_depth', timeoutSeconds: 'timeout_seconds', maxStates: 'max_states',
    motionMode: 'motion_mode', motionSeconds: 'motion_seconds', motionFrames: 'max_motion_frames',
    motionMegabytes: 'max_motion_bytes', parallelism: 'parallelism'};
  const generation = {dsTimeout: 'timeout_seconds', dsContexts: 'max_contexts', dsComponents: 'max_components',
    dsTokens: 'max_tokens', dsOutput: 'max_output_bytes', dsInput: 'max_input_file_bytes', dsFiles: 'max_scan_files', dsElements: 'max_elements'};
  const claude = {claudeModel: 'model', claudeTimeout: 'timeout_minutes', claudeLive: 'live_reference'};
  const sections = {capture, generation, claude};
  const megabytes = new Set(['motionMegabytes', 'dsOutput', 'dsInput']);
  let dirty = false, saving = null;
  const edited = new Set();
  for (const fields of Object.values(sections)) for (const id of Object.keys(fields)) {
    for (const event of ['input', 'change']) $(id).addEventListener(event, () => {
      dirty = true; edited.add(id); $('settingsMessage').textContent = 'Alterações ainda não salvas.';
    });
  }
  function apply(data, preserveEdits = false) {
    for (const [section, fields] of Object.entries(sections)) for (const [id, key] of Object.entries(fields)) {
      if (preserveEdits && edited.has(id)) continue;
      const field = $(id), value = data[section][key];
      if (field.type === 'checkbox') field.checked = value;
      else field.value = value === null ? 'iPhone 13' : megabytes.has(id) ? value / 1048576 : value;
    }
    window.toggleDeviceSelect?.();
  }
  async function api(method = 'GET', body) {
    const response = await fetch('/api/settings', {method, headers: {'Content-Type': 'application/json'},
      ...(body ? {body: JSON.stringify(body)} : {})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Não foi possível salvar as configurações.');
    return data;
  }
  const ready = api().then(data => {
    apply(data, true); $('settingsMessage').textContent = data.warnings.join(' ');
  }).catch(error => { $('settingsMessage').textContent = error.message; throw error; });
  function values() {
    const result = {};
    for (const [section, fields] of Object.entries(sections)) {
      result[section] = {};
      for (const [id, key] of Object.entries(fields)) {
        const field = $(id);
        if (!field.checkValidity()) {
          window.selectAppTab('settings'); field.reportValidity();
          throw new Error('Confira os campos de Configurações.');
        }
        result[section][key] = field.type === 'checkbox' ? field.checked :
          field.type === 'number' ? Number(field.value) * (megabytes.has(id) ? 1048576 : 1) : field.value;
      }
    }
    if (result.capture.mode === 'desktop') result.capture.device_name = null;
    return result;
  }
  async function flush() {
    await ready;
    if (saving) { await saving; return flush(); }
    if (!dirty) return;
    const changes = values();
    dirty = false;
    saving = api('PUT', changes);
    try {
      await saving; edited.clear(); $('settingsMessage').textContent = 'Padrões salvos para as próximas operações.';
    } catch (error) {
      dirty = true; $('settingsMessage').textContent = error.message; throw error;
    } finally { saving = null; }
  }
  $('settingsSave').addEventListener('click', () => flush().catch(error => { $('settingsMessage').textContent = error.message; }));
  $('settingsReset').addEventListener('click', async () => {
    try { await ready; if (saving) await saving; const data = await api('DELETE'); apply(data); dirty = false;
      edited.clear(); $('settingsMessage').textContent = 'Padrões restaurados.';
    } catch (error) { $('settingsMessage').textContent = error.message; }
  });
  window.settingsUI = {ready, flush};
})();
