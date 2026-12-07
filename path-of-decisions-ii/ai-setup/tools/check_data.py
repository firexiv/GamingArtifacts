#!/usr/bin/env python3
"""Path of Decisions II · data check.

Reads data/hub-data.js, every league pack it lists, and version.json, and reports
anything that would break the app or mislead a reader. Run it before publishing data:

    python3 tools/check_data.py

Exits with 1 when it finds an error, so the GitHub workflow fails the same way.
Warnings are printed but don't fail the check.
"""
import json, os, re, sys
from datetime import date

def _find_app():
    """The app folder: the one holding data/hub-data.js. Works from ai-setup/tools in a copy of the
    project folder (../../app), from older flat copies, or with the folder given as the first argument."""
    import sys as _s
    if len(_s.argv) > 1 and os.path.isfile(os.path.join(_s.argv[1], 'data', 'hub-data.js')):
        return os.path.abspath(_s.argv[1])
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(5):
        for c in (os.path.join(d, 'app'), d):
            if os.path.isfile(os.path.join(c, 'data', 'hub-data.js')):
                return c
        d = os.path.dirname(d)
    _s.exit('Could not find the app folder (the one with data/hub-data.js). Give its path: python3 check_data.py path/to/app')


ROOT = _find_app()
APP_DATA_FORMAT = 2
errors, warnings = [], []
err = lambda m: errors.append(m)
warn = lambda m: warnings.append(m)

VER = re.compile(r'^\d{4}\.\d{2}\.\d{2}(\.\d+)?$')
DAY = re.compile(r'^\d{4}-\d{2}-\d{2}$')
ID = re.compile(r'^[a-z0-9][a-z0-9-]*$')
BUILD_ID = re.compile(r'^[\w-]{1,120}$')
PACK_FILE = re.compile(r'^data/leagues/[\w-]+\.js$')


def read(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read()


def unwrap(text, start, end, name):
    t = text.strip()
    if not t.startswith(start) or not t.endswith(end):
        err(f'{name}: must start with "{start}" and end with "{end}".')
        return None
    try:
        return json.loads(t[len(start):-len(end)])
    except json.JSONDecodeError as e:
        err(f'{name}: not valid JSON ({e.msg}, line {e.lineno}).')
        return None


def vkey(v):
    return [int(x) for x in str(v).split('.')]


def ok_day(v, where):
    if not isinstance(v, str) or not DAY.match(v):
        err(f'{where}: date "{v}" should look like 2026-12-11.')
        return
    try:
        d = date.fromisoformat(v)
    except ValueError:
        err(f'{where}: "{v}" is not a real date.')
        return
    if d > date.today().replace(year=date.today().year + 1):
        warn(f'{where}: {v} is more than a year ahead.')


def ok_url(u, where):
    if u and not re.match(r'^https://[^\s"<>]+$', str(u)):
        err(f'{where}: links must start with https:// ("{str(u)[:60]}").')


def check_base(j):
    if not isinstance(j, dict):
        err('hub-data.js: not an object.')
        return {}, {}, {}
    fmt = j.get('format')
    if fmt != APP_DATA_FORMAT:
        err(f'hub-data.js: format is {fmt}; this app reads format {APP_DATA_FORMAT}.')
    if not VER.match(str(j.get('version', ''))):
        err(f'hub-data.js: version "{j.get("version")}" should look like 2026.12.06 or 2026.12.06.1.')
    ok_day(j.get('at'), 'hub-data.js at')
    cols = j.get('collections') or {}
    for c in ('meta', 'leagues', 'classes'):
        if not isinstance(cols.get(c), dict):
            err(f'hub-data.js: collections.{c} is missing.')
    for c in cols:
        if c in ('builds', 'ladder', 'supports'):
            err(f'hub-data.js: {c} belong in a league pack, not the core file.')
    leagues, classes = cols.get('leagues') or {}, cols.get('classes') or {}
    settings = (cols.get('meta') or {}).get('settings') or {}

    # leagues
    for lid, l in leagues.items():
        w = f'league {lid}'
        if not ID.match(lid):
            err(f'{w}: id should be lowercase letters, numbers and dashes.')
        if not l.get('name'):
            err(f'{w}: needs a name.')
        if not l.get('patch'):
            err(f'{w}: needs a patch (every league shows its patch).')
        if l.get('status') not in ('upcoming', 'current', 'ended'):
            err(f'{w}: status should be upcoming, current or ended.')
        if l.get('start'):
            ok_day(l['start'], f'{w} start')
        if str(l.get('patch', '')).startswith('0.') and not l.get('demo') and l.get('status') != 'ended':
            err(f'{w}: a 0.x league that is not ended must be marked demo; 0.x data is never shown as current.')
        pr = l.get('progress') or {}
        if pr:
            ok_day(pr.get('at'), f'{w} progress.at')
            for kind in ('pinnacles', 'challenges'):
                seen = set()
                for x in pr.get(kind) or []:
                    if not x.get('id') or not x.get('name'):
                        err(f'{w} {kind}: each needs an id and a name.')
                    if x.get('id') in seen:
                        err(f'{w} {kind}: "{x.get("id")}" appears twice.')
                    seen.add(x.get('id'))
                    if '[placeholder]' in str(x.get('name', '')).lower():
                        warn(f'{w} {kind}: "{x["name"]}" is still a placeholder.')
            for s in pr.get('src') or []:
                ok_url(s.get('url'), f'{w} source')
        b = l.get('banner')
        if b and not b.get('credit'):
            err(f'{w}: the header painting needs a credit.')
    d = settings.get('defaultLeague')
    if d and d not in leagues:
        err(f'settings.defaultLeague "{d}" is not a league.')
    if d and leagues.get(d, {}).get('demo'):
        err('settings.defaultLeague should be a live league, not the demo.')
    demos = [k for k, v in leagues.items() if v.get('demo')]
    if len(demos) > 1:
        err(f'only one demo league is supported ({", ".join(demos)}).')

    # classes
    ascs = {}
    for cid, c in classes.items():
        w = f'class {cid}'
        if not c.get('name'):
            err(f'{w}: needs a name.')
        if not c.get('patch') or not c.get('checkedAt'):
            err(f'{w}: needs a patch and a checkedAt date.')
        else:
            ok_day(c['checkedAt'], f'{w} checkedAt')
        for a in c.get('ascendancies') or []:
            if not a.get('id') or not a.get('name'):
                err(f'{w}: each ascendancy needs an id and a name.')
                continue
            if a['id'] in ascs:
                err(f'ascendancy "{a["id"]}" is listed under two classes.')
            ascs[a['id']] = cid
        for s in c.get('src') or []:
            ok_url(s.get('url') if isinstance(s, dict) else s, f'{w} source')
    return leagues, classes, ascs


def check_pack(pid, info, leagues, classes, ascs):
    w = f'pack {pid}'
    f = info.get('file', '')
    if not PACK_FILE.match(f):
        err(f'{w}: file "{f}" should be data/leagues/<name>.js.')
        return
    path = os.path.join(ROOT, f)
    if not os.path.exists(path):
        err(f'{w}: {f} is missing.')
        return
    p = unwrap(read(f), 'window.PD2_PACK(', ');', f)
    if p is None:
        return
    if p.get('league') != pid:
        err(f'{w}: the file says league "{p.get("league")}".')
    if pid not in leagues:
        err(f'{w}: there is no league "{pid}" in hub-data.js.')
    if str(p.get('version')) != str(info.get('version')):
        err(f'{w}: version {p.get("version")} in the file, {info.get("version")} in hub-data.js.')
    cols = p.get('collections') or {}
    for c in cols:
        if c not in ('builds', 'ladder', 'supports'):
            err(f'{w}: "{c}" is not a pack collection.')
    builds = cols.get('builds') or {}
    if info.get('builds') is not None and info['builds'] != len(builds):
        err(f'{w}: hub-data.js says {info["builds"]} builds, the file has {len(builds)}.')
    demo = leagues.get(pid, {}).get('demo')
    urls = {}
    for bid, b in builds.items():
        bw = f'{w} build {bid}'
        if not BUILD_ID.match(bid):
            err(f'{bw}: id has characters the app can\'t use.')
        if b.get('league') != pid:
            err(f'{bw}: league is "{b.get("league")}".')
        if not b.get('name'):
            err(f'{bw}: needs a name.')
        if not b.get('patch') or not b.get('checkedAt'):
            err(f'{bw}: every build shows its patch and the date it was checked.')
        else:
            ok_day(b['checkedAt'], f'{bw} checkedAt')
        if b.get('classId') and b['classId'] not in classes:
            err(f'{bw}: class "{b["classId"]}" is unknown.')
        if b.get('ascId'):
            if b['ascId'] not in ascs:
                err(f'{bw}: ascendancy "{b["ascId"]}" is unknown.')
            elif b.get('classId') and ascs[b['ascId']] != b['classId']:
                err(f'{bw}: {b["ascId"]} is not a {b["classId"]} ascendancy.')
        ok_url(b.get('url'), bw)
        if b.get('example') and not demo:
            err(f'{bw}: example builds only belong in the demo league.')
        if str(b.get('patch', '')).startswith('0.') and not demo:
            err(f'{bw}: patch {b["patch"]} outside the demo league.')
        u = re.sub(r'#.*$', '', str(b.get('url') or '')).rstrip('/')
        if u:
            if u in urls:
                warn(f'{bw}: same link as {urls[u]}.')
            urls[u] = bid
        if b.get('kind') == 'lead' and not b.get('rationale'):
            warn(f'{bw}: a lead should say why (rationale).')
    for lid, l in (cols.get('ladder') or {}).items():
        lw = f'{w} ladder {lid}'
        if l.get('league') != pid:
            err(f'{lw}: league is "{l.get("league")}".')
        ok_day(l.get('at'), f'{lw} at')
        for a in l.get('asc') or []:
            if a.get('id') not in ascs:
                err(f'{lw}: ascendancy "{a.get("id")}" is unknown.')
            if not 0 <= float(a.get('share', 0)) <= 100:
                err(f'{lw}: share for {a.get("id")} is out of range.')
        for s in l.get('src') or []:
            ok_url(s.get('url'), f'{lw} source')
    for sid, s in (cols.get('supports') or {}).items():
        sw = f'{w} supports {sid}'
        if s.get('league') != pid:
            err(f'{sw}: league is "{s.get("league")}".')
        ok_day(s.get('at'), f'{sw} at')
        ok_url(s.get('src'), sw)


def main():
    base = unwrap(read('data/hub-data.js'), 'window.PD2_DATA=', ';', 'data/hub-data.js')
    if base is None:
        return report()
    leagues, classes, ascs = check_base(base)
    packs = base.get('packs') or {}
    for pid, info in packs.items():
        check_pack(pid, info, leagues, classes, ascs)
        if vkey(info.get('version', '0')) > vkey(base.get('version', '0')):
            err(f'pack {pid}: version {info.get("version")} is newer than the data version {base.get("version")}.')
    listed = {i.get('file') for i in packs.values()}
    ldir = os.path.join(ROOT, 'data', 'leagues')
    for name in sorted(os.listdir(ldir)) if os.path.isdir(ldir) else []:
        if name.endswith('.js') and f'data/leagues/{name}' not in listed:
            warn(f'data/leagues/{name} is not listed in hub-data.js, so the app never loads it.')
    try:
        v = json.loads(read('version.json'))
        if str(v.get('data')) != str(base.get('version')):
            err(f'version.json says data {v.get("data")}; hub-data.js is {base.get("version")}. The update check compares these.')
        if not re.match(r'^\d+\.\d+(\.\d+)?$', str(v.get('app', ''))):
            err(f'version.json: app "{v.get("app")}" should look like 0.4 or 0.4.1.')
    except (OSError, json.JSONDecodeError):
        err('version.json is missing or not valid JSON.')
    return report(base)


def report(base=None):
    for w in warnings:
        print('warning:', w)
    for e in errors:
        print('ERROR:', e)
    if errors:
        print(f'\n{len(errors)} error(s). Fix these before publishing.')
        return 1
    print(f'Data {base.get("version") if base else "?"} looks good ({len(warnings)} warning(s)).')
    return 0


if __name__ == '__main__':
    sys.exit(main())
