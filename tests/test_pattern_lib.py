import pytest
from src.pattern_lib.loader import PatternLoader, PatternError
from src.pattern_lib.selector import TemplateSelector

def test_load_single_template(tmp_path):
    type_dir = tmp_path / "engineering"
    type_dir.mkdir()
    template_file = type_dir / "test.yaml"
    template_file.write_text("""
doc_type: engineering
template_id: test_001
name: "测试模板"
sections:
  - name: "招标公告"
    structure: ["项目信息", "资格要求"]
    format_style:
      font: "仿宋"
      title_font: "方正"
      heading_levels: 2
      numbering_style: "chinese_nested"
    typical_length: [500, 1000]
    tone: "政务公文"
quality_markers:
  - "条款编号连续"
""", encoding="utf-8")
    loader = PatternLoader(str(tmp_path))
    templates = loader.load_all()
    assert len(templates) == 1
    assert templates[0]["template_id"] == "test_001"
    assert templates[0]["doc_type"] == "engineering"
    assert len(templates[0]["sections"]) == 1

def test_load_by_type(tmp_path):
    eng_dir = tmp_path / "engineering"
    eng_dir.mkdir()
    (eng_dir / "t1.yaml").write_text("""
doc_type: engineering
template_id: eng_001
name: "工程模板"
sections:
  - name: "招标公告"
    structure: ["项目信息"]
    format_style:
      font: "仿宋"
      title_font: "方正"
      heading_levels: 2
      numbering_style: "chinese_nested"
    typical_length: [500, 1000]
    tone: "政务公文"
quality_markers: []
""", encoding="utf-8")
    loader = PatternLoader(str(tmp_path))
    templates = loader.load_by_type("engineering")
    assert len(templates) == 1
    assert templates[0]["template_id"] == "eng_001"

def test_load_nonexistent_dir():
    loader = PatternLoader("/nonexistent/path")
    with pytest.raises(PatternError):
        loader.load_all()

def test_select_random(tmp_path):
    eng_dir = tmp_path / "engineering"
    eng_dir.mkdir()
    for i in range(3):
        (eng_dir / f"t{i}.yaml").write_text(f"""
doc_type: engineering
template_id: eng_{i:03d}
name: "模板{i}"
sections:
  - name: "章节"
    structure: ["内容"]
    format_style:
      font: "仿宋"
      title_font: "方正"
      heading_levels: 2
      numbering_style: "chinese_nested"
    typical_length: [500, 1000]
    tone: "政务公文"
quality_markers: []
""", encoding="utf-8")
    loader = PatternLoader(str(tmp_path))
    selector = TemplateSelector(loader)
    selected = selector.select("engineering")
    assert selected["doc_type"] == "engineering"
    selected_ids = set()
    for _ in range(20):
        t = selector.select("engineering")
        selected_ids.add(t["template_id"])
    assert len(selected_ids) > 1

def test_select_no_templates(tmp_path):
    eng_dir = tmp_path / "engineering"
    eng_dir.mkdir()
    loader = PatternLoader(str(tmp_path))
    selector = TemplateSelector(loader)
    with pytest.raises(ValueError):
        selector.select("engineering")
