"""Refresh the static command builder with only direct codes and names."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def generate():
    data = json.loads((HERE.parent / 'data/catalog.json').read_text(encoding='utf-8'))
    rows = set()
    for pair in data:
        a, b = pair['from_code'], pair['to_code']
        if not all(re.fullmatch('[a-z]{2,3}', code) for code in (a, b)) or a == b:
            raise ValueError('Invalid pair in bundled catalog')
        rows.add((a, pair['from_name'], b, pair['to_name']))
    return 'const pairCatalog = ' + json.dumps(sorted(rows), ensure_ascii=True, separators=(',', ':')) + ';\n'


if __name__ == '__main__':
    (HERE / 'catalog.js').write_text(generate(), encoding='utf-8')
