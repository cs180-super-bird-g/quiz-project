"""Export an offline single-file reference plus separate pages and a shareable ZIP."""
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'QuizSite'))
from main import app

routes = (
    'library', 'search', 'empty', 'detail', 'practice', 'practice2', 'practice3',
    'feedback', 'review', 'my-quizzes', 'create', 'edit', 'saved', 'publish',
    'lobby', 'join', 'player-lobby', 'host', 'paused', 'player', 'waiting',
    'group-results', 'account', 'signup', 'settings', 'signed-out', 'admin', 'guide',
)
with app.test_client() as client:
    response = client.get('/home')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
static = root / 'QuizSite' / 'static'
html = html.replace('<link rel="stylesheet" href="/static/style.css">',
                    '<style>' + (static / 'style.css').read_text() + '</style>')
for name in ('group-screens.js', 'account-screens.js', 'app.js'):
    html = html.replace(f'<script src="/static/{name}" defer></script>',
                        '<script>' + (static / name).read_text() + '</script>')
assert '/static/' not in html, 'Export must have no server-only asset paths'
(root / 'reference-ui.html').write_text(html)
output = root / 'reference-pages'
output.mkdir(exist_ok=True)
for route in routes:
    (output / f'{route}.html').write_text(
        html.replace('<body>', f'<body data-page="{route}" data-multipage="true">'))
(output / 'index.html').write_text(
    html.replace('<body>', '<body data-page="guide" data-multipage="true">'))
(output / 'README.txt').write_text(
    'TOOT UI references — CS180 Team 8\n\n'
    'Open index.html in any modern browser to see all pages.\n'
    'Keep the folder together so links between pages work.\n'
    'All data and controls are illustrative; no server or installation is needed.\n'
    'Walkthroughs: Browse > Practice > Review; My quizzes > Create > Publish;\n'
    'Host lobby > Join > Player lobby > Question > Final scoreboard.\n')
with ZipFile(root / 'toot-ui-pages.zip', 'w', ZIP_DEFLATED) as archive:
    for path in sorted(output.iterdir()):
        archive.write(path, f'toot-ui-pages/{path.name}')
print(f'Exported {len(routes)} screen pages, index.html, single-file reference, and ZIP')
