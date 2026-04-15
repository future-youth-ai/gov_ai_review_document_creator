"""Core data types for the bid document generator."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Scores:
    """5-dimensional quality scores (0-100 each)."""
    format: int       # 格式排版
    clause: int       # 条款严谨度
    element: int      # 采购要素完整性
    logic: int        # 文档逻辑
    language: int     # 语言规范性

    DIMENSIONS = ["format", "clause", "element", "logic", "language"]
    DIMENSION_NAMES = {
        "format": "格式排版",
        "clause": "条款严谨度",
        "element": "采购要素完整性",
        "logic": "文档逻辑",
        "language": "语言规范性",
    }

    def __post_init__(self):
        for dim in self.DIMENSIONS:
            value = getattr(self, dim)
            if not (0 <= value <= 100):
                raise ValueError(f"{dim} score must be 0-100, got {value}")

    @classmethod
    def from_dict(cls, d: dict) -> "Scores":
        """Create Scores from dict like {'format': 80, 'clause': 60, ...}"""
        return cls(
            format=d["format"],
            clause=d["clause"],
            element=d["element"],
            logic=d["logic"],
            language=d["language"],
        )

    @classmethod
    def random(cls, ranges: dict = None) -> "Scores":
        """Create Scores with random values within ranges."""
        import random
        if ranges is None:
            ranges = {d: (30, 100) for d in cls.DIMENSIONS}
        return cls(**{
            dim: random.randint(*ranges.get(dim, (30, 100)))
            for dim in cls.DIMENSIONS
        })

    def average(self) -> float:
        """Return average score."""
        return sum(getattr(self, d) for d in self.DIMENSIONS) / len(self.DIMENSIONS)

    def to_dict(self) -> dict:
        """Convert to dict."""
        return {dim: getattr(self, dim) for dim in self.DIMENSIONS}


@dataclass
class GenerationParams:
    """Parameters for a single bid generation run."""
    doc_type: str               # "engineering" | "procurement"
    template_id: str            # Template to use
    output_dir: str             # Output directory path
    scores: Optional[Scores] = None
    count: int = 1
    quality_distribution: str = "uniform"  # uniform | normal | bimodal
    score_ranges: Optional[dict] = None     # For batch random scores


@dataclass
class BidMetadata:
    """Metadata for a single generated bid document."""
    file_name: str
    doc_type: str
    template_id: str
    scores: Scores
    llm_model: str
    generated_at: datetime = field(default_factory=datetime.now)

    def to_csv_row(self) -> dict:
        """Convert to CSV row dict."""
        row = {
            "file_name": self.file_name,
            "doc_type": self.doc_type,
            "template_id": self.template_id,
            "format_score": self.scores.format,
            "clause_score": self.scores.clause,
            "element_score": self.scores.element,
            "logic_score": self.scores.logic,
            "language_score": self.scores.language,
            "generated_at": self.generated_at.isoformat(),
            "llm_model": self.llm_model,
        }
        return row
