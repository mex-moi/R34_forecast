"""Shared task constants, schema definitions, and artifact path contracts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

DEFAULT_CHANNELS: Final[tuple[str, ...]] = ("B08", "B09", "B10", "B11", "B13", "B15")
DEFAULT_HORIZONS_HOURS: Final[tuple[int, ...]] = (0, 6, 12, 18, 24)


@dataclass(frozen=True)
class ScaleSpec:
    """A named crop scale for the inner-core and outer-rainband views."""

    name: str
    size_px: int


@dataclass(frozen=True)
class ForecastTaskSpec:
    """Task-level settings shared by data and model modules."""

    basin: str = "western_north_pacific"
    target_name: str = "r34_mean"
    history_hours: int = 6
    frame_interval_hours: int = 1
    channels: tuple[str, ...] = DEFAULT_CHANNELS
    horizons_hours: tuple[int, ...] = DEFAULT_HORIZONS_HOURS


@dataclass(frozen=True)
class SchemaField:
    """A single field definition for a frozen artifact schema."""

    name: str
    dtype: str
    nullable: bool
    required: bool
    description: str
    producer: str
    consumer: str
    derived_from: str = ""

    def to_dict(self) -> dict[str, object]:
        """Return a serializable representation used by docs and tests."""

        return {
            "name": self.name,
            "dtype": self.dtype,
            "nullable": self.nullable,
            "required": self.required,
            "description": self.description,
            "producer": self.producer,
            "consumer": self.consumer,
            "derived_from": self.derived_from,
        }


@dataclass(frozen=True)
class ArtifactSchema:
    """A versioned artifact schema used as the single source of truth."""

    name: str
    version: str
    format: str
    description: str
    primary_key: tuple[str, ...]
    fields: tuple[SchemaField, ...]

    def field_names(self, *, required_only: bool = False) -> tuple[str, ...]:
        """Return field names in declared order."""

        if required_only:
            return tuple(field.name for field in self.fields if field.required)
        return tuple(field.name for field in self.fields)

    def field_map(self) -> dict[str, SchemaField]:
        """Return fields keyed by their canonical field name."""

        return {field.name: field for field in self.fields}

    def to_dict(self) -> dict[str, object]:
        """Return a serializable representation used by docs and tests."""

        return {
            "name": self.name,
            "version": self.version,
            "format": self.format,
            "description": self.description,
            "primary_key": list(self.primary_key),
            "fields": [field.to_dict() for field in self.fields],
        }


def _field(
    name: str,
    dtype: str,
    *,
    nullable: bool,
    required: bool,
    description: str,
    producer: str,
    consumer: str,
    derived_from: str = "",
) -> SchemaField:
    return SchemaField(
        name=name,
        dtype=dtype,
        nullable=nullable,
        required=required,
        description=description,
        producer=producer,
        consumer=consumer,
        derived_from=derived_from,
    )


STORM_MANIFEST_V0_SCHEMA: Final[ArtifactSchema] = ArtifactSchema(
    name="storm_manifest",
    version="v0",
    format="parquet",
    description="Canonical storm-level label table used by downstream builders and evaluation.",
    primary_key=("storm_id", "time"),
    fields=(
        _field(
            "storm_id",
            "string",
            nullable=False,
            required=True,
            description="Stable storm identifier used across data sources and downstream artifacts.",
            producer="thread_1.labels",
            consumer="threads_2_3_6",
        ),
        _field(
            "storm_name",
            "string",
            nullable=True,
            required=False,
            description="Human-readable storm name when provided by the upstream source.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
        _field(
            "time",
            "datetime64[ns, UTC]",
            nullable=False,
            required=True,
            description="Valid time for the best-track record in UTC.",
            producer="thread_1.labels",
            consumer="threads_2_3_6",
        ),
        _field(
            "season",
            "int16",
            nullable=False,
            required=True,
            description="Storm season used by split logic and reporting.",
            producer="thread_1.labels",
            consumer="threads_3_4_5_6",
        ),
        _field(
            "basin",
            "string",
            nullable=False,
            required=True,
            description="Canonical basin identifier for the project task.",
            producer="thread_1.labels",
            consumer="threads_2_3_4_5_6",
        ),
        _field(
            "lat",
            "float32",
            nullable=False,
            required=True,
            description="Storm-center latitude in decimal degrees.",
            producer="thread_1.labels",
            consumer="threads_2_3_6",
        ),
        _field(
            "lon",
            "float32",
            nullable=False,
            required=True,
            description="Storm-center longitude in decimal degrees.",
            producer="thread_1.labels",
            consumer="threads_2_3_6",
        ),
        _field(
            "vmax",
            "float32",
            nullable=False,
            required=True,
            description="Best-track maximum sustained wind at the valid time.",
            producer="thread_1.labels",
            consumer="threads_3_5_6",
        ),
        _field(
            "r34_ne",
            "float32",
            nullable=False,
            required=True,
            description="34-kt wind radius in the northeast quadrant.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
        _field(
            "r34_se",
            "float32",
            nullable=False,
            required=True,
            description="34-kt wind radius in the southeast quadrant.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
        _field(
            "r34_sw",
            "float32",
            nullable=False,
            required=True,
            description="34-kt wind radius in the southwest quadrant.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
        _field(
            "r34_nw",
            "float32",
            nullable=False,
            required=True,
            description="34-kt wind radius in the northwest quadrant.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
        _field(
            "r34_mean",
            "float32",
            nullable=False,
            required=True,
            description="Scalar R34 target defined as the arithmetic mean of the four quadrant radii.",
            producer="thread_1.labels",
            consumer="threads_3_4_5_6",
            derived_from="mean(r34_ne, r34_se, r34_sw, r34_nw)",
        ),
        _field(
            "source",
            "string",
            nullable=False,
            required=True,
            description="Primary label source used to create the record.",
            producer="thread_1.labels",
            consumer="threads_3_6",
        ),
    ),
)


SAMPLE_INDEX_V0_SCHEMA: Final[ArtifactSchema] = ArtifactSchema(
    name="sample_index",
    version="v0",
    format="parquet",
    description="Frozen sample-level table used by baselines, training, and evaluation.",
    primary_key=("sample_id",),
    fields=(
        _field(
            "sample_id",
            "string",
            nullable=False,
            required=True,
            description="Stable sample identifier for one forecast start time.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "storm_id",
            "string",
            nullable=False,
            required=True,
            description="Storm identifier copied from storm_manifest.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "storm_name",
            "string",
            nullable=True,
            required=False,
            description="Storm name copied from storm_manifest when available.",
            producer="thread_3.sample_builder",
            consumer="threads_4_6",
        ),
        _field(
            "season",
            "int16",
            nullable=False,
            required=True,
            description="Storm season used by split checks and reporting.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "basin",
            "string",
            nullable=False,
            required=True,
            description="Canonical basin identifier copied from storm_manifest.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "split",
            "string",
            nullable=False,
            required=True,
            description="Dataset split assignment for the sample.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "t0",
            "datetime64[ns, UTC]",
            nullable=False,
            required=True,
            description="Forecast start time for the sample.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
        ),
        _field(
            "input_times",
            "list[string]",
            nullable=False,
            required=True,
            description="Ordered input frame times used to construct the sample.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5",
        ),
        _field(
            "image_cube_id",
            "string",
            nullable=False,
            required=True,
            description="Identifier used to resolve the sample against image_cube storage.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5",
        ),
        _field(
            "current_r34",
            "float32",
            nullable=False,
            required=True,
            description="R34 mean at t0 used by persistence-style baselines.",
            producer="thread_3.sample_builder",
            consumer="threads_4_6",
            derived_from="storm_manifest_v0.r34_mean at t0",
        ),
        _field(
            "history_r34",
            "list[float32]",
            nullable=False,
            required=True,
            description="Ordered historical R34 means used by trend baselines and smoke checks.",
            producer="thread_3.sample_builder",
            consumer="threads_4_6",
            derived_from="storm_manifest_v0.r34_mean over input_times",
        ),
        _field(
            "target_r34_0h",
            "float32",
            nullable=False,
            required=True,
            description="Target R34 mean at lead 0 h.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
            derived_from="storm_manifest_v0.r34_mean at t0 + 0h",
        ),
        _field(
            "target_r34_6h",
            "float32",
            nullable=False,
            required=True,
            description="Target R34 mean at lead 6 h.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
            derived_from="storm_manifest_v0.r34_mean at t0 + 6h",
        ),
        _field(
            "target_r34_12h",
            "float32",
            nullable=False,
            required=True,
            description="Target R34 mean at lead 12 h.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
            derived_from="storm_manifest_v0.r34_mean at t0 + 12h",
        ),
        _field(
            "target_r34_18h",
            "float32",
            nullable=False,
            required=True,
            description="Target R34 mean at lead 18 h.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
            derived_from="storm_manifest_v0.r34_mean at t0 + 18h",
        ),
        _field(
            "target_r34_24h",
            "float32",
            nullable=False,
            required=True,
            description="Target R34 mean at lead 24 h.",
            producer="thread_3.sample_builder",
            consumer="threads_4_5_6",
            derived_from="storm_manifest_v0.r34_mean at t0 + 24h",
        ),
    ),
)


RESULT_TABLE_V0_SCHEMA: Final[ArtifactSchema] = ArtifactSchema(
    name="result_table",
    version="v0",
    format="csv",
    description="Run-level flat prediction table used by evaluation and paper support.",
    primary_key=("run_id", "sample_id", "horizon_hours"),
    fields=(
        _field(
            "run_id",
            "string",
            nullable=False,
            required=True,
            description="Unique run identifier for the exported result set.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "stage",
            "string",
            nullable=False,
            required=True,
            description="Run stage such as baseline or model.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "data_version",
            "string",
            nullable=False,
            required=True,
            description="Input data artifact version used by the run.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "model_name",
            "string",
            nullable=False,
            required=True,
            description="Human-readable model or baseline identifier.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "config",
            "string",
            nullable=False,
            required=True,
            description="Config path or config identifier used by the run.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "split",
            "string",
            nullable=False,
            required=True,
            description="Dataset split for the sample row.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "sample_id",
            "string",
            nullable=False,
            required=True,
            description="Sample identifier copied from sample_index.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "storm_id",
            "string",
            nullable=False,
            required=True,
            description="Storm identifier copied from sample_index.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "t0",
            "datetime64[ns, UTC]",
            nullable=False,
            required=True,
            description="Forecast start time copied from sample_index.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "horizon_hours",
            "int16",
            nullable=False,
            required=True,
            description="Lead time in hours for the prediction row.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "truth_r34",
            "float32",
            nullable=False,
            required=True,
            description="Observed target R34 value.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "pred_r34",
            "float32",
            nullable=False,
            required=True,
            description="Predicted R34 value.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
        ),
        _field(
            "error_signed",
            "float32",
            nullable=False,
            required=True,
            description="Signed prediction error.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
            derived_from="pred_r34 - truth_r34",
        ),
        _field(
            "error_abs",
            "float32",
            nullable=False,
            required=True,
            description="Absolute prediction error.",
            producer="threads_4_5_6",
            consumer="threads_0_6",
            derived_from="abs(error_signed)",
        ),
        _field(
            "size_regime",
            "string",
            nullable=True,
            required=False,
            description="Optional size-regime label for grouped evaluation.",
            producer="thread_6.eval",
            consumer="threads_0_6",
        ),
        _field(
            "trend_regime",
            "string",
            nullable=True,
            required=False,
            description="Optional trend-regime label for grouped evaluation.",
            producer="thread_6.eval",
            consumer="threads_0_6",
        ),
        _field(
            "day_night",
            "string",
            nullable=True,
            required=False,
            description="Optional day or night label for grouped evaluation.",
            producer="thread_6.eval",
            consumer="threads_0_6",
        ),
        _field(
            "coast_regime",
            "string",
            nullable=True,
            required=False,
            description="Optional land proximity label for grouped evaluation.",
            producer="thread_6.eval",
            consumer="threads_0_6",
        ),
    ),
)


FROZEN_ARTIFACT_SCHEMAS: Final[dict[str, ArtifactSchema]] = {
    "storm_manifest_v0": STORM_MANIFEST_V0_SCHEMA,
    "sample_index_v0": SAMPLE_INDEX_V0_SCHEMA,
    "result_table_v0": RESULT_TABLE_V0_SCHEMA,
}


@dataclass(frozen=True)
class ArtifactPaths:
    """Canonical intermediate artifact locations."""

    repo_root: Path
    storm_manifest: Path
    image_cube: Path
    sample_index: Path
    result_table: Path
    experiment_registry: Path

    @classmethod
    def from_repo_root(cls, repo_root: Path) -> "ArtifactPaths":
        data_root = repo_root / "data" / "interim"
        return cls(
            repo_root=repo_root,
            storm_manifest=data_root / "storm_manifest" / "storm_manifest.parquet",
            image_cube=data_root / "image_cube" / "image_cube.zarr",
            sample_index=data_root / "sample_index" / "sample_index.parquet",
            result_table=repo_root / "experiments" / "results" / "result_table.csv",
            experiment_registry=repo_root / "experiments" / "experiment_registry.csv",
        )
