"""Configuration contract for the future dual-scale temporal model."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class EncoderSpec:
    type: str = "cnn2d"
    hidden_dim: int = 128
    share_weights: bool = True


@dataclass(frozen=True)
class TemporalSpec:
    type: str = "temporal_convolution"
    hidden_dim: int = 192
    layers: int = 4


@dataclass(frozen=True)
class HeadSpec:
    predict_vmax: bool = True
    quantiles: tuple[float, ...] = (0.1, 0.5, 0.9)


@dataclass(frozen=True)
class DualScaleTemporalSpec:
    encoder: EncoderSpec = field(default_factory=EncoderSpec)
    temporal: TemporalSpec = field(default_factory=TemporalSpec)
    heads: HeadSpec = field(default_factory=HeadSpec)


class DualScaleTemporalModel:
    """A stable interface boundary for the future deep learning model."""

    def __init__(self, spec: DualScaleTemporalSpec | None = None) -> None:
        self.spec = spec or DualScaleTemporalSpec()

    def describe(self) -> dict[str, object]:
        """Return a serializable summary of the model configuration."""

        return {
            "encoder": self.spec.encoder.__dict__,
            "temporal": self.spec.temporal.__dict__,
            "heads": self.spec.heads.__dict__,
        }

    def forward(self, *args: object, **kwargs: object) -> object:
        raise NotImplementedError("Implement the dual-scale temporal forward pass.")
