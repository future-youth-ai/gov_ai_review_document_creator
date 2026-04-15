import os
import pytest
from src.renderer.pdf_builder import PDFBuilder
from src.renderer.content_parser import Block


def test_pdf_builder_creates_file(tmp_path):
    output_path = str(tmp_path / "test_bid.pdf")
    builder = PDFBuilder()

    blocks = [
        Block(type="heading", text="乐昌市公共资源交易中心招标文件", level=1),
        Block(type="paragraph", text="项目名称：乐昌市XX工程施工项目"),
        Block(type="heading", text="第一章 招标公告", level=2),
        Block(type="paragraph", text="根据相关法律法规，现就乐昌市XX工程进行公开招标。"),
    ]

    builder.build(blocks, output_path)
    assert os.path.exists(output_path)
    assert os.path.getsize(output_path) > 0

def test_pdf_builder_with_table(tmp_path):
    output_path = str(tmp_path / "test_with_table.pdf")
    builder = PDFBuilder()

    blocks = [
        Block(type="heading", text="评分标准", level=2),
        Block(type="table", headers=["项目", "权重", "分值"], rows=[
            ["技术", "40%", "40"],
            ["商务", "30%", "30"],
            ["价格", "30%", "30"],
        ]),
    ]

    builder.build(blocks, output_path)
    assert os.path.exists(output_path)

def test_pdf_builder_with_list(tmp_path):
    output_path = str(tmp_path / "test_with_list.pdf")
    builder = PDFBuilder()

    blocks = [
        Block(type="heading", text="资格要求", level=2),
        Block(type="list", items=[
            "具备独立法人资格",
            "具有相关资质证书",
            "近三年有类似业绩",
        ]),
    ]

    builder.build(blocks, output_path)
    assert os.path.exists(output_path)
