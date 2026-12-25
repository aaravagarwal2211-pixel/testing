const form = document.querySelector('#join');
form.addEventListener('submit', async e => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  data.ref = new URLSearchParams(location.search).get('ref');
  const res = await fetch('/api/join', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) });
  if (!res.ok) {
    document.querySelector('#error').textContent = (await res.json()).error;
    return;
  }
  const done = document.createElement('h1');
  done.textContent = 'Thank you. You are registered.';
  form.replaceChildren(done);
});
