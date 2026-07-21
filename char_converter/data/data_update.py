"""Regenerate the shipped data (v2s.json / v2t.json) from source tables.

Sources (all under ./tables/, all plain text, no pandas/xlsx needed):

* variants.tsv          - hand-curated variant -> standard map, columns
                          yitizi, zhengzi_t, zhengzi_s (multi-valued: '|').
* STCharacters.txt      - OpenCC simplified -> traditional (base for v2t).
* TSCharacters.txt      - OpenCC traditional -> simplified (base for v2s).

Rule (unchanged from the original pipeline): the curated variants table takes
precedence; wherever it owns a character, the OpenCC row for that character is
dropped, and the variants mapping is used instead.

    v2t = variants(yitizi -> zhengzi_t)  +  STCharacters[key not in variants]
    v2s = variants(yitizi -> zhengzi_s)  +  TSCharacters[key not in variants]

Output is UTF-8 JSON, one entry per line, so every consumer (the Python
package, the npm package, the web demo) reads it with a plain JSON parser and
git diffs stay readable.

Run:  python data_update.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(HERE, 'tables')


def load_opencc(name):
    """Load an OpenCC lexicon: 'key<TAB>val1 val2 ...', skipping '#' comments."""
    mapping = {}
    with open(os.path.join(TABLES, name), encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            key, _, rest = line.partition('\t')
            mapping[key] = rest.split(' ')
    return mapping


def load_variants():
    """Load variants.tsv -> {yitizi: (zhengzi_t_list, zhengzi_s_list)}."""
    variants = {}
    with open(os.path.join(TABLES, 'variants.tsv'), encoding='utf-8') as f:
        header = next(f).rstrip('\n').split('\t')
        col = {name: i for i, name in enumerate(header)}
        for line in f:
            row = line.rstrip('\n').split('\t')
            yitizi = row[col['yitizi']]
            zhengzi_t = row[col['zhengzi_t']].split('|')
            zhengzi_s = row[col['zhengzi_s']].split('|')
            variants[yitizi] = (zhengzi_t, zhengzi_s)
    return variants


def merge(variants, opencc, side):
    """variants overlay (side 0=traditional, 1=simplified) over the OpenCC base."""
    merged = {yitizi: pair[side] for yitizi, pair in variants.items()}
    for key, value in opencc.items():
        if key not in variants:
            merged[key] = value
    return merged


def dump_json(data, path):
    """Write a mapping as UTF-8 JSON, one entry per line for readable diffs."""
    body = ',\n'.join(
        json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False)
        for k, v in data.items()
    )
    with open(path, 'w', encoding='utf-8') as f:
        f.write('{\n' + body + '\n}\n')


def main():
    variants = load_variants()
    st = load_opencc('STCharacters.txt')   # simplified -> traditional
    ts = load_opencc('TSCharacters.txt')   # traditional -> simplified

    dict_v2t = merge(variants, st, side=0)
    dict_v2s = merge(variants, ts, side=1)

    dump_json(dict_v2t, os.path.join(HERE, 'v2t.json'))
    dump_json(dict_v2s, os.path.join(HERE, 'v2s.json'))
    print(f'wrote v2t.json ({len(dict_v2t)} entries), v2s.json ({len(dict_v2s)} entries)')


if __name__ == '__main__':
    main()
