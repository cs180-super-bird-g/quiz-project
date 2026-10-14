"""Export the Flask UI as one shareable, offline HTML file."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'QuizSite'))
from main import app

with app.test_client() as client:
    response = client.get('/home')
    assert response.status_code == 200
    html = response.get_data(as_text=True)
static = root / 'QuizSite' / 'static'
html = html.replace('<link rel="stylesheet" href="/static/style.css">',
                    '<style>' + (static / 'style.css').read_text() + '</style>')
for name in ('group-screens.js', 'app.js'):
    html = html.replace(f'<script src="/static/{name}" defer></script>',
                        '<script>' + (static / name).read_text() + '</script>')
(root / 'reference-ui.html').write_text(html)
print('Exported reference-ui.html')
