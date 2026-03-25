# Contracts Overview

These documents are the human-readable counterparts to the machine-readable schema constants in `src/r34_forecast/data/contracts.py`.

Canonical precedence for shared contracts in this stabilization round:

1. Code contract in `src/r34_forecast/data/contracts.py`
2. Contract tests and frozen fixtures in `tests/fixtures/`
3. The Markdown dictionaries in this folder
4. Older planning text elsewhere in the repo

Available contract docs:

- [storm_manifest_v0](./storm_manifest_v0.md)
- [sample_index_v0](./sample_index_v0.md)
- [result_table_v0](./result_table_v0.md)

Related fixture documentation:

- [tests/fixtures/README.md](../../tests/fixtures/README.md)
- `tests/fixtures/image_cube_metadata_example.json` documents the future metadata surface of `image_cube` without introducing a binary fixture.
