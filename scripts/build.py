"""Rebuild index.html from src/template.html and data/recipes.json.

Refresh data first (cooking.json from 星野图志, gzip-decoded):
  python3 scripts/build_data.py cooking.json data/recipes.json
"""
from pathlib import Path
root = Path(__file__).resolve().parent.parent
t = (root / 'src/template.html').read_text()
d = (root / 'data/recipes.json').read_text().replace('；', '，')
ss = (root / 'data/starsea.json').read_text()
fur = (root / 'data/furniture.json').read_text().replace('；', '，')
pl = (root / 'data/plants.json').read_text().replace('；', '，')
cr = (root / 'data/creatures.json').read_text().replace('；', '，')
cl = (root / 'data/clothing.json').read_text().replace('；', '，')
nb = (root / 'data/neighbors.json').read_text().replace('；', '，')  # site style: no full-width semicolons
(root / 'index.html').write_text(t.replace('__DATA__', d).replace('__NB__', nb).replace('__SS__', ss).replace('__FUR__', fur).replace('__PL__', pl).replace('__CR__', cr).replace('__CL__', cl).replace('__REV__', '1661945'))
print('index.html rebuilt')
