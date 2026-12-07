#!/usr/bin/env python3
"""Build the one-file copy of Path of Decisions II: one HTML file with the code, data, fonts and
pictures inside it, so it opens with a double-click and needs no other files.

Usage: python3 build_single.py [app folder] [output file]
  app folder   the folder with index.html (default: found next to this script, like check_data.py)
  output file  default: Path-of-Decisions-II-v<version>.html in the current folder

The release workflow runs this for every new app version and attaches the file to the release.
"""
import base64, json, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))


def find_app(arg):
    if arg and os.path.isfile(os.path.join(arg, 'index.html')):
        return os.path.abspath(arg)
    d = here
    for _ in range(5):
        for c in (os.path.join(d, 'app'), d):
            if os.path.isfile(os.path.join(c, 'index.html')) and os.path.isfile(os.path.join(c, 'data', 'hub-data.js')):
                return c
        d = os.path.dirname(d)
    sys.exit('Could not find the app folder (the one with index.html). Give its path as the first argument.')


APP = find_app(sys.argv[1] if len(sys.argv) > 1 else '')
read = lambda p: open(os.path.join(APP, p), encoding='utf-8').read()
MIME = {'.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2'}


def data_url(p):
    b = open(os.path.join(APP, p), 'rb').read()
    return f'data:{MIME[os.path.splitext(p)[1]]};base64,' + base64.b64encode(b).decode('ascii')


def script(js):
    # keep the code inside its <script> element whatever its strings hold
    return '<script>' + js.replace('</script', '<\\/script').replace('<!--', '<\\!--') + '</script>'


version = json.load(open(os.path.join(APP, 'version.json'), encoding='utf-8'))['app']
out = sys.argv[2] if len(sys.argv) > 2 else f'Path-of-Decisions-II-v{version}.html'
page = read('index.html')


def rep(old, new):
    global page
    if page.count(old) != 1:
        sys.exit(f'build_single: expected one {old[:70]!r} in index.html, found {page.count(old)}')
    page = page.replace(old, new)


# fonts: the stylesheet goes inline, each font as a data URL
css = read('fonts/fonts.css')
css = re.sub(r'url\(([\w.-]+\.woff2)\)', lambda m: 'url(' + data_url('fonts/' + m.group(1)) + ')', css)
rep('<link rel="stylesheet" href="fonts/fonts.css">', '<style>\n' + css + '\n</style>')
# no install or offline worker from a file
rep('<link rel="manifest" href="manifest.json">', '')
rep('<link rel="apple-touch-icon" href="icons/icon-192.png">', '<link rel="apple-touch-icon" href="' + data_url('icons/icon-192.png') + '">')

# pictures used by the page's own styles and markup
root_imgs = sorted(f for f in os.listdir(APP) if f.endswith('.webp'))
for f in root_imgs:
    page = page.replace(f'url({f})', 'url(' + data_url(f) + ')')
page = re.sub(r'(<img[^>]*id="hart"[^>]*>)', lambda m: m.group(1).replace('hdr-800.webp', data_url('hdr-800.webp')).replace('hdr-1584.webp', data_url('hdr-1584.webp')), page)

# pictures the data names (class and ascendancy art, header): one map the page reads through artP
art = {'art/' + f: data_url('art/' + f) for f in sorted(os.listdir(os.path.join(APP, 'art'))) if f.endswith('.webp')}
for f in ('hdr-1584.webp', 'hdr-800.webp'):
    art[f] = data_url(f)

# league packs, so they need no extra files
hub = json.loads(re.match(r'window\.PD2_DATA=(.*);\s*$', read('data/hub-data.js'), re.S).group(1))
packs = {}
for pid, info in hub.get('packs', {}).items():
    m = re.match(r'window\.PD2_PACK\((.*)\);\s*$', read(info['file']), re.S)
    packs[pid] = json.loads(m.group(1))

pre = script('window.PD2_ART=' + json.dumps(art, separators=(',', ':')) + ';\nwindow.PD2_INLINE_PACKS=' + json.dumps(packs, ensure_ascii=False, separators=(',', ':')) + ';')
rep('<script src="config.js"></script>', pre + '\n' + script(read('config.js')))
for f in ('data/hub-data.js', 'data/demo.js', 'js/local.js'):
    rep(f'<script src="{f}"></script>', script(read(f)))

page = re.sub(r'^<!doctype html>', lambda m: m.group(0) + f'\n<!-- Path of Decisions II v{version}, one-file copy. Fan-made; not affiliated with Grinding Gear Games. -->', page, count=1, flags=re.I)

# nothing may still point at a file next to the page
markup = re.sub(r'<script>.*?</script>', '', page, flags=re.S)  # code builds its own links
left = re.findall(r'(?:src|href)="(?!data:|https?:|blob:|#|mailto:)([^"$`{]+)"|url\(\s*["\']?(?!data:|blob:|https?:|#)([^)"\'$`{]+)', markup)
left = [a or b for a, b in left if (a or b).strip() not in ('', "'", '"')]
if left:
    sys.exit('build_single: still points at files: ' + ', '.join(sorted(set(left))[:10]))
open(out, 'w', encoding='utf-8').write(page)
print(f'{out}: {os.path.getsize(out) / 1e6:.1f} MB, {len(art)} pictures, {len(packs)} league packs')
