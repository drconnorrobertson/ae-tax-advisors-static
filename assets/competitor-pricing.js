(() => {
  const search = document.getElementById('provider-search');
  const evidence = document.getElementById('provider-evidence');
  const category = document.getElementById('provider-category');
  if (!search || !evidence || !category) return;
  const rows = [...document.querySelectorAll('#provider-rows tr')];
  // Use the existing filter labels for the service column, not internal keys.
  const labels = new Map([...category.options].filter(option => option.value).map(option => [option.value, option.textContent]));
  for (const row of rows) {
    const cell = row.querySelector('td');
    const label = labels.get(row.dataset.category);
    if (cell && label) cell.textContent = label;
  }
  function filter() {
    const query = search.value.toLowerCase().trim();
    let count = 0;
    for (const row of rows) {
      row.hidden = !row.dataset.provider.includes(query) ||
        (evidence.value !== '' && row.dataset.kind !== evidence.value) ||
        (category.value !== '' && row.dataset.category !== category.value);
      if (!row.hidden) count++;
    }
    document.getElementById('provider-count').textContent = count + (count === 1 ? ' provider' : ' providers');
  }
  search.addEventListener('input', filter);
  evidence.addEventListener('change', filter);
  category.addEventListener('change', filter);
})();
