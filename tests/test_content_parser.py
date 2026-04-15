import pytest
from src.renderer.content_parser import ContentParser, Block


def test_parse_heading():
    parser = ContentParser()
    blocks = parser.parse("## 招标公告\n\n这是公告内容。")
    assert len(blocks) == 2
    assert blocks[0].type == "heading"
    assert blocks[0].level == 2
    assert blocks[0].text == "招标公告"
    assert blocks[1].type == "paragraph"
    assert blocks[1].text == "这是公告内容。"

def test_parse_table():
    parser = ContentParser()
    md = """## 评分标准

| 项目 | 权重 | 分值 |
|------|------|------|
| 技术 | 40% | 40 |
| 商务 | 30% | 30 |
| 价格 | 30% | 30 |"""
    blocks = parser.parse(md)
    heading = blocks[0]
    table = blocks[1]
    assert heading.type == "heading"
    assert table.type == "table"
    assert table.headers == ["项目", "权重", "分值"]
    assert len(table.rows) == 3
    assert table.rows[0] == ["技术", "40%", "40"]

def test_parse_list():
    parser = ContentParser()
    md = """### 资格要求
- 具备独立法人资格
- 具有相关资质证书
- 近三年有类似业绩"""
    blocks = parser.parse(md)
    assert blocks[0].type == "heading"
    assert blocks[1].type == "list"
    assert len(blocks[1].items) == 3

def test_parse_mixed():
    parser = ContentParser()
    md = """# 招标文件

## 第一章 招标公告

项目基本信息如下：

- 项目名称：XX工程
- 招标编号：ZB-2026-001
- 预算金额：500万元

| 条款 | 内容 |
|------|------|
| 1 | 投标人资格要求 |
| 2 | 投标文件递交 |"""
    blocks = parser.parse(md)
    types = [b.type for b in blocks]
    assert "heading" in types
    assert "paragraph" in types
    assert "list" in types
    assert "table" in types
