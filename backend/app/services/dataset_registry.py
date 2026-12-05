"""Dataset registry: discovers dataset files under the configured data dirs.

Only metadata is exposed through the API. Large files stay on disk and out of
Git; this module never fabricates rows or statistics.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from app.core.config import Settings, get_settings
from app.schemas.common import DatasetMetadata, EmptyState

SUPPORTED_SUFFIXES = {".csv", ".parquet"}
SYNTHETIC_PREFIX = "synthetic_"

_KIND_DIRS = {
    "raw": "data_raw_dir",
    "processed": "data_processed_dir",
    "transactions": "data_transactions_dir",
}


class DatasetRegistry:
    """Scans the configured data directories for supported dataset files."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _dir_for(self, kind: str) -> Path:
        return Path(getattr(self.settings, _KIND_DIRS[kind]))

    def list_datasets(self, kind: str | None = None) -> list[DatasetMetadata]:
        kinds = [kind] if kind else list(_KIND_DIRS)
        datasets: list[DatasetMetadata] = []
        for k in kinds:
            directory = self._dir_for(k)
            if not directory.is_dir():
                continue
            for path in sorted(directory.iterdir()):
                if path.suffix.lower() not in SUPPORTED_SUFFIXES or path.name.startswith("."):
                    continue
                stat = path.stat()
                datasets.append(
                    DatasetMetadata(
                        name=path.stem,
                        path=str(path),
                        kind=k,
                        size_bytes=stat.st_size,
                        modified_at=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc),
                        is_synthetic=path.name.startswith(SYNTHETIC_PREFIX),
                        description=self._describe(path),
                    )
                )
        return datasets

    @staticmethod
    def _describe(path: Path) -> str:
        if path.name.startswith(SYNTHETIC_PREFIX):
            return (
                "Synthetic fixture generated for UI/API testing only. "
                "Not real patient or laboratory data; metrics are not findings."
            )
        return ""

    def load_dataframe(self, name: str, kind: str = "raw") -> pd.DataFrame:
        """Load a dataset by name from the given kind directory.

        Raises FileNotFoundError if no matching file exists.
        """
        directory = self._dir_for(kind)
        for suffix in SUPPORTED_SUFFIXES:
            candidate = directory / f"{name}{suffix}"
            if candidate.is_file():
                if suffix == ".parquet":
                    return pd.read_parquet(candidate)
                return pd.read_csv(candidate)
        raise FileNotFoundError(f"Dataset '{name}' not found under {directory}")

    def empty_state(self, message: str, hint: str | None = None) -> EmptyState:
        return EmptyState(message=message, hint=hint)
