(() => {
  const menu = document.querySelector('.mobile-navigation');
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); } });
  menu?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => { menu.open = false; }));
  const groups = [...document.querySelectorAll('[data-navigation-group]')];
  for (const group of groups) {
    const key = 'minds.navigation.' + group.dataset.navigationGroup;
    try { const saved = sessionStorage.getItem(key); if (saved !== null) group.open = saved === 'open'; } catch (_) {}
    group.addEventListener('toggle', () => {
      try { sessionStorage.setItem(key, group.open ? 'open' : 'closed'); } catch (_) {}
      groups.filter(other => other !== group && other.dataset.navigationGroup === group.dataset.navigationGroup).forEach(other => { if (other.open !== group.open) other.open = group.open; });
    });
  }
  const recordFilter = document.getElementById('map-record-filter');
  if (recordFilter) {
    document.getElementById('map-record-search').hidden = false;
    recordFilter.addEventListener('input', () => {
      const records = [...document.querySelectorAll('[data-map-record]')];
      for (const record of records) record.hidden = !record.textContent.toLowerCase().includes(recordFilter.value.toLowerCase());
      document.getElementById('map-filter-empty').hidden = records.some(record => !record.hidden);
    });
  }
  if (document.getElementById("md-editor")) return;
  const dirtyForms = new Set();
  function trackChange(event) {
    const form = event.target.form;
    if (form?.method.toLowerCase() === 'post' && form.closest('main')) dirtyForms.add(form);
  }
  document.addEventListener('input', trackChange);
  document.addEventListener('change', trackChange);
  document.querySelectorAll('main form').forEach(form => form.addEventListener('submit', event => { if (!event.defaultPrevented) dirtyForms.delete(form); }));
  document.querySelector('[data-scope-form]')?.addEventListener('submit', event => { if (dirtyForms.size && !confirm('Leave this page and change project? Unsaved changes will be lost.')) event.preventDefault(); else dirtyForms.clear(); });
  window.addEventListener('beforeunload', event => { if (dirtyForms.size) { event.preventDefault(); event.returnValue = ''; } });
})();
