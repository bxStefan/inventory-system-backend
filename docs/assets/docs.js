{
  const root = document.documentElement;

  // theme switch: light <-> dark, remembered per browser
  document.querySelector('.theme')?.addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('docs-theme', root.dataset.theme); } catch (e) {}
  });

  // chapter tree on phones
  const menu = document.querySelector('.menu');
  menu?.addEventListener('click', () => {
    const open = document.body.classList.toggle('nav-open');
    menu.setAttribute('aria-expanded', String(open));
  });
  document.querySelector('main')?.addEventListener('click', () => {
    document.body.classList.remove('nav-open');
    menu?.setAttribute('aria-expanded', 'false');
  });

  // copy buttons on code blocks
  for (const btn of document.querySelectorAll('.copy')) {
    btn.addEventListener('click', async () => {
      const text = btn.closest('.code').querySelector('pre').innerText;
      try { await navigator.clipboard.writeText(text); btn.textContent = 'Copied'; btn.classList.add('done'); }
      catch (e) { btn.textContent = 'Press Ctrl+C'; }
      setTimeout(() => { btn.textContent = 'Copy'; btn.classList.remove('done'); }, 1500);
    });
  }

  // highlight the current section in "On this page"
  const links = [...document.querySelectorAll('.toc a')];
  if (links.length) {
    const spy = new IntersectionObserver(entries => {
      for (const en of entries) if (en.isIntersecting)
        links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id));
    }, { rootMargin: '-70px 0px -70% 0px' });
    document.querySelectorAll('article h2[id]').forEach(h => spy.observe(h));
  }
}
