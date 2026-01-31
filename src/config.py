from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PipelineConfig:
    base_dir: Path

    @property
    def raw_dir(self) -> Path:
        return self.base_dir / "data" / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.base_dir / "data" / "processed"

    @property
    def xml_dir(self) -> Path:
        return self.raw_dir / "xml"

    @property
    def adsolut_export_path(self) -> Path:
        return self.raw_dir / "adsolut_export" / "ads-aanverdagboek.csv"

    @property
    def matched_dir(self) -> Path:
        return self.processed_dir / "matched"

    @property
    def logs_dir(self) -> Path:
        return self.processed_dir / "logs"
