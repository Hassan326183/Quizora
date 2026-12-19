(() => {
  const search = document.getElementById('ad-search');
  const role = document.getElementById('ad-role');
  const status = document.getElementById('ad-status');
  const rows = [...document.querySelectorAll('[data-account]')];
  function filter() {
    const query = search.value.trim().toLowerCase();
    let count = 0;
    rows.forEach(row => {
      const match = row.dataset.name.toLowerCase().includes(query) && (!role.value || row.dataset.role === role.value) && (!status.value || row.dataset.status === status.value);
      row.hidden = !match;
      if (match) count++;
    });
    document.getElementById('ad-count').textContent = `${count} of ${rows.length} accounts`;
    document.getElementById('ad-empty').hidden = count !== 0;
  }
  search.addEventListener('input', filter);
  role.addEventListener('change', filter);
  status.addEventListener('change', filter);
  filter();
})();
