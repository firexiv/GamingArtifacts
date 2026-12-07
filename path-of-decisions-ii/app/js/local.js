/* Path of Decisions II · local layer.
   Runs with no server: reference data from data/hub-data.js (or a newer copy pulled from the repo),
   personal data in this browser's storage, screenshots and header pictures in IndexedDB,
   optional AI for names and, with web search (Claude key or OpenRouter), build research.
   The app talks to PD2.db the way it would talk to a document database:
   db.collection(name).onSnapshot(cb) and db.doc('col/id').set|update|delete(). */
(function () {
  'use strict';
  const APP = '0.8';
  const FORMAT = 1;                      // save-file format; bump with a migration when it changes
  const DATA_FORMAT = 2;                 // newest data format this app reads (2 = core + league packs)
  const KEY = 'pd2-user', AIKEY = 'pd2-aicfg', REMOTEKEY = 'pd2-remote';
  const USERCOLS = ['profiles', 'groups', 'chars', 'people', 'goals', 'journal', 'progress', 'requests'];
  const PACKCOLS = ['builds', 'ladder', 'supports'];
  const CFG = Object.assign({ repo: '', branch: 'main', dir: '', appDir: '', tipUrl: '', tipLabel: 'Support', claudeUrl: '' }, window.PD2_CONFIG || {});
  const REPO = /^[\w.-]+\/[\w.-]+$/.test(CFG.repo || '') ? CFG.repo : '';
  const BRANCH = /^[\w.\/-]+$/.test(CFG.branch || '') ? CFG.branch : 'main';
  // the project's folder inside the repository ('' when it sits at the top), and the app's folder inside that
  const okDir = d => /^[\w.-]+(\/[\w.-]+)*$/.test(d || '') && !/(^|\/)\.\.?(\/|$)/.test(d) ? d : '';
  const DIR = okDir(CFG.dir), APPDIR = okDir(CFG.appDir);
  const SUB = p => (DIR ? DIR + '/' : '') + (p || '');          // a file in the project folder
  const APPSUB = p => SUB((APPDIR ? APPDIR + '/' : '') + (p || '')); // a file the app loads
  // the one-file copy carries its league packs inside the page
  const INLINE = (window.PD2_INLINE_PACKS && typeof window.PD2_INLINE_PACKS === 'object') ? window.PD2_INLINE_PACKS : null;
  // inside a Claude artifact view: no outside requests there, so no update checks
  const inClaude = () => { try { return !!(window.claude && typeof window.claude.use === 'function') || /(^|\.)(claude\.ai|claudeusercontent\.com)$/i.test(location.hostname); } catch (e) { return false; } };

  const clone = o => (o == null ? o : JSON.parse(JSON.stringify(o)));
  const isObj = v => !!v && typeof v === 'object' && !Array.isArray(v);
  function merge(a, b) {
    const o = isObj(a) ? { ...a } : {};
    for (const k of Object.keys(b || {})) {
      const v = b[k];
      o[k] = isObj(v) && isObj(o[k]) ? merge(o[k], v) : clone(v);
    }
    return o;
  }
  const err = (code, msg) => { const e = new Error(msg || code); e.code = code; return e; };
  const ls = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } },
    del(k) { try { localStorage.removeItem(k); } catch (e) { /* ignore */ } },
  };
  // version compare: "0.10" > "0.9"; data versions are YYYY.MM.DD
  const vcmp = (a, b) => {
    const x = String(a || '0').split('.').map(n => parseInt(n, 10) || 0), y = String(b || '0').split('.').map(n => parseInt(n, 10) || 0);
    for (let i = 0; i < Math.max(x.length, y.length); i++) { const d = (x[i] || 0) - (y[i] || 0); if (d) return d > 0 ? 1 : -1; }
    return 0;
  };

  /* ---------- IndexedDB key-value (screenshots, downloaded data) ---------- */
  const idb = (() => {
    let p = null;
    const open = () => p || (p = new Promise((res, rej) => {
      try {
        const r = indexedDB.open('pd2', 1);
        r.onupgradeneeded = () => { if (!r.result.objectStoreNames.contains('kv')) r.result.createObjectStore('kv'); };
        r.onsuccess = () => res(r.result);
        r.onerror = () => rej(r.error);
      } catch (e) { rej(e); }
    }));
    const run = (mode, fn) => open().then(d => new Promise((res, rej) => {
      const t = d.transaction('kv', mode); const req = fn(t.objectStore('kv'));
      t.oncomplete = () => res(req ? req.result : undefined); t.onerror = () => rej(t.error); t.onabort = () => rej(t.error);
    }));
    return {
      ok: () => open().then(() => true, () => false),
      get: k => run('readonly', s => s.get(k)),
      set: (k, v) => run('readwrite', s => s.put(v, k)),
      del: k => run('readwrite', s => s.delete(k)),
      keys: () => run('readonly', s => s.getAllKeys()),
    };
  })();

  /* ---------- data: bundled base + personal overlay ---------- */
  const okBase = b => isObj(b) && isObj(b.collections) && typeof b.version === 'string' && (+b.format || 1) <= DATA_FORMAT;
  const okPack = p => isObj(p) && typeof p.league === 'string' && isObj(p.collections);
  let base = okBase(window.PD2_DATA) ? window.PD2_DATA : { format: 2, version: '0', at: '', collections: {}, packs: {} };
  const bundled = base;
  const packs = {};      // leagueId -> pack loaded in memory
  const pending = {};    // leagueId -> promise while a pack loads
  let waiting = null;    // the pack a <script> is about to deliver
  window.PD2_PACK = p => { if (waiting && okPack(p)) waiting(p); };
  let user = null;     // { format, app, at, mode: 'demo'|'live', docs: { col: { id: {o:'set'|'patch'|'del', d} } } }
  const subs = {};
  let firstRun = false;

  function migrate(u) {
    if (!isObj(u)) return null;
    if (!isObj(u.docs)) u.docs = {};
    // format 1 is the first public format. Future formats convert older saves here, step by step.
    u.format = FORMAT;
    if (u.mode !== 'demo' && u.mode !== 'live') u.mode = 'live';
    return u;
  }
  function seedDemo() {
    const d = window.PD2_DEMO;
    const u = { format: FORMAT, app: APP, at: '', mode: d ? 'demo' : 'live', docs: {} };
    if (d) for (const c of Object.keys(d)) {
      u.docs[c] = {};
      for (const [id, doc] of Object.entries(d[c] || {})) u.docs[c][id] = { o: 'set', d: clone(doc) };
    }
    return u;
  }
  function load() {
    const raw = ls.get(KEY);
    if (raw) { try { user = migrate(JSON.parse(raw)); } catch (e) { user = null; } }
    if (!user) {
      firstRun = true;
      user = seedDemo();
      if (user.mode === 'demo') {
        const demoLg = Object.entries(base.collections.leagues || {}).find(([, l]) => l && l.demo);
        if (demoLg) ls.set('pd2-league', demoLg[0]);
      }
      save();
    }
  }
  function save() {
    user.app = APP; user.at = new Date().toISOString();
    if (!ls.set(KEY, JSON.stringify(user))) throw err('quota_exceeded', 'Browser storage is full.');
  }
  const ent = c => user.docs[c] || (user.docs[c] = {});
  function baseCol(c) {
    const own = (base.collections && base.collections[c]) || {};
    if (!PACKCOLS.includes(c)) return own;
    const out = { ...own };
    for (const p of Object.values(packs)) Object.assign(out, (p.collections && p.collections[c]) || {});
    return out;
  }
  function readCol(c) {
    const out = {}; const b = baseCol(c); const u = user.docs[c] || {};
    for (const id of Object.keys(b)) out[id] = b[id];
    for (const [id, e] of Object.entries(u)) {
      if (!e) continue;
      if (e.o === 'del') delete out[id];
      else if (e.o === 'set') out[id] = e.d;
      else if (e.o === 'patch') { if (b[id] !== undefined) out[id] = merge(b[id], e.d); } // patches wait for their league to load
    }
    return out;
  }
  function snapOf(c) {
    const m = readCol(c);
    return { docs: Object.keys(m).map(id => ({ id, data: () => clone(m[id]) })), metadata: { fromCache: false } };
  }
  function emit(c) {
    const set = subs[c]; if (!set || !set.size) return;
    const s = snapOf(c);
    for (const cb of set) { try { cb(s); } catch (e) { console.error(e); } }
  }
  const emitAll = () => { for (const c of Object.keys(subs)) emit(c); };
  // apply a change to one collection; roll back if the browser refuses to store it
  function change(c, fn) {
    const prev = JSON.stringify(user.docs[c] || {});
    try { fn(ent(c)); save(); }
    catch (e) { user.docs[c] = JSON.parse(prev); throw e.code ? e : err('unknown', String(e)); }
    emit(c);
  }
  const db = {
    collection(c) {
      return {
        onSnapshot(cb) {
          (subs[c] || (subs[c] = new Set())).add(cb);
          setTimeout(() => { try { cb(snapOf(c)); } catch (e) { console.error(e); } }, 0);
          return () => subs[c].delete(cb);
        },
      };
    },
    doc(path) {
      const [c, id] = String(path).split('/');
      if (!c || !id) throw err('invalid_argument', 'Bad path');
      return {
        set: async d => change(c, E => { E[id] = { o: 'set', d: clone(d) }; }),
        update: async d => change(c, E => {
          const e = E[id];
          if (e && (e.o === 'set' || e.o === 'patch')) e.d = merge(e.d, d);
          else if (!e && baseCol(c)[id] !== undefined) E[id] = { o: 'patch', d: clone(d) };
          else throw err('not_found', 'No such record');
        }),
        delete: async () => change(c, E => { if (baseCol(c)[id] !== undefined) E[id] = { o: 'del' }; else delete E[id]; }),
      };
    },
  };

  /* ---------- screenshots ---------- */
  const urls = {};
  let assetsOn = false;
  const assets = {
    async upload(blob) {
      const id = 'img-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
      await idb.set('a:' + id, blob);
      urls[id] = URL.createObjectURL(blob);
      return { id };
    },
    async delete(id) {
      if (urls[id]) { try { URL.revokeObjectURL(urls[id]); } catch (e) { /* ignore */ } delete urls[id]; }
      await idb.del('a:' + id);
    },
  };
  async function loadAssets() {
    try {
      for (const k of await idb.keys()) {
        if (String(k).startsWith('a:')) { const b = await idb.get(k); if (b) urls[String(k).slice(2)] = URL.createObjectURL(b); }
      }
    } catch (e) { /* no screenshots this time */ }
  }
  const toDataUrl = b => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error); r.readAsDataURL(b); });
  const fromDataUrl = async u => (await fetch(u)).blob();

  /* ---------- backup and restore ---------- */
  async function exportAll() {
    const a = {};
    if (assetsOn) {
      try { for (const k of await idb.keys()) if (String(k).startsWith('a:')) { const b = await idb.get(k); if (b) a[String(k).slice(2)] = await toDataUrl(b); } }
      catch (e) { /* screenshots left out */ }
    }
    return { app: 'path-of-decisions-ii', format: FORMAT, appVersion: APP, exportedAt: new Date().toISOString(), user: clone(user), assets: a };
  }
  function checkBackup(o) {
    if (!isObj(o) || o.app !== 'path-of-decisions-ii' || !isObj(o.user) || !isObj(o.user.docs)) throw err('bad_file', 'Not a Path of Decisions II backup.');
    if ((+o.format || 0) > FORMAT) throw err('too_new', 'This backup is from a newer version. Update the app first.');
  }
  async function importAll(o) {
    checkBackup(o);
    const u = migrate(clone(o.user));
    const prev = user; user = u;
    try { save(); } catch (e) { user = prev; throw e; }
    if (assetsOn) {
      try {
        for (const k of await idb.keys()) if (String(k).startsWith('a:')) await idb.del(k);
        for (const id of Object.keys(urls)) { try { URL.revokeObjectURL(urls[id]); } catch (e) { /* ignore */ } delete urls[id]; }
        for (const [id, du] of Object.entries(o.assets || {})) {
          if (!/^[\w-]{8,80}$/.test(id) || !/^data:image\/(png|jpeg|webp|gif);base64,/.test(String(du))) continue;
          const b = await fromDataUrl(du); await idb.set('a:' + id, b); urls[id] = URL.createObjectURL(b);
        }
      } catch (e) { /* records restored; some screenshots may be missing */ }
    }
    emitAll();
  }

  /* ---------- demo ---------- */
  function goLive() {
    const prev = JSON.stringify(user);
    for (const c of USERCOLS) delete user.docs[c];
    user.mode = 'live';
    try { save(); } catch (e) { user = JSON.parse(prev); throw e; }
    emitAll();
  }

  /* ---------- updates from the repo ---------- */
  const rawUrl = p => REPO ? `https://raw.githubusercontent.com/${REPO}/${BRANCH}/${APPSUB(p)}` : '';
  async function getText(u) {
    const ctl = typeof AbortController === 'function' ? new AbortController() : null;
    const t = ctl ? setTimeout(() => ctl.abort(), 15000) : 0;
    try {
      const r = await fetch(u, { cache: 'no-store', signal: ctl ? ctl.signal : undefined });
      if (!r.ok) throw err('http', 'HTTP ' + r.status);
      return await r.text();
    } catch (e) { throw e.code ? e : err('network', 'Could not reach GitHub.'); }
    finally { if (t) clearTimeout(t); }
  }
  function readRemote() { try { return JSON.parse(ls.get(REMOTEKEY) || 'null'); } catch (e) { return null; } }
  async function checkRemote(force) {
    if (!REPO || inClaude()) return null;
    const r = readRemote();
    if (!force && r && Date.now() - (r.checked || 0) < 12 * 3600e3) return r;
    try {
      const v = JSON.parse(await getText(rawUrl('version.json')));
      const out = { app: String(v.app || ''), data: String(v.data || ''), notes: String(v.notes || '').slice(0, 300), checked: Date.now() };
      ls.set(REMOTEKEY, JSON.stringify(out));
      return out;
    } catch (e) { return r; }
  }
  /* ---------- league packs ---------- */
  const packInfo = id => (base.packs && base.packs[id]) || null;
  let chain = Promise.resolve();
  function injectPack(id, file) {
    // one <script> at a time, so each pack lands with the right league
    const run = () => new Promise(res => {
      const el = document.createElement('script');
      let settled = false;
      const done = p => { if (settled) return; settled = true; waiting = null; el.remove(); res(p && p.league === id ? p : null); };
      waiting = done;
      el.onerror = () => done(null);
      el.onload = () => done(null);
      el.src = file;
      document.head.appendChild(el);
    });
    const p = chain.then(run, run);
    chain = p.then(() => null, () => null);
    return p;
  }
  async function loadPack(id) {
    if (!id || packs[id]) return true;
    const info = packInfo(id);
    if (!info) return false;
    if (pending[id]) return pending[id];
    pending[id] = (async () => {
      let p = null;
      try { const c = await idb.get('pack:' + id); if (okPack(c) && vcmp(c.version, info.version) >= 0) p = c; } catch (e) { /* use the file */ }
      if (!p && INLINE && okPack(INLINE[id]) && INLINE[id].league === id) p = INLINE[id];
      if (!p && /^[\w./-]+\.js$/.test(info.file || '') && !/\.\./.test(info.file)) p = await injectPack(id, info.file);
      delete pending[id];
      if (!p) return false;
      packs[id] = p;
      for (const c of PACKCOLS) emit(c);
      return true;
    })();
    return pending[id];
  }
  const loadPacks = ids => Promise.all([...new Set((ids || []).filter(Boolean))].map(loadPack));
  // leagues worth loading at start: the one on screen and the ones the profiles' characters play in
  function startLeagues() {
    const ids = [ls.get('pd2-league') || ''];
    const lgs = base.collections.leagues || {};
    const d = base.collections.meta && base.collections.meta.settings && base.collections.meta.settings.defaultLeague;
    if (user.mode === 'demo') { const dl = Object.keys(lgs).find(k => lgs[k] && lgs[k].demo); if (dl) ids.push(dl); }
    else if (d) ids.push(d);
    for (const e of Object.values(user.docs.chars || {})) if (e && e.d && e.d.lg) ids.push(e.d.lg);
    return ids;
  }

  /* ---------- updates from the repo ---------- */
  const parseData = t => JSON.parse(String(t).trim().replace(/^window\.PD2_DATA\s*=\s*/, '').replace(/;\s*$/, ''));
  const parsePack = t => JSON.parse(String(t).trim().replace(/^window\.PD2_PACK\(\s*/, '').replace(/\)\s*;?\s*$/, ''));
  const NEWKEY = 'pd2-new';
  async function updateData() {
    if (!REPO || inClaude()) throw err('no_repo', 'No repository set.');
    let j;
    try { j = parseData(await getText(rawUrl('data/hub-data.js'))); } catch (e) { throw e.code === 'network' ? e : err('bad_data', 'The data file did not read.'); }
    if (isObj(j) && (+j.format || 1) > DATA_FORMAT) throw err('too_new', 'This data needs a newer version of the app.');
    if (!okBase(j)) throw err('bad_data', 'The data file did not read.');
    if (vcmp(j.version, base.version) <= 0) return { same: true, version: base.version };
    // packs that changed: compare against what this device has now
    const changed = Object.entries(j.packs || {}).filter(([id, info]) => !packInfo(id) || vcmp(info.version, packInfo(id).version) > 0).map(([id]) => id);
    await loadPacks(changed.filter(id => packInfo(id)));
    const fresh = {};
    for (const id of changed) {
      const info = j.packs[id];
      if (!/^[\w./-]+\.js$/.test(info.file || '') || /\.\./.test(info.file)) continue;
      let p; try { p = parsePack(await getText(rawUrl(info.file))); } catch (e) { throw e.code === 'network' ? e : err('bad_data', 'A league file did not read.'); }
      if (!okPack(p) || p.league !== id) throw err('bad_data', 'A league file did not read.');
      fresh[id] = p;
    }
    // what's new, for the sheet after the update
    const nb = [];
    for (const [id, p] of Object.entries(fresh)) {
      const old = (packs[id] && packs[id].collections.builds) || {};
      for (const [bid, b] of Object.entries(p.collections.builds || {})) if (!old[bid] && nb.length < 200) nb.push({ id: bid, league: id, name: String((b && b.name) || '').slice(0, 80) });
    }
    const nl = Object.keys(j.collections.leagues || {}).filter(id => !(base.collections.leagues || {})[id]);
    const lad = Object.entries(fresh).filter(([id, p]) => p.collections.ladder && p.collections.ladder[id] && (!packs[id] || !packs[id].collections.ladder || !packs[id].collections.ladder[id] || packs[id].collections.ladder[id].at !== p.collections.ladder[id].at)).map(([id]) => id);
    // keep what was there for Undo
    const prev = { core: base === bundled ? null : base, packs: {} };
    for (const id of Object.keys(fresh)) prev.packs[id] = packs[id] || null;
    try {
      await idb.set('prev', prev);
      for (const [id, p] of Object.entries(fresh)) await idb.set('pack:' + id, p);
      await idb.set('base', j);
    } catch (e) { /* kept for this visit only */ }
    base = j;
    for (const [id, p] of Object.entries(fresh)) packs[id] = p;
    const info = { version: j.version, at: new Date().toISOString(), builds: nb, leagues: nl.map(id => j.collections.leagues[id].name || id), numbers: lad.length };
    ls.set(NEWKEY, JSON.stringify(info));
    emitAll();
    const out = [];
    if (nl.length) out.push(nl.length + (nl.length === 1 ? ' new league' : ' new leagues'));
    if (nb.length) out.push(nb.length + (nb.length === 1 ? ' new build' : ' new builds'));
    if (lad.length) out.push('numbers refreshed');
    return { same: false, version: j.version, summary: out.length ? out.join(', ') : 'details refreshed', news: info };
  }
  async function canUndo() { try { return !!(await idb.get('prev')); } catch (e) { return false; } }
  async function undoData() {
    const prev = await idb.get('prev');
    if (!prev) throw err('nothing', 'Nothing to undo.');
    if (prev.core && okBase(prev.core)) await idb.set('base', prev.core); else await idb.del('base');
    for (const [id, p] of Object.entries(prev.packs || {})) { if (p && okPack(p)) await idb.set('pack:' + id, p); else await idb.del('pack:' + id); }
    await idb.del('prev');
    ls.del(NEWKEY);
  }
  function readNews() { try { return JSON.parse(ls.get(NEWKEY) || 'null'); } catch (e) { return null; } }

  /* ---------- AI for names ---------- */
  let claudeSample = null;
  const AI_DEFAULT = { mode: 'builtin', prov: '', key: '', model: '', base: '' };
  // OpenAI-compatible providers. OpenAI's own API is not here: it refuses requests made from web pages.
  const PROVS = {
    openrouter: { name: 'OpenRouter', base: 'https://openrouter.ai/api/v1' },
    ollama: { name: 'Ollama', base: 'http://localhost:11434/v1' },
    lmstudio: { name: 'LM Studio', base: 'http://localhost:1234/v1' },
    custom: { name: 'Other', base: '' },
  };
  const CLAUDE_MODEL = 'claude-haiku-5-5';
  function aiCfg() {
    let c; try { c = Object.assign({}, AI_DEFAULT, JSON.parse(ls.get(AIKEY) || '{}')); } catch (e) { c = { ...AI_DEFAULT }; }
    if (!['builtin', 'claude', 'anthropic', 'openai'].includes(c.mode)) c.mode = 'builtin';
    if (c.mode === 'claude' && !claudeSample) c.mode = 'builtin';
    if (c.mode === 'openai' && !PROVS[c.prov]) c.prov = 'custom';
    return c;
  }
  const LABEL = { builtin: 'Built-in generator', claude: 'Written by Claude', anthropic: 'Written by Claude', openai: 'Written by your model' };
  const STATUS = c => c.mode === 'openai' ? PROVS[c.prov].name + (c.model ? ' · ' + c.model : '')
    : ({ builtin: 'Not connected', claude: 'Claude', anthropic: 'Claude · your key' })[c.mode];
  const SYL = {
    a: ['Ash', 'Vel', 'Mor', 'Kar', 'Thal', 'Bryn', 'Cor', 'Dra', 'Eld', 'Fen', 'Gal', 'Hal', 'Ith', 'Jor', 'Kel', 'Lun', 'Mir', 'Nor', 'Or', 'Pyr', 'Quel', 'Ryn', 'Sar', 'Tor', 'Ul', 'Vor', 'Wyn', 'Yr', 'Zel', 'Grim', 'Sil', 'Cin', 'Bram', 'Dusk', 'Gloam', 'Mar', 'Rav', 'Salt', 'Thorn', 'Umb', 'Van', 'Wrath', 'Kes', 'Bel', 'Ost', 'Ves', 'Crow', 'Hex', 'Iv', 'Neth'],
    b: ['a', 'e', 'i', 'o', 'u', 'ae', 'ia', 'ei', 'ou', 'y', '', '', ''],
    c: ['ra', 'ric', 'vain', 'mere', 'wick', 'gard', 'hold', 'moor', 'fall', 'reth', 'dris', 'mond', 'nar', 'lith', 'vyr', 'sk', 'th', 'x', 'n', 's', 'dor', 'grave', 'crest', 'song', 'bane', 'wyn', 'ros', 'tess', 'ka', 'lor', 'mar', 'riel', 'gast', 'vane', 'ward', 'hel'],
    w: ['Ash', 'Bone', 'Briar', 'Cinder', 'Dread', 'Ember', 'Frost', 'Gloom', 'Hollow', 'Iron', 'Marrow', 'Night', 'Raven', 'Rune', 'Salt', 'Shade', 'Storm', 'Thorn', 'Vale', 'Wraith', 'Rot', 'Grave', 'Sable', 'Wyrm'],
  };
  const pick = a => a[Math.floor(Math.random() * a.length)];
  function oneName() {
    if (Math.random() < 0.15) return pick(SYL.w) + '_' + pick(SYL.w);
    let n = pick(SYL.a) + pick(SYL.b) + pick(SYL.c);
    if (Math.random() < 0.25) n += pick(SYL.b.filter(Boolean)) + pick(SYL.c);
    return n.replace(/(.)\1\1/g, '$1$1');
  }
  function builtinNames(have) {
    const seen = new Set((have || []).map(x => String(x).toLowerCase())); const out = [];
    for (let i = 0; i < 400 && out.length < 10; i++) {
      const n = oneName().slice(0, 20);
      if (n.length >= 4 && !seen.has(n.toLowerCase())) { seen.add(n.toLowerCase()); out.push(n); }
    }
    return out;
  }
  const arrFrom = t => { const m = String(t || '').match(/\[[\s\S]*\]/); if (!m) throw err('bad_reply', 'No list came back.'); return JSON.parse(m[0]); };
  async function http(u, opts) {
    let r;
    try { r = await fetch(u, opts); } catch (e) { throw err('network', 'Could not reach the AI.'); }
    if (r.ok) return r.json();
    let detail = '';
    try { const j = await r.json(); const m = j && ((j.error && (j.error.message || j.error)) || j.message); detail = typeof m === 'string' ? m.slice(0, 160) : ''; } catch (e) { /* no body */ }
    const code = r.status === 401 || r.status === 403 ? 'bad_key' : r.status === 402 ? 'no_credit' : r.status === 404 ? 'no_model' : r.status === 429 ? 'rate_limited' : 'http';
    const e = err(code, { bad_key: 'The key was refused.', no_credit: 'Out of credit.', no_model: 'Model not found.', rate_limited: 'Too many requests.' }[code] || 'HTTP ' + r.status);
    e.detail = detail; throw e;
  }
  const ANTH = key => ({ 'content-type': 'application/json', 'x-api-key': key, 'anthropic-version': '2023-06-01', 'anthropic-dangerous-direct-browser-access': 'true' });
  const baseOf = c => (c.base || (PROVS[c.prov] || {}).base || '').replace(/\/+$/, '');
  async function ask(c, prompt, max) {
    if (c.mode === 'anthropic') {
      if (!c.key) throw err('bad_key', 'No key set.');
      const j = await http('https://api.anthropic.com/v1/messages', { method: 'POST', headers: ANTH(c.key),
        body: JSON.stringify({ model: c.model || CLAUDE_MODEL, max_tokens: max || 600, messages: [{ role: 'user', content: prompt }] }) });
      return ((j.content || []).find(x => x && x.type === 'text') || {}).text || '';
    }
    const b = baseOf(c);
    if (!b) throw err('no_base', 'No address set.');
    if (!c.model) throw err('no_model', 'No model set.');
    const h = { 'content-type': 'application/json' }; if (c.key) h.authorization = 'Bearer ' + c.key;
    const body = { model: c.model, messages: [{ role: 'user', content: prompt }] }; if (max) body.max_tokens = max;
    const j = await http(b + '/chat/completions', { method: 'POST', headers: h, body: JSON.stringify(body) });
    return (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || '';
  }
  // strict: let a network or key error through instead of an empty list
  async function models(c, strict) {
    try {
      if (c.mode === 'anthropic') {
        if (!c.key) return [];
        const j = await http('https://api.anthropic.com/v1/models?limit=100', { headers: ANTH(c.key) });
        return (j.data || []).map(m => m && m.id).filter(Boolean);
      }
      const b = baseOf(c); if (!b) return [];
      const h = {}; if (c.key) h.authorization = 'Bearer ' + c.key;
      const j = await http(b + '/models', { headers: h });
      return [...new Set((j.data || j.models || []).map(m => m && (m.id || m.name)).filter(Boolean))].sort();
    } catch (e) { if (strict) throw e; return []; }
  }

  /* ---------- research with the visitor's own AI (needs web search: a Claude key or OpenRouter) ---------- */
  // Sources the research may use. Leads come only from these, and only from pages the search itself returned.
  const SITES = { 'maxroll.gg': 'Maxroll', 'mobalytics.gg': 'Mobalytics', 'youtube.com': 'YouTube', 'youtu.be': 'YouTube', 'poe.ninja': 'poe.ninja',
    'poe2db.tw': 'poe2db', 'poe2wiki.net': 'PoE2 Wiki', 'pathofexile.com': 'Path of Exile', 'poebuilds.cc': 'poebuilds.cc' };
  const OKSITES = Object.keys(SITES);
  // never read for a lead: wiki mirrors, content farms, currency sellers
  const BLOCKED = ['fextralife.com', 'u4n.com', 'playerauctions.com', 'eneba.com', 'g2g.com', 'mmojugg.com', 'mmogah.com', 'odealo.com', 'aoeah.com', 'poecurrency.com', 'game8.co'];
  const SEARCH_COST = 0.01; // Claude API web search: $10 per 1,000 searches
  const hostOf = u => { try { return new URL(u).hostname.toLowerCase().replace(/^(www|m)\./, ''); } catch (e) { return ''; } };
  const onList = (h, list) => list.find(d => h === d || h.endsWith('.' + d)) || '';
  const siteOf = u => SITES[onList(hostOf(u), OKSITES)] || '';
  function ytId(u) {
    try {
      const x = new URL(u); const h = x.hostname.toLowerCase().replace(/^(www|m)\./, '');
      if (h === 'youtu.be') return x.pathname.slice(1).split('/')[0];
      if (h.endsWith('youtube.com')) return x.searchParams.get('v') || (x.pathname.match(/^\/(?:shorts|live|embed)\/([\w-]{6,})/) || [])[1] || '';
    } catch (e) { /* not a URL */ }
    return '';
  }
  // one form per page, so the same guide is recognised however it was linked
  function normUrl(u) {
    const y = ytId(u); if (y) return 'yt:' + y;
    try {
      const x = new URL(String(u).trim()); x.hash = '';
      for (const k of [...x.searchParams.keys()]) if (/^utm_|^ref$|^fbclid$/.test(k)) x.searchParams.delete(k);
      return (x.hostname.toLowerCase().replace(/^(www|m)\./, '') + x.pathname.replace(/\/+$/, '') + (x.search || '')).toLowerCase();
    } catch (e) { return ''; }
  }
  const okHttps = u => typeof u === 'string' && /^https:\/\/[^\s"<>]+$/i.test(u.trim()) ? u.trim() : '';
  const clean = (v, n) => String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
  const objFrom = t => { const m = String(t || '').match(/\{[\s\S]*\}/); if (!m) throw err('bad_reply', 'Nothing came back.'); return JSON.parse(m[0]); };
  const hash = t => { let h = 2166136261; for (const ch of String(t)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  function canResearch(c) {
    if (inClaude()) return false; // the Claude view blocks outside requests
    c = c || aiCfg();
    return (c.mode === 'anthropic' && !!c.key) || (c.mode === 'openai' && c.prov === 'openrouter' && !!c.key && !!c.model);
  }
  // one request with web tools; returns the answer text and every page the search or fetch returned
  async function webAsk(c, prompt, o) {
    const found = new Set(); let text = '', searches = 0;
    if (c.mode === 'anthropic') {
      const tool = o.fetch
        ? { type: 'web_fetch_20250910', name: 'web_fetch', max_uses: 1, max_content_tokens: 12000, blocked_domains: BLOCKED }
        : { type: 'web_search_20250305', name: 'web_search', max_uses: o.uses || 5, allowed_domains: OKSITES };
      const msgs = [{ role: 'user', content: prompt }];
      for (let i = 0; i < 4; i++) {
        const j = await http('https://api.anthropic.com/v1/messages', { method: 'POST', headers: ANTH(c.key),
          body: JSON.stringify({ model: c.model || CLAUDE_MODEL, max_tokens: o.max || 3000, messages: msgs, tools: [tool] }) });
        const blocks = Array.isArray(j.content) ? j.content : [];
        for (const b of blocks) {
          if (!b) continue;
          if (b.type === 'web_search_tool_result' && Array.isArray(b.content)) for (const r of b.content) { if (r && r.url) found.add(normUrl(r.url)); }
          if (b.type === 'web_fetch_tool_result' && b.content && b.content.type === 'web_fetch_result' && b.content.url) found.add(normUrl(b.content.url));
        }
        searches += +((j.usage && j.usage.server_tool_use && j.usage.server_tool_use.web_search_requests) || 0);
        text = blocks.filter(b => b && b.type === 'text').map(b => b.text || '').join('');
        if (j.stop_reason !== 'pause_turn') break;
        msgs.push({ role: 'assistant', content: blocks }); // a long search paused: send it back to carry on
      }
    } else {
      const params = o.fetch ? { max_results: 3, max_total_results: 3, allowed_domains: [hostOf(o.fetch)] }
        : { max_results: 5, max_total_results: (o.uses || 5) * 5, allowed_domains: OKSITES };
      const j = await http(baseOf(c) + '/chat/completions', { method: 'POST', headers: { 'content-type': 'application/json', authorization: 'Bearer ' + c.key },
        body: JSON.stringify({ model: c.model, max_tokens: o.max || 3000, messages: [{ role: 'user', content: prompt }], tools: [{ type: 'openrouter:web_search', parameters: params }] }) });
      const m = (j.choices && j.choices[0] && j.choices[0].message) || {};
      text = typeof m.content === 'string' ? m.content : '';
      for (const a of (m.annotations || [])) { const u = a && ((a.url_citation && a.url_citation.url) || a.url); if (u) found.add(normUrl(u)); }
      searches = +((j.usage && j.usage.server_tool_use_details && j.usage.server_tool_use_details.web_search_requests) || 0);
    }
    found.delete('');
    return { text, found, searches };
  }
  // Find guides and videos for one ascendancy. Returns lead records ready to save; nothing is saved here.
  async function researchAsc(q) {
    const c = aiCfg();
    if (!canResearch(c)) throw err('no_web', 'Research needs a Claude key or OpenRouter.');
    const L = q.league, pre = !!q.prelaunch;
    const skip = [...new Set((q.skip || []).map(okHttps).filter(Boolean))].slice(0, 40);
    const prompt = [
      'You research Path of Exile 2 builds for a fan-made build planner.',
      `League: ${L.name} (patch ${L.patch}).` + (pre && L.start ? ` It starts ${L.start}, so guides for it are pre-launch plans.` : ''),
      `Class: ${q.cls.name}. Ascendancy: ${q.asc.name}.`,
      `Search the web for build guides and build videos for the ${q.asc.name} made for patch ${L.patch}. Find up to 5 written guides and up to 5 videos. For each kind, mark up to 3 popular ones "top" and up to 2 lesser-known ones worth trying "wildcard".`,
      'Rules:',
      '- Use only pages your searches returned. Never make up a link, a build name, a skill or gem name, or a number.',
      `- Only include pages made or updated for patch ${L.patch}. Leave out older patches.`,
      '- Written guides from maxroll.gg, mobalytics.gg, poe.ninja or poe2db.tw. Videos from youtube.com.',
      skip.length ? '- Skip these links, they are listed already: ' + skip.join(' ') : '',
      '- "reason" is one short sentence in your own words, at most 160 characters: what the build does and who it suits. Do not copy text from the page.',
      'Reply with only a JSON array, no other text:',
      '[{"name":"short build name, like Fireball Infernalist","url":"the page link","kind":"guide or video","title":"the page\'s own title","creator":"author or channel, or empty","published":"YYYY-MM-DD or empty","mainSkill":"main skill as the page names it, or empty","pick":"top or wildcard","reason":"..."}]',
      'If nothing fits, reply [].',
    ].filter(Boolean).join('\n');
    const r = await webAsk(c, prompt, { uses: q.uses || 5, max: 3000 });
    let list; try { list = arrFrom(r.text); } catch (e) { list = []; }
    const seen = new Set(skip.map(normUrl)); const out = []; const n = { guide: 0, video: 0 };
    const day = new Date().toISOString().slice(0, 10);
    for (const x of Array.isArray(list) ? list : []) {
      if (!isObj(x)) continue;
      const u = okHttps(x.url); const k = u && normUrl(u);
      if (!k || seen.has(k) || !r.found.has(k)) continue;            // only pages the search returned, and only new ones
      const site = siteOf(u); if (!site) continue;
      const source = site === 'YouTube' ? 'video' : 'guide';
      if (n[source] >= 5) continue;
      const name = clean(x.name || x.title, 80); if (!name) continue;
      seen.add(k); n[source]++;
      const creator = clean(x.creator, 60), published = /^\d{4}-\d{2}-\d{2}$/.test(String(x.published || '')) ? x.published : '', mainSkill = clean(x.mainSkill, 50);
      const thin = !creator || !mainSkill;
      out.push({ id: 'ai-' + q.asc.id + '-' + hash(k), doc: {
        kind: 'lead', by: 'ai', league: L.id, patch: L.patch, classId: q.cls.id, ascId: q.asc.id, mainSkill, ninjaSkill: '',
        name, title: clean(x.title, 120), url: u, site, source, creator, published, pick: x.pick === 'wildcard' ? 'wildcard' : 'top', rank: n[source],
        rationale: clean(x.reason, 200), note: [pre ? 'Pre-launch: found before the league started.' : '', thin ? 'Unconfirmed: some details were missing from the page.' : ''].filter(Boolean).join(' '),
        tags: [], status: 'current', confidence: thin ? 'low' : 'medium', checkedAt: day, example: false } });
    }
    return { leads: out, searches: r.searches };
  }
  // Read one page for Add a link: title, class, ascendancy, main skill and a short reason.
  async function readLink(u, classes) {
    const c = aiCfg();
    if (!canResearch(c)) throw err('no_web', 'Reading a page needs a Claude key or OpenRouter.');
    u = okHttps(u); if (!u) throw err('bad_url', 'Links need https.');
    if (onList(hostOf(u), BLOCKED)) throw err('blocked', 'That site isn’t used as a source here.');
    const cl = (classes || []).map(x => `${x.id} (${x.name}): ` + (x.asc || []).map(a => `${a.id} (${a.name})`).join(', ')).join('\n');
    const prompt = [
      `Read this Path of Exile 2 build guide or video: ${u}`,
      'Reply with only a JSON object, no other text:',
      '{"title":"the page\'s own title","classId":"class id from the list, or empty","ascId":"ascendancy id from the list, or empty","mainSkill":"main skill as the page names it, or empty","patch":"game patch the page is for, or empty","reason":"one short sentence in your own words, at most 160 characters: what the build does and who it suits"}',
      'Classes and ascendancies (id (name)):', cl,
      'Never make up anything the page doesn\'t say. Do not copy text from the page. If you can\'t read the page, reply {}.',
    ].join('\n');
    const r = await webAsk(c, prompt, { fetch: u, max: 800 });
    if (!r.found.has(normUrl(u))) throw err('not_read', 'Couldn’t read that page.');
    let o; try { o = objFrom(r.text); } catch (e) { throw err('not_read', 'Couldn’t read that page.'); }
    const cls = (classes || []).find(x => x.id === o.classId);
    const asc = cls && (cls.asc || []).find(a => a.id === o.ascId);
    const skill = clean(o.mainSkill, 50), patch = clean(o.patch, 12), reason = clean(o.reason, 200);
    return { name: clean(o.title, 60), classId: cls ? cls.id : '', ascId: asc ? asc.id : '',
      note: [skill ? 'Main skill: ' + skill + '.' : '', patch ? 'Patch ' + patch + '.' : '', reason].filter(Boolean).join(' ') };
  }
  const ai = {
    isAI: () => aiCfg().mode !== 'builtin',
    status: () => STATUS(aiCfg()),
    label: () => LABEL[aiCfg().mode],
    hasClaude: () => !!claudeSample,
    provs: PROVS, claudeModel: CLAUDE_MODEL,
    canResearch: () => canResearch(), researchAsc, readLink,
    // what one run may cost, in plain words
    researchCost: n => aiCfg().mode === 'anthropic' ? `Uses up to ${n} web searches with your Claude key (about $${(n * SEARCH_COST).toFixed(2)}), plus the AI’s own use.` : `Uses up to ${n} web searches through OpenRouter, billed by OpenRouter, plus the model’s own use.`,
    async json(prompt, o) {
      const c = aiCfg(); const have = (o && o.have) || [];
      if (c.mode === 'builtin') return builtinNames(have);
      if (c.mode === 'claude') return claudeSample.json(prompt, { model: 'claude-sonnet-5-5', modelTier: 'default', cache: false });
      return arrFrom(await ask(c, prompt));
    },
    // Test a setup before saving it: lists models where the service allows, then sends one tiny request.
    async test(c) {
      let list = [], lerr = null;
      try { list = await models(c, true); } catch (e) { lerr = e; }
      if (c.mode !== 'anthropic' && !c.model) {
        // nothing listed because the service is off, blocked or refused the key: say that, not "add a model"
        if (lerr && (lerr.code === 'network' || lerr.code === 'bad_key')) return { ok: false, code: lerr.code, msg: lerr.message, detail: lerr.detail || '', models: [] };
        // OpenRouter lists models without a key, so check the key before saying it's connected
        if (c.prov === 'openrouter') {
          if (!c.key) return { ok: false, code: 'bad_key', msg: 'No key set.', models: list };
          try { await http(baseOf(c) + '/key', { headers: { authorization: 'Bearer ' + c.key } }); }
          catch (e) { return { ok: false, code: e.code || 'http', msg: e.message, detail: e.detail || '', models: list }; }
        }
        return { ok: false, code: 'no_model', models: list };
      }
      try { await ask(c, 'Reply with the single word OK.', 16); return { ok: true, models: list, msg: 'Connected. ' + (c.model || CLAUDE_MODEL) + ' answered.' }; }
      catch (e) { return { ok: false, code: e.code || 'http', msg: e.message, detail: e.detail || '', models: list }; }
    },
  };

  /* ---------- links ---------- */
  const gh = p => REPO ? `https://github.com/${REPO}${p || ''}` : '';
  const fileUrl = p => gh(`/blob/${BRANCH}/${SUB(p)}`);
  const issuesUrl = () => DIR ? gh('/issues?q=' + encodeURIComponent('is:issue label:' + DIR.split('/').pop())) : gh('/issues');
  function suggestUrl(o) {
    if (!REPO) return '';
    const q = new URLSearchParams({ template: 'pod2-suggest-build.yml', title: 'Build suggestion' });
    if (o && o.league) q.set('league', o.league);
    if (o && o.cls) q.set('class', o.cls + (o.asc ? ' · ' + o.asc : ''));
    if (o && o.url) q.set('link', o.url);
    return gh('/issues/new?' + q.toString());
  }

  /* ---------- start ---------- */
  load();
  const ready = (async () => {
    try {
      const cached = await idb.get('base');
      if (okBase(cached) && vcmp(cached.version, base.version) > 0) base = cached;
    } catch (e) { /* bundled data it is */ }
    await loadPacks(startLeagues());
    assetsOn = await idb.ok();
    if (assetsOn) await loadAssets();
  })();

  window.PD2 = {
    APP, FORMAT, db, ai, repo: REPO, cfg: CFG,
    inClaude, canUpdate: () => !!REPO && !inClaude(), normUrl, siteOf,
    ready: () => ready,
    firstRun: () => firstRun,
    mode: () => (user && user.mode) || 'live',
    goLive,
    assets: () => (assetsOn ? assets : null),
    assetUrl: id => urls[id] || '',
    exportAll, importAll,
    dataVersion: () => base.version, dataAt: () => base.at, bundledVersion: () => bundled.version,
    checkRemote, readRemote, updateData, canUndo, undoData, readNews, clearNews: () => ls.del(NEWKEY), newer: (a, b) => vcmp(a, b) > 0,
    loadPack, loadPacks, packLoaded: id => !!packs[id] || !packInfo(id),
    setClaude: s => { claudeSample = s || null; },
    aiCfg, setAi: c => ls.set(AIKEY, JSON.stringify(Object.assign({}, AI_DEFAULT, c))),
    suggestUrl, issuesUrl, fileUrl, repoUrl: () => (DIR ? gh(`/tree/${BRANCH}/${DIR}`) : gh('')), releasesUrl: () => gh('/releases'),
  };
})();
