# Pair coverage proof
Run `lean formal/PairCoverage.lean` with Lean 4.35.0 (core only).
Run `python -m unittest discover -s bench -p test_table.py -v` for the metadata-only Python tests.

The model represents manifest rows by numeric pair, piece, kind and mix. If the abstract coverage check accepts, every member has its own, band and drums partner with the same pair/piece/kind. The three printed theorems are compiler-checked, not admitted. The Python guard checks actual string suffixes and matching piece/kind before any table aggregation. Synthetic tests enumerate all seven nonempty mix subsets and mismatched metadata; existing duplicate and result coverage checks remain.

This does not prove equivalence of Lean and Python, generated case manifests, metrics, bootstrap, audio or scientific conclusions. The case manifests are generated/gitignored; no corpus/audio was accessed and no published scores changed.
