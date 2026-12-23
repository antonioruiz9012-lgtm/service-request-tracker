for (const row of document.querySelectorAll('article')) {
  const select = row.querySelector('select');
  const sync = () => {
    row.querySelector('button').disabled = select.value === row.dataset.status;
  };
  select.addEventListener('change', sync);
  window.addEventListener('pageshow', sync);
  sync();
}
const filters = document.querySelector('.filters');
const link = document.querySelector('#csv');
const applied = new URLSearchParams(new FormData(filters)).toString();
filters.addEventListener('input', () => {
  link.hidden = new URLSearchParams(new FormData(filters)).toString() !== applied;
});
