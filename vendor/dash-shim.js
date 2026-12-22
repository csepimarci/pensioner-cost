/* Minimal stand-in for the dashboard runtime the report was first built on.
   Loads each dataset from a JSON file ({rows, meta}), evaluates calculated values,
   and runs the page's drawing functions on load, when data arrives and on resize. */
(function () {
  const SOURCES = window.DASH_SOURCES || {};
  const cache = {}, loading = {}, calcs = {}, draws = {}, onDatas = [];
  let pending = false, lastW = 0;
  const schedule = () => { if (pending) return; pending = true; requestAnimationFrame(() => { pending = false; run(); }); };
  const load = (id) => {
    if (loading[id]) return;
    loading[id] = fetch(SOURCES[id]).then((r) => { if (!r.ok) throw new Error(r.status + ' ' + r.statusText); return r.json(); })
      .then((j) => { cache[id] = {status: 'ok', data: Array.isArray(j) ? j : j.rows, meta: j.meta}; })
      .catch((e) => { cache[id] = {status: 'error', data: [], message: String(e)}; console.error('dataset ' + id, e); })
      .finally(schedule);
  };
  const run = (only) => {
    onDatas.forEach((f) => { try { f(); } catch (e) { console.error(e); } });
    Object.entries(draws).forEach(([name, f]) => {
      if (only && name !== only) return;
      document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => {
        if (el.closest('[hidden]')) return;
        try {
          if (typeof f === 'function') f(el);
          else { if (!el.__dashMounted) { el.replaceChildren(); el.__dashMade = f.mount ? f.mount(el) : undefined; el.__dashMounted = true; } if (f.update) f.update(el, el.__dashMade); }
        } catch (e) { console.error('drawing ' + name, e); }
      });
    });
  };
  window.dash = {
    colors: ['var(--c0)', 'var(--c1)', 'var(--c2)', 'var(--c3)', 'var(--c4)', 'var(--c5)'],
    data(id) {
      const c = calcs[id];
      if (c) {
        const ins = c.inputs.map((i) => dash.data(i)); const bad = ins.find((s) => s.status !== 'ok');
        if (bad) return {status: bad.status, data: null};
        try { return {status: 'ok', data: c.fn(...ins.map((s) => s.data))}; } catch (e) { console.error('calc ' + id, e); return {status: 'error', data: null, message: String(e)}; }
      }
      if (!SOURCES[id]) return {status: 'missing', data: []};
      if (!cache[id]) { load(id); return {status: 'loading', data: []}; }
      return cache[id];
    },
    calc(id, o) { calcs[id] = o; },
    loader() {},
    draw(name, f) { if (f === undefined) { run(name); return; } draws[name] = f; schedule(); },
    onData(f) { onDatas.push(f); try { f(); } catch (e) { console.error(e); } },
    params() { return {}; }, setParams() {}, resetParams() {}, setLink() {}, refresh() {}
  };
  new ResizeObserver(() => { const w = document.documentElement.clientWidth; if (w !== lastW) { lastW = w; schedule(); } }).observe(document.documentElement);
})();
