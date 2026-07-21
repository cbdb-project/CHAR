# Source tables

Build-time inputs for `../data_update.py`, which merges them into the shipped
data files `../v2s.json` and `../v2t.json`. These source files are **not**
packaged into the wheel (only `data/*.json` is); they live here so the data is
reproducible.

## Files

| file | source | license |
| --- | --- | --- |
| `STCharacters.txt` | OpenCC `data/dictionary/STCharacters.txt` (simplified→traditional) | Apache-2.0 |
| `TSCharacters.txt` | OpenCC `data/dictionary/TSCharacters.txt` (traditional→simplified) | Apache-2.0 |
| `variants.tsv` | Reconstructed hand-curated variant→standard map (see below) | project license |

The two OpenCC files are vendored verbatim from OpenCC **1.4.1**
(<https://github.com/BYVoid/OpenCC>) and retain their Apache-2.0 headers.

## How the data is built

```
v2t = variants(yitizi → zhengzi_t)  +  STCharacters[key not in variants]
v2s = variants(yitizi → zhengzi_s)  +  TSCharacters[key not in variants]
```

The curated `variants.tsv` takes precedence: wherever it owns a character, the
OpenCC row for that character is dropped.

## About `variants.tsv`

The original curated source (`variants.xlsx`) was never committed. This table
was **reconstructed** by subtracting the OpenCC contribution from the shipped
output — see the columns:

* `confidence = high` — OpenCC has no entry for the key, so it can only have
  come from the curated table.
* `confidence = override` — the key exists in OpenCC but the curated mapping
  differs. May include a few OpenCC-version-drift artifacts.
* `note = compat` — key was a CJK compatibility ideograph, NFC-normalized here.

## Note on OpenCC version

Rebuilding against OpenCC 1.4.1 (vs the author's older, unknown snapshot)
changes ~825 traditional→simplified entries. In all but one, newer OpenCC maps
the character **to itself** (no conversion) instead of to an analogically-
simplified form (类推简化字) that isn't actually used in real-world simplified
Chinese. This is a correctness improvement for a variant→standard normalizer:
those characters should be left unchanged, not force-converted.
