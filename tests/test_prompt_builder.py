import pytest
from src.types import Scores
from src.generator.prompt_builder import PromptBuilder


def test_build_prompt_basic():
    template = {
        "doc_type": "engineering",
        "template_id": "test_001",
        "name": "测试模板",
        "sections": [
            {
                "name": "招标公告",
                "structure": ["项目信息", "资格要求"],
                "format_style": {
                    "font": "仿宋", "title_font": "方正",
                    "heading_levels": 2, "numbering_style": "chinese_nested"
                },
                "typical_length": [500, 1000],
                "tone": "政务公文",
            }
        ],
        "quality_markers": ["条款编号连续"],
    }
    scores = Scores(format=80, clause=60, element=70, logic=50, language=90)
    builder = PromptBuilder()
    prompt = builder.build(template, scores)

    assert "政府采购标书" in prompt
    assert "招标公告" in prompt
    assert "格式排版 80" in prompt
    assert "条款严谨度 60" in prompt
    assert "项目信息" in prompt
    assert "资格要求" in prompt

def test_prompt_contains_all_sections():
    template = {
        "doc_type": "procurement",
        "template_id": "test_002",
        "name": "采购模板",
        "sections": [
            {
                "name": "采购需求",
                "structure": ["清单", "参数"],
                "format_style": {
                    "font": "仿宋", "title_font": "方正",
                    "heading_levels": 2, "numbering_style": "chinese_nested"
                },
                "typical_length": [500, 1000],
                "tone": "技术规范",
            },
            {
                "name": "评标办法",
                "structure": ["方法", "标准"],
                "format_style": {
                    "font": "仿宋", "title_font": "方正",
                    "heading_levels": 2, "numbering_style": "chinese_nested"
                },
                "typical_length": [300, 600],
                "tone": "政务公文",
            },
        ],
        "quality_markers": [],
    }
    scores = Scores(format=50, clause=50, element=50, logic=50, language=50)
    builder = PromptBuilder()
    prompt = builder.build(template, scores)

    assert "采购需求" in prompt
    assert "评标办法" in prompt
    assert "清单" in prompt
    assert "参数" in prompt
    assert "方法" in prompt
    assert "标准" in prompt
