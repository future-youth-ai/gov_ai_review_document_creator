"""Integration test - full pipeline with mocked LLM."""
import os
import csv
import pytest
from unittest.mock import patch, MagicMock
from click.testing import CliRunner
from src.cli import cli


SAMPLE_LLM_OUTPUT = """# 乐昌市XX工程施工招标文件

## 第一章 招标公告

### 项目基本信息

项目名称：乐昌市市政道路改造工程
招标编号：LC-ZB-2026-001
建设地点：乐昌市坪石镇
工程规模：道路全长2.5公里，总投资约1500万元
资金来源：财政拨款

### 投标人资格要求

1. 具备市政公用工程施工总承包二级及以上资质
2. 具有有效的安全生产许可证
3. 近三年完成过类似工程业绩不少于2项

### 投标文件递交要求

投标文件递交截止时间：2026年5月15日上午9:30
递交地点：乐昌市公共资源交易中心三楼开标室

## 第二章 评标办法

### 评标方法

本项目采用综合评估法。

| 项目 | 权重 | 分值 |
|------|------|------|
| 技术方案 | 40% | 40 |
| 商务报价 | 30% | 30 |
| 企业资质 | 20% | 20 |
| 业绩信誉 | 10% | 10 |

### 废标条件

1. 投标文件未按规定密封
2. 投标人资质不符合要求
3. 投标报价超过预算

## 第三章 合同条款

### 通用条款

按照《建设工程施工合同（示范文本）》执行。

### 专用条款

工期要求：180日历天
质量要求：合格
质保期：2年

## 第四章 工程技术要求

### 技术标准

执行国家现行施工验收规范和质量检验评定标准。

### 验收标准

工程竣工验收合格率100%。
"""


@patch("src.generator.llm_engine.LLMEngine.generate")
def test_full_pipeline_single_bid(mock_generate, tmp_path):
    """Test full generation pipeline with mocked LLM."""
    mock_generate.return_value = SAMPLE_LLM_OUTPUT

    output_dir = str(tmp_path / "output")
    runner = CliRunner()
    result = runner.invoke(cli, [
        "generate",
        "--type", "engineering",
        "--scores", "format:80,clause:60,element:70,logic:50,language:90",
        "--count", "1",
        "--output", output_dir,
        "--config", "config/llm_api.yaml",
    ])

    assert result.exit_code == 0, f"CLI failed: {result.output}"
    assert os.path.exists(output_dir)

    # Check PDF was created
    pdf_files = [f for f in os.listdir(output_dir) if f.endswith(".pdf")]
    assert len(pdf_files) == 1

    # Check metadata CSV
    csv_path = os.path.join(output_dir, "batch_metadata.csv")
    assert os.path.exists(csv_path)
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["file_name"] == pdf_files[0]
        assert rows[0]["doc_type"] == "engineering"
        assert rows[0]["format_score"] == "80"
