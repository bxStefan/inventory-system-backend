{
  const root = document.documentElement;
  // strings the script writes into the page, in the page's language (<html lang>)
  const L = root.lang.startsWith('sr') ? {
    copy: 'Kopiraj', copied: 'Kopirano', pressCopy: 'Pritisnite Ctrl+C', noResults: q => 'Nema rezultata za „' + q + '“', page: 'Stranica',
    search: 'Pretraži dokumentaciju', move: 'kretanje', open: 'otvaranje', close: 'zatvaranje',
    diagram: 'Dijagram', closeDiagram: 'Zatvori uvećani dijagram',
  } : {
    copy: 'Copy', copied: 'Copied', pressCopy: 'Press Ctrl+C', noResults: q => 'No results for “' + q + '”', page: 'Page',
    search: 'Search the docs', move: 'to move', open: 'to open', close: 'to close',
    diagram: 'Diagram', closeDiagram: 'Close enlarged diagram',
  };

  // Two kinds of document load this file:
  //   the shell (index.html, body.app): top bar, sidebar, search, and an iframe named "doc" that shows one page;
  //   a page (body.page): the article, shown inside that iframe.
  // The address bar shows the page that is open, as if it were opened on its own: security.html#roles, or the
  // folder for the first page. Loading that address opens the page, which hands over to the shell with
  // index.html#/security.html#roles; the shell then puts the page's own address back.
  const isShell = document.body.classList.contains('app');
  const shellApi = (() => { try { return window.parent !== window && window.parent.DocsShell; } catch (e) { return null; } })();

  // ---------------------------------------------------------------- the shell
  const frame = isShell ? document.querySelector('iframe[name=doc]') : null;
  const home = document.body.dataset.home;
  const menu = document.querySelector('.menu');
  const langLink = document.querySelector('.top .lang');
  const langDir = langLink?.getAttribute('href');  // the other language's folder: "sr/" or "../"
  const closeNav = () => { document.body.classList.remove('nav-open'); menu?.setAttribute('aria-expanded', 'false'); };
  const safe = route => /^[\w-]+\.html(#[\w-]*)?$/.test(route) ? route : home;
  // the page the shell's address asks for: "#/security.html#roles" (hand-over from a page) or ".../security.html#roles"
  const wanted = () => {
    if (location.hash.startsWith('#/')) return safe(location.hash.slice(2));
    const file = location.pathname.split('/').pop();
    return safe((file && file !== 'index.html' ? file : home) + location.hash);
  };
  const frameRoute = () => { try { const l = frame.contentWindow.location; return l.pathname.split('/').pop() + l.hash; } catch (e) { return null; } };
  // the first page lives at the folder itself, every other page at its own file
  const addressOf = route => route.startsWith(home + '#') || route === home ? './' + route.slice(home.length) : route;

  const sync = () => {
    const route = frameRoute();
    if (!route) return;
    const file = route.split('#')[0];
    const target = new URL(addressOf(route), location.href).href;
    if (target !== location.href) history.replaceState(null, '', target);
    try { document.title = frame.contentDocument.title; } catch (e) {}
    if (langLink) langLink.href = langDir + addressOf(route).replace(/^\.\//, '');
    for (const a of document.querySelectorAll('.side a[target=doc]')) {
      const on = a.getAttribute('href') === file;
      a.classList.toggle('on', on);
      if (on) { a.setAttribute('aria-current', 'page'); const d = a.closest('details'); if (d) d.open = true; }
      else a.removeAttribute('aria-current');
    }
  };
  const go = href => { frame.contentWindow.location.href = href; };

  if (isShell) {
    // our own shell inside the iframe (a link to index.html): show it once, at the top
    if (shellApi) window.parent.location.replace(location.href);
    const first = wanted();
    if (first !== home) frame.src = first;
    history.replaceState(null, '', new URL(addressOf(first), location.href).href);
    frame.addEventListener('load', () => {
      sync();
      closeNav();
      try { frame.contentWindow.addEventListener('hashchange', sync); } catch (e) {}
    });
    // a section typed or pasted into the address bar while the docs are open
    window.addEventListener('hashchange', () => { const r = wanted(); if (r !== frameRoute()) frame.contentWindow.location.replace(r); });
    menu?.addEventListener('click', () => menu.setAttribute('aria-expanded', String(document.body.classList.toggle('nav-open'))));
    document.querySelector('.view')?.addEventListener('click', closeNav);
  }

  // theme switch: light <-> dark, remembered per browser, applied to the shell and the page in it
  const setTheme = t => {
    root.dataset.theme = t;
    try { if (frame) frame.contentDocument.documentElement.dataset.theme = t; } catch (e) {}
  };
  document.querySelector('.theme')?.addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    setTheme(dark ? 'light' : 'dark');
    try { localStorage.setItem('docs-theme', root.dataset.theme); } catch (e) {}
  });

  // ---------------------------------------------------------------- a page inside the shell
  if (shellApi) {
    // links to other sites leave the docs in the whole window, not inside the iframe
    for (const a of document.querySelectorAll('a[href]'))
      if (a.origin !== location.origin && /^https?:/.test(a.protocol)) a.target = '_top';
    // shortcuts and clicks belong to the shell
    document.addEventListener('keydown', ev => {
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || '');
      if (((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') || (ev.key === '/' && !typing)) { ev.preventDefault(); shellApi.openSearch(); }
    });
    document.addEventListener('click', () => shellApi.closeNav());
  }

  // copy buttons on code blocks
  for (const btn of document.querySelectorAll('.copy')) {
    btn.addEventListener('click', async () => {
      const text = btn.closest('.code').querySelector('pre').innerText;
      try { await navigator.clipboard.writeText(text); btn.textContent = L.copied; btn.classList.add('done'); }
      catch (e) { btn.textContent = L.pressCopy; }
      setTimeout(() => { btn.textContent = L.copy; btn.classList.remove('done'); }, 1500);
    });
  }

  // search: Ctrl+K / Cmd+K / "/" opens a dialog over the page index in search-index.js
  const index = window.DOCS_INDEX || [];
  const esc = s => s.replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
  const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  let box, input, list, sel = 0, hits = [];
  // a term matches at the start of a word, so "sed" finds sed but not "used"
  const wordAt = w => new RegExp('(?<![a-z0-9])' + reEsc(w));

  const mark = (text, terms) => {
    let out = esc(text);
    for (const t of terms) out = out.replace(new RegExp('(?<![a-z0-9])(' + reEsc(esc(t)) + ')', 'gi'), '<mark>$1</mark>');
    return out;
  };
  const snippet = (text, term) => {
    const m = wordAt(term).exec(text.toLowerCase());
    const i = m ? m.index : -1;
    if (i < 0) return text.slice(0, 160);
    const start = Math.max(0, i - 50);
    return (start ? '…' : '') + text.slice(start, start + 170);
  };
  const render = () => {
    const q = input.value.trim().toLowerCase();
    const terms = q.split(/\s+/).filter(Boolean);
    if (!terms.length) {
      hits = index.filter(e => !e.a);
    } else {
      hits = index.map(e => {
        const s = e.s.toLowerCase(), t = e.t.toLowerCase(), x = e.x.toLowerCase();
        const res = terms.map(wordAt);
        if (!res.every(r => r.test(s) || r.test(t) || r.test(x))) return null;
        const score = res.reduce((n, r) => n + (r.test(s) ? 4 : 0) + (r.test(t) ? 2 : 0) + (r.test(x) ? 1 : 0), 0);
        return { e, score };
      }).filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 12).map(h => h.e);
    }
    sel = 0;
    if (!hits.length) { list.innerHTML = '<li class="sempty">' + L.noResults(esc(input.value.trim())) + '</li>'; return; }
    list.innerHTML = hits.map((e, i) => {
      const href = e.p + (e.a ? '#' + e.a : '');
      const where = e.a ? e.t : L.page;
      const text = terms.length ? snippet(e.x, terms[0]) : e.x.slice(0, 140);
      return '<li><a href="' + esc(href) + '" target="doc"' + (i === 0 ? ' class="sel"' : '') + '><b>' + mark(e.s, terms) + '</b><small>' + esc(where) + '</small>' +
        (text ? '<span>' + mark(text, terms) + '</span>' : '') + '</a></li>';
    }).join('');
  };
  const move = d => {
    const links = [...list.querySelectorAll('a')];
    if (!links.length) return;
    links[sel]?.classList.remove('sel');
    sel = (sel + d + links.length) % links.length;
    links[sel].classList.add('sel');
    links[sel].scrollIntoView({ block: 'nearest' });
  };
  const close = () => { box?.classList.remove('open'); document.body.style.overflow = ''; };
  const open = () => {
    if (!box) {
      box = document.createElement('div');
      box.className = 'sbox';
      box.innerHTML = '<div class="spanel" role="dialog" aria-modal="true" aria-label="' + L.search + '">' +
        '<label class="sinput"><svg viewBox="0 0 24 24"><path d="M11 4a7 7 0 1 0 0 14 7 7 0 1 0 0-14M20 20l-4-4"/></svg>' +
        '<input id="docs-search" type="search" placeholder="' + L.search + '" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></label>' +
        '<ul class="sres"></ul><div class="sfoot"><span><kbd>↑</kbd><kbd>↓</kbd>' + L.move + '</span><span><kbd>Enter</kbd>' + L.open + '</span><span><kbd>Esc</kbd>' + L.close + '</span></div></div>';
      document.body.appendChild(box);
      input = box.querySelector('input');
      list = box.querySelector('.sres');
      input.addEventListener('input', render);
      input.addEventListener('keydown', ev => {
        if (ev.key === 'ArrowDown') { ev.preventDefault(); move(1); }
        else if (ev.key === 'ArrowUp') { ev.preventDefault(); move(-1); }
        else if (ev.key === 'Enter') { const a = list.querySelectorAll('a')[sel]; if (a) { ev.preventDefault(); close(); go(a.href); } }
      });
      box.addEventListener('click', ev => { if (ev.target === box) close(); });
      list.addEventListener('click', ev => { if (ev.target.closest('a')) close(); });
    }
    box.classList.add('open');
    document.body.style.overflow = 'hidden';
    input.select();
    render();
    input.focus();
  };
  document.querySelector('.search-btn')?.addEventListener('click', open);
  if (isShell) window.DocsShell = { openSearch: open, closeNav };
  if (isShell) document.addEventListener('keydown', ev => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || '');
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') { ev.preventDefault(); box?.classList.contains('open') ? close() : open(); }
    else if (ev.key === '/' && !typing) { ev.preventDefault(); open(); }
    else if (ev.key === 'Escape' && box?.classList.contains('open')) close();
  });
  if (/Mac|iPhone|iPad/.test(navigator.platform)) document.querySelectorAll('.search-btn kbd:first-child').forEach(k => { k.textContent = '⌘'; });

  // diagrams: the round button opens a full-screen copy in a <dialog>, growing out of the figure
  const COLLAPSE = '<svg viewBox="0 0 24 24"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>';
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  let zoomed = 0;
  const openDiagram = (fig, btn) => {
    const src = fig.querySelector('svg');
    const copy = src.cloneNode(true);
    // ids must stay unique: give the copy's arrow markers their own
    const sfx = '-z' + (++zoomed);
    for (const el of copy.querySelectorAll('[id]')) {
      const old = el.id;
      el.id = old + sfx;
      for (const ln of copy.querySelectorAll('[marker-end="url(#' + old + ')"]')) ln.setAttribute('marker-end', 'url(#' + el.id + ')');
    }
    const vb = src.viewBox.baseVal;
    const dlg = document.createElement('dialog');
    dlg.className = 'uml-dlg';
    dlg.setAttribute('aria-label', src.getAttribute('aria-label') || L.diagram);
    dlg.style.setProperty('--ar', vb.width / vb.height);
    dlg.innerHTML = '<div class="uml-zpanel"><div class="uml-zscroll"></div>' +
      '<button class="uml-zoom" type="button" aria-label="' + L.closeDiagram + '">' + COLLAPSE + '</button></div>';
    const panel = dlg.querySelector('.uml-zpanel');
    dlg.querySelector('.uml-zscroll').appendChild(copy);
    document.body.appendChild(dlg);
    dlg.showModal();
    document.body.style.overflow = 'hidden';

    // FLIP: start with the copy lying exactly over the original, then let it grow into place
    const flip = () => {
      const from = src.getBoundingClientRect(), to = copy.getBoundingClientRect(), p = panel.getBoundingClientRect();
      const s = from.width / to.width;
      const x = from.left - p.left - (to.left - p.left) * s, y = from.top - p.top - (to.top - p.top) * s;
      return `translate(${x}px, ${y}px) scale(${s})`;
    };
    const timing = { duration: 340, easing: 'cubic-bezier(.2,.7,.3,1)' };
    if (!still()) {
      panel.animate([{ transform: flip(), opacity: .4 }, { transform: 'none', opacity: 1 }], timing);
      try { dlg.animate([{ opacity: 0 }, { opacity: 1 }], { ...timing, pseudoElement: '::backdrop' }); } catch (e) {}
    }
    dlg.querySelector('.uml-zoom').focus();

    let closing = false;
    const close = async () => {
      if (closing) return;
      closing = true;
      if (!still()) {
        const t = { ...timing, duration: 260, easing: 'cubic-bezier(.4,0,.6,1)', fill: 'forwards' };
        const a = panel.animate([{ transform: 'none', opacity: 1 }, { transform: flip(), opacity: .4 }], t);
        try { dlg.animate([{ opacity: 1 }, { opacity: 0 }], { ...t, pseudoElement: '::backdrop' }); } catch (e) {}
        await a.finished.catch(() => {});
      }
      dlg.close();
      dlg.remove();
      document.body.style.overflow = '';
      btn.focus();
    };
    dlg.querySelector('.uml-zoom').addEventListener('click', close);
    dlg.addEventListener('cancel', ev => { ev.preventDefault(); close(); });   // Esc
    dlg.addEventListener('click', ev => { if (ev.target === dlg) close(); });  // the backdrop
  };
  for (const fig of document.querySelectorAll('figure.uml')) {
    const btn = fig.querySelector('.uml-zoom');
    btn?.addEventListener('click', () => openDiagram(fig, btn));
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
