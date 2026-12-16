"""D2: build tools/rank_offline.html - a single self-contained ranking page for teammates.

All images are embedded (base64), so the file works offline by double-click,
with no server and no network. Answers are kept in the browser's localStorage
(closing the tab loses nothing); "Download results" saves ranking_<name>.json,
which the teammate sends back. scripts/d3_import_rankings.py files it into
data/rankings/<set>/ranking_<name>.json in the course schema.

Page template: scripts/d2_rank_page.html. Questions form a numbered list, so a
teammate can go back (previous / next / jump to number) and change an answer.
Least-shown images first; about every 9th question after 20 repeats an earlier
pair (sides swapped at random), capped at target/10.
"""
import base64, io, json
from pathlib import Path
from PIL import Image

FINAL = Path(__file__).resolve().parents[1]; DATA = FINAL / 'data'

def b64(path, max_side, fmt):
    im = Image.open(path); im.thumbnail((max_side, max_side))
    if fmt == 'JPEG': im = im.convert('RGB')
    buf = io.BytesIO(); im.save(buf, fmt, **({'quality': 85} if fmt == 'JPEG' else {'optimize': True}))
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(buf.getvalue()).decode()

cells = json.loads((DATA / 'pool' / 'rank_cells120.json').read_text())
gal = json.loads((DATA / 'pool' / 'galaxy_pool.json').read_text())
SETS = {
 'cells': dict(names=[c['id'] for c in cells], target=300, question='Which cell do you like more?',
               imgs=[b64(DATA / 'pool' / 'cells' / c['id'], 320, 'PNG') for c in cells]),
 'galaxy': dict(names=[g['id'] for g in gal], target=120, question='Which galaxy do you like more?',
                imgs=[b64(g['path'], 720, 'JPEG') for g in gal]),
}

PAGE = (Path(__file__).resolve().parent / 'd2_rank_page.html').read_text()

out = FINAL / 'tools' / 'rank_offline.html'
out.write_text(PAGE.replace('__SETS__', json.dumps(SETS)))
print(out, round(out.stat().st_size / 1e6, 1), 'MB')
