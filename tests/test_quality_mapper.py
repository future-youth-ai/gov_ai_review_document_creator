import pytest
from src.types import Scores
from src.generator.quality_mapper import QualityMapper


def test_high_quality_instructions():
    scores = Scores(format=95, clause=95, element=95, logic=95, language=95)
    mapper = QualityMapper()
    instructions = mapper.build_instructions(scores)
    assert len(instructions) == 5
    for dim, instruction in instructions.items():
        assert "高质量" in instruction or "极高" in instruction

def test_low_quality_instructions():
    scores = Scores(format=20, clause=20, element=20, logic=20, language=20)
    mapper = QualityMapper()
    instructions = mapper.build_instructions(scores)
    assert len(instructions) == 5
    for dim, instruction in instructions.items():
        assert "低质量" in instruction or "较差" in instruction

def test_mixed_scores():
    scores = Scores(format=80, clause=60, element=70, logic=50, language=90)
    mapper = QualityMapper()
    instructions = mapper.build_instructions(scores)
    assert "高质量" in instructions["format"]
    assert "低质量" in instructions["logic"] or "较差" in instructions["logic"]

def test_dimension_names():
    scores = Scores(format=80, clause=60, element=70, logic=50, language=90)
    mapper = QualityMapper()
    instructions = mapper.build_instructions(scores)
    assert "格式排版" in instructions["format"]
    assert "条款严谨度" in instructions["clause"]
    assert "采购要素完整性" in instructions["element"]
    assert "文档逻辑" in instructions["logic"]
    assert "语言规范性" in instructions["language"]
