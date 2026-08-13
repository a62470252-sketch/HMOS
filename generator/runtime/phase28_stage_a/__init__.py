"""Phase 28 Stage A: pure injected-byte observation, operations locked."""

from .observation import (
    ArchiveObservation,
    MemoryObservationSink,
    StageAObservation,
    acquire_and_observe_live,
    extract_or_build,
    observe_stage_a,
)
from .transport import InjectedArtifact

__all__ = (
    "ArchiveObservation",
    "InjectedArtifact",
    "MemoryObservationSink",
    "StageAObservation",
    "acquire_and_observe_live",
    "extract_or_build",
    "observe_stage_a",
)
