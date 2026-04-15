"""Prompt builder - assembles LLM prompt from template + quality instructions."""

from src.types import Scores
from src.generator.quality_mapper import QualityMapper


class PromptBuilder:
    """Builds the complete LLM prompt from a template and quality scores."""

    SYSTEM_PROMPT = """你是一个专业的政府采购标书生成专家。你的任务是根据给定的模板结构和质量要求，生成一份完整的政府采购招标文件。

要求：
1. 使用标准的政务公文语言风格
2. 严格按照模板中的章节结构和内容要求生成
3. 根据以下质量维度指令调整生成内容的质量水平
4. 输出格式为Markdown，使用#表示标题层级

"""

    def __init__(self):
        self.quality_mapper = QualityMapper()

    def build(self, template: dict, scores: Scores) -> str:
        """Build the complete prompt from template and scores."""
        prompt = self.SYSTEM_PROMPT
        prompt += self.quality_mapper.build_full_quality_section(scores)
        prompt += "\n\n"

        prompt += "## 文档结构要求\n\n"
        prompt += f"文档类型：{template['doc_type']}\n"
        prompt += f"模板名称：{template['name']}\n\n"

        prompt += "请按照以下章节结构生成完整内容：\n\n"

        for i, section in enumerate(template["sections"], 1):
            prompt += f"### 第{i}章 {section['name']}\n"
            prompt += f"文体风格：{section['tone']}\n"
            prompt += f"建议字数：{section['typical_length'][0]}-{section['typical_length'][1]}字\n"
            prompt += f"内容要求：\n"
            for item in section["structure"]:
                prompt += f"  - {item}\n"
            prompt += "\n"

        prompt += """## 输出格式
请使用Markdown格式输出，确保：
1. 每个章节使用##作为二级标题
2. 小节使用###作为三级标题
3. 列表使用-或数字
4. 表格使用标准Markdown表格语法
5. 重要数据使用**加粗**标注
"""
        return prompt
