import pytest
from datetime import datetime
from src.types import Scores, GenerationParams, BidMetadata


def test_scores_creation():
    scores = Scores(format=80, clause=60, element=70, logic=50, language=90)
    assert scores.format == 80
    assert scores.clause == 60
    assert scores.element == 70
    assert scores.logic == 50
    assert scores.language == 90

def test_scores_from_dict():
    scores = Scores.from_dict({
        "format": 85, "clause": 70, "element": 60, "logic": 90, "language": 50
    })
    assert scores.format == 85
    assert scores.language == 50

def test_scores_validation():
    with pytest.raises(ValueError):
        Scores(format=101, clause=50, element=50, logic=50, language=50)
    with pytest.raises(ValueError):
        Scores(format=-1, clause=50, element=50, logic=50, language=50)

def test_scores_quality_label():
    assert Scores(format=90, clause=90, element=90, logic=90, language=90).average() >= 80
    assert Scores(format=30, clause=30, element=30, logic=30, language=30).average() <= 40

def test_generation_params_creation():
    params = GenerationParams(
        doc_type="engineering",
        template_id="template_001",
        output_dir="output/batch_001",
    )
    assert params.doc_type == "engineering"
    assert params.template_id == "template_001"

def test_bid_metadata_creation():
    scores = Scores(format=80, clause=60, element=70, logic=50, language=90)
    meta = BidMetadata(
        file_name="bid_001.pdf",
        doc_type="engineering",
        template_id="template_001",
        scores=scores,
        llm_model="gpt-4o",
    )
    assert meta.file_name == "bid_001.pdf"
    assert meta.scores.average() == 70
    assert isinstance(meta.generated_at, datetime)
