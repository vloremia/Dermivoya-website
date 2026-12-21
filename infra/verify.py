"""Verify that anonymous HTTPS visitors receive the checked-out site, not a fallback."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import sys

base = (sys.argv[1] if len(sys.argv) > 1 else 'https://dermivoya.realboss.ai').rstrip('/')
root = Path(__file__).resolve().parent.parent
files = {
    '/': 'index.html',
    '/privacy/': 'privacy/index.html',
    '/support/': 'support/index.html',
    '/privacy': 'privacy/index.html',
    '/support': 'support/index.html',
    '/privacy.html': 'privacy/index.html',
    '/support.html': 'support/index.html',
}
for name in ['site.js', 'styles.css', 'robots.txt', 'sitemap.xml', 'favicon.png']:
    files['/' + name] = name
for path in (root / 'assets').iterdir():
    if path.is_file() and not path.name.startswith('.'):
        name = path.relative_to(root).as_posix()
        files['/' + name] = name


def verify(item):
    uri, local = item
    with urlopen(Request(base + uri, headers={'User-Agent': 'Dermivoya site verification'}), timeout=25) as r:
        body = r.read()
        mime = r.headers.get_content_type()
        if r.status != 200 or r.geturl() != base + uri or body != (root / local).read_bytes():
            raise ValueError(f'{uri} has unexpected content, status or a redirect')
        if local.endswith('.html') and mime != 'text/html':
            raise ValueError(f'{uri} returned {mime}')
        if local.endswith('.css') and mime != 'text/css':
            raise ValueError(f'{uri} returned {mime}')
        if local.endswith('.js') and mime not in ['application/javascript', 'text/javascript']:
            raise ValueError(f'{uri} returned {mime}')
        if local in ('privacy/index.html', 'support/index.html'):
            for text in (b'support@realboss.ai', b'Dermivoya', b'El Progreso De Cebuano', b'Erase all data'):
                if text not in body:
                    raise ValueError(f'{uri} missing {text}')
        return f'{r.status} {uri} {mime} {len(body)} bytes'


with ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(verify, files.items()):
        print(result)

try:
    urlopen(base + '/missing-page-verify/', timeout=20)
except HTTPError as error:
    if error.code != 404 or error.read() != (root / '404.html').read_bytes():
        raise
    print('404 for unknown path')
else:
    raise ValueError('Missing page returned a successful response')
