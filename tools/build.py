"""Exam prep site build. Run from the repo root after changing the engine or a course file:

    python3 -I tools/build.py

1. Stamps every page's links to assets/tracker.js and tracker.css with a version (?v=...), so browsers
   fetch the new engine instead of a cached one.
2. Writes downloads/<course id>-tracker.html for every course file that isn't a draft and has a live page: one HTML file with the
   engine, the course and its classes inside, for anyone who can't use the site. Same storage key as the site
   page only within one browser and address, so students move with Download backup, then Restore.

Optional: --single COURSE_JSON OUT.html builds one single file (used by the simulation for testing drafts).
Add --next to build it with the preview engine in next/.
"""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = (ROOT / 'assets/tracker.js').read_text(encoding='utf-8')
CSS = (ROOT / 'assets/tracker.css').read_text(encoding='utf-8')


def version(js, css):
    return re.search(r"ENGINE_VERSION = '([^']+)'", js).group(1) + '-' + hashlib.sha1((js + css).encode()).hexdigest()[:7]


VER = version(JS, CSS)

HEAD = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&display=swap">
<style>
{css}
</style>
</head>
<body>
<div class="wrap" id="app"></div>
<noscript><p style="padding:16px">This tracker needs JavaScript. Open the file in Chrome, Edge, Firefox or Safari on a laptop.</p></noscript>
<input type="file" id="restore-file" accept=".json,application/json" hidden>
<script type="application/json" id="course">{course}</script>
<script type="application/json" id="classes">{classes}</script>{practice}
<script>
{js}
</script>
</body>
</html>
'''


def blob(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def classes_for(cid):
    idx = json.loads((ROOT / 'classes/index.json').read_text(encoding='utf-8'))
    out = []
    for k in idx.get('classes', []):
        if k.get('course') == cid:
            d = json.loads((ROOT / 'classes' / k['file']).read_text(encoding='utf-8'))
            d.setdefault('id', k['id'])
            d.pop('_note', None)
            out.append(d)
    return out


def papers_for(cid):   # practice papers, if the course has any
    f = ROOT / 'papers' / (cid + '.json')
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else []


def single(course_path, out_path):
    c = json.loads(pathlib.Path(course_path).read_text(encoding='utf-8'))
    papers = papers_for(c['id'])
    practice = '\n<script type="application/json" id="practice">%s</script>' % blob(papers) if papers else ''
    html = HEAD.format(title=c.get('appTitle', 'Retrieval practice'), css=CSS, js=JS,
                       course=blob(c), classes=blob(classes_for(c['id'])), practice=practice)
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(out_path).write_text(html, encoding='utf-8')
    return out_path


def stamp(pages, ver):
    for page in pages:
        t = page.read_text(encoding='utf-8')
        t2 = re.sub(r'(assets/tracker\.(?:js|css))\?v=[\w.-]+', r'\1?v=' + ver, t)
        if t2 != t:
            page.write_text(t2, encoding='utf-8')
            print('stamped', page.relative_to(ROOT))


def main():
    global JS, CSS
    if '--next' in sys.argv:   # with --single: use the engine in next/ instead of the live one
        sys.argv.remove('--next')
        JS, CSS = [(ROOT / 'next/assets' / f).read_text(encoding='utf-8') for f in ('tracker.js', 'tracker.css')]
    if len(sys.argv) == 4 and sys.argv[1] == '--single':
        print(single(sys.argv[2], sys.argv[3]))
        return
    stamp([ROOT / 'index.html', *(p for p in ROOT.glob('*/index.html') if p.parent.name != 'next')], VER)
    if (ROOT / 'next/assets').is_dir():
        stamp(ROOT.glob('next/**/index.html'), version(*[(ROOT / 'next/assets' / f).read_text(encoding='utf-8') for f in ('tracker.js', 'tracker.css')]))
    for cf in sorted((ROOT / 'courses').glob('*.json')):
        c = json.loads(cf.read_text(encoding='utf-8'))
        if c.get('draft'):
            print('skipped draft', cf.name)
            continue
        if not any('courses/' + cf.name in p.read_text(encoding='utf-8') for p in ROOT.glob('*/index.html')):
            print('skipped, no live page yet:', cf.name)
            continue
        print('built', single(cf, ROOT / 'downloads' / (c['id'] + '-tracker.html')).relative_to(ROOT))
    print('engine', VER)


if __name__ == '__main__':
    main()
