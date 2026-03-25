from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.contracts import (
    RESULT_TABLE_V0_SCHEMA,
    SAMPLE_INDEX_V0_SCHEMA,
    STORM_MANIFEST_V0_SCHEMA,
)
from r34_forecast.utils.paths import discover_project_paths

DOCS_DIR = ROOT / "docs" / "contracts"


def _parse_markdown_table(path: Path) -> list[dict[str, str]]:
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip().startswith("|")]
    header = [cell.strip() for cell in lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for line in lines[2:]:
        values = [cell.strip() for cell in line.strip("|").split("|")]
        rows.append(dict(zip(header, values, strict=False)))
    return rows


def _schema_rows(schema) -> list[dict[str, str]]:
    rows = []
    for field in schema.fields:
        rows.append(
            {
                "name": field.name,
                "dtype": field.dtype,
                "nullable": str(field.nullable).lower(),
                "required": str(field.required).lower(),
                "description": field.description,
                "producer": field.producer,
                "consumer": field.consumer,
                "derived_from": field.derived_from,
            }
        )
    return rows


class ContractDocsTest(unittest.TestCase):
    def test_contract_docs_match_code_schema(self) -> None:
        doc_map = {
            DOCS_DIR / "storm_manifest_v0.md": STORM_MANIFEST_V0_SCHEMA,
            DOCS_DIR / "sample_index_v0.md": SAMPLE_INDEX_V0_SCHEMA,
            DOCS_DIR / "result_table_v0.md": RESULT_TABLE_V0_SCHEMA,
        }
        for doc_path, schema in doc_map.items():
            with self.subTest(doc=doc_path.name):
                self.assertEqual(_parse_markdown_table(doc_path), _schema_rows(schema))

    def test_discovered_paths_include_canonical_exports(self) -> None:
        paths = discover_project_paths()
        self.assertTrue(str(paths.artifacts.storm_manifest).endswith("storm_manifest.parquet"))
        self.assertTrue(str(paths.artifacts.sample_index).endswith("sample_index.parquet"))
        self.assertTrue(str(paths.artifacts.result_table).endswith("result_table.csv"))
        self.assertTrue(str(paths.artifacts.experiment_registry).endswith("experiment_registry.csv"))


if __name__ == "__main__":
    unittest.main()
