"""CLI entry point and command parsing."""

import os
import sys
import csv
from datetime import datetime

import click

from src.config_loader import ConfigLoader, ConfigError
from src.types import Scores, GenerationParams, BidMetadata
from src.pattern_lib.loader import PatternLoader
from src.pattern_lib.selector import TemplateSelector
from src.generator.quality_mapper import QualityMapper
from src.generator.prompt_builder import PromptBuilder
from src.generator.llm_engine import LLMEngine
from src.renderer.content_parser import ContentParser
from src.renderer.pdf_builder import PDFBuilder


CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "config", "llm_api.yaml")
PATTERNS_DIR = os.path.join(os.path.dirname(__file__), "..", "patterns")


@click.group()
def cli():
    """乐昌市政府标书生成器 - 批量生成逼真的PDF招标书"""
    pass


@cli.command()
@click.option("--type", "doc_type", type=click.Choice(["engineering", "procurement"]),
              required=True, help="标书类型：engineering(工程) / procurement(采购)")
@click.option("--scores", type=str, default=None,
              help="5维评分，格式：format:80,clause:60,element:70,logic:50,language:90")
@click.option("--count", type=int, default=1, help="生成数量（默认1）")
@click.option("--score-range", type=str, default=None,
              help="评分范围（批量用），格式：format:30-100,clause:30-100,...")
@click.option("--quality-distribution", type=click.Choice(["uniform", "normal", "bimodal"]),
              default="uniform", help="质量分布策略")
@click.option("--output", type=str, default=None, help="输出目录")
@click.option("--config", type=str, default=None, help="配置文件路径")
def generate(doc_type, scores, count, score_range, quality_distribution, output, config):
    """生成标书"""
    # Load config
    config_path = config or CONFIG_PATH
    try:
        loader = ConfigLoader(config_path)
        config_data = loader.load()
        provider_config = loader.get_provider_config(config_data, config_data["active_provider"])
        gen_params = loader.get_generation_params(config_data)
    except ConfigError as e:
        click.echo(f"Config error: {e}", err=True)
        sys.exit(1)

    # Initialize modules
    pattern_loader = PatternLoader(PATTERNS_DIR)
    selector = TemplateSelector(pattern_loader)
    prompt_builder = PromptBuilder()
    llm_engine = LLMEngine(provider_config, gen_params, provider=config_data["active_provider"])
    content_parser = ContentParser()
    pdf_builder = PDFBuilder()

    # Create output directory
    if output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = os.path.join("output", f"batch_{timestamp}")
    os.makedirs(output, exist_ok=True)

    # Parse scores
    parsed_scores = None
    parsed_ranges = None
    if scores:
        parsed_scores = parse_scores(scores)
    if score_range:
        parsed_ranges = parse_score_ranges(score_range)

    # Generate
    metadata_list = []
    for i in range(count):
        click.echo(f"Generating bid {i+1}/{count}...")

        # Select template
        template = selector.select(doc_type)

        # Determine scores for this bid
        if parsed_scores:
            bid_scores = parsed_scores
        elif parsed_ranges:
            bid_scores = Scores.random(parsed_ranges)
        else:
            bid_scores = Scores.random()

        # Build prompt
        prompt = prompt_builder.build(template, bid_scores)

        # Call LLM
        try:
            content = llm_engine.generate(prompt)
        except Exception as e:
            click.echo(f"Error generating bid {i+1}: {e}", err=True)
            continue

        # Parse content
        blocks = content_parser.parse(content)

        # Generate PDF
        file_name = f"bid_{i+1:03d}.pdf"
        output_path = os.path.join(output, file_name)
        header_text = f"乐昌市公共资源交易中心 - {template.get('name', '')}"
        pdf_builder.build(blocks, output_path, header_text=header_text)

        click.echo(f"  -> {output_path}")

        # Collect metadata
        meta = BidMetadata(
            file_name=file_name,
            doc_type=doc_type,
            template_id=template["template_id"],
            scores=bid_scores,
            llm_model=provider_config["model"],
        )
        metadata_list.append(meta)

    # Write metadata CSV
    if metadata_list:
        csv_path = os.path.join(output, "batch_metadata.csv")
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "file_name", "doc_type", "template_id",
                "format_score", "clause_score", "element_score",
                "logic_score", "language_score", "generated_at", "llm_model",
            ])
            writer.writeheader()
            for meta in metadata_list:
                writer.writerow(meta.to_csv_row())
        click.echo(f"\nMetadata saved to {csv_path}")
        click.echo(f"Generated {len(metadata_list)}/{count} bids in {output}")


def parse_scores(score_str: str) -> Scores:
    """Parse score string like 'format:80,clause:60,...' into Scores."""
    parts = {}
    for item in score_str.split(","):
        key, value = item.strip().split(":")
        parts[key.strip()] = int(value.strip())
    return Scores(
        format=parts.get("format", 50),
        clause=parts.get("clause", 50),
        element=parts.get("element", 50),
        logic=parts.get("logic", 50),
        language=parts.get("language", 50),
    )


def parse_score_ranges(range_str: str) -> dict:
    """Parse range string like 'format:30-100,clause:30-100,...' into dict."""
    ranges = {}
    for item in range_str.split(","):
        key, value = item.strip().split(":")
        low, high = value.strip().split("-")
        ranges[key.strip()] = (int(low), int(high))
    return ranges
