"""Quality mapper - maps 5D scores to LLM quality instructions."""

from src.types import Scores


class QualityMapper:
    """Maps quality scores to LLM prompt instructions with defect injection."""

    QUALITY_INSTRUCTIONS = {
        "format": {
            90: "【格式排版 {score}/100 - 极高质量】\n- 标题层级极其清晰，严格使用一、（一）、1.（1）编号体系\n- 段落缩进统一为2字符，行间距一致\n- 表格有完整的表头、边框线和底纹\n- 字体字号使用完全统一，无任何不一致",
            80: "【格式排版 {score}/100 - 高质量】\n- 标题层级清晰，使用一、（一）、1.编号体系\n- 段落缩进基本统一为2字符\n- 表格有完整的表头和边框线\n- 整体格式统一，极少不一致",
            70: "【格式排版 {score}/100 - 中上质量】\n- 标题层级基本清晰，使用一、（一）、1.编号体系\n- 段落缩进统一为2字符\n- 表格有表头和边框线\n- 整体格式较为统一，偶有小的不一致",
            50: "【格式排版 {score}/100 - 中下质量（较差）】\n- 标题层级部分混乱，编号体系不完全一致\n- 段落缩进偶有不统一\n- 部分表格缺少表头或格式不完整\n- 字体字号存在少量不一致",
            30: "【格式排版 {score}/100 - 较差质量】\n- 标题层级混乱，编号体系不统一\n- 段落缩进不统一，有的2字符有的0字符\n- 多个表格格式混乱或缺少边框\n- 字体字号多处不一致，混用多种字体",
        },
        "clause": {
            90: "【条款严谨度 {score}/100 - 极高质量】\n- 所有条款完整无遗漏，约束条件明确具体\n- 各项要求有明确的法律依据\n- 违约责任描述详尽，覆盖各种情况\n- 废标条件明确且合理",
            80: "【条款严谨度 {score}/100 - 高质量】\n- 条款完整，约束条件明确\n- 各项要求有法律依据\n- 违约责任描述详细\n- 废标条件明确合理",
            70: "【条款严谨度 {score}/100 - 中上质量】\n- 主要条款完整，部分细节描述不够详尽\n- 大部分要求有法律依据\n- 违约责任描述基本完整，偶有疏漏\n- 废标条件基本明确",
            50: "【条款严谨度 {score}/100 - 中下质量（较差）】\n- 主要条款存在但部分细节模糊\n- 部分条款存在轻微的自相矛盾\n- 违约责任描述不够具体\n- 废标条件表述不够清晰",
            30: "【条款严谨度 {score}/100 - 较差质量】\n- 条款存在明显缺失和遗漏\n- 条款之间存在自相矛盾\n- 违约责任描述非常笼统或缺失\n- 废标条件不明确或过于严苛/宽松",
        },
        "element": {
            90: "【采购要素完整性 {score}/100 - 极高质量】\n- 技术参数、商务条件、验收标准全部完整\n- 所有参数有明确的数值范围或检验方法\n- 金额同时有大写和小写标注\n- 时间节点有精确到日的日期",
            80: "【采购要素完整性 {score}/100 - 高质量】\n- 技术参数、商务条件、验收标准基本完整\n- 大部分参数有明确数值范围\n- 金额有完整的大写和小写标注\n- 时间节点明确具体",
            70: "【采购要素完整性 {score}/100 - 中上质量】\n- 核心要素齐全，部分次要细节描述不足\n- 大部分参数有明确数值\n- 金额标注基本完整\n- 时间节点基本明确",
            50: "【采购要素完整性 {score}/100 - 中下质量（较差）】\n- 核心要素基本存在但部分描述不足\n- 个别次要参数缺失\n- 部分金额缺少大写标注\n- 部分时间节点使用模糊描述（如'另行通知'）",
            30: "【采购要素完整性 {score}/100 - 较差质量】\n- 关键要素存在遗漏（如缺少验收标准或质保要求）\n- 多处参数缺少明确数值\n- 金额标注不完整\n- 多个时间节点模糊或缺失",
        },
        "logic": {
            90: "【文档逻辑 {score}/100 - 极高质量】\n- 全文前后呼应，因果关系严密\n- 各章节之间逻辑连贯，无矛盾\n- 流程描述完整闭环\n- 引用的数据和时间前后一致",
            80: "【文档逻辑 {score}/100 - 高质量】\n- 全文前后一致，因果关系清晰\n- 各章节之间逻辑连贯\n- 流程描述完整\n- 引用的数据和时间一致",
            70: "【文档逻辑 {score}/100 - 中上质量】\n- 大部分前后一致，偶有小的不严密\n- 各章节之间基本连贯\n- 流程描述基本完整\n- 引用的数据和时间基本一致",
            50: "【文档逻辑 {score}/100 - 中下质量（较差）】\n- 存在前后不一致的情况\n- 部分流程描述有跳跃\n- 因果关系不够严密\n- 个别数据前后矛盾",
            30: "【文档逻辑 {score}/100 - 较差质量】\n- 多处前后矛盾\n- 流程描述断裂，缺少关键步骤\n- 因果关系混乱\n- 多处数据前后不一致",
        },
        "language": {
            90: "【语言规范性 {score}/100 - 极高质量】\n- 使用标准政务公文用语\n- 术语准确、表述专业规范\n- 无任何错别字或语法错误\n- 句式严谨、表达清晰",
            80: "【语言规范性 {score}/100 - 高质量】\n- 使用政务公文用语\n- 术语准确、表述规范\n- 基本无错别字或语法错误\n- 句式清晰、表达明确",
            70: "【语言规范性 {score}/100 - 中上质量】\n- 基本使用政务公文用语\n- 术语基本准确，表述较为规范\n- 偶有个别错别字或表述不够规范\n- 句式较为清晰",
            50: "【语言规范性 {score}/100 - 中下质量（较差）】\n- 部分使用政务公文用语，夹杂口语化表达\n- 个别术语使用不够准确\n- 存在少量错别字或语法瑕疵\n- 部分句子表述不够清晰",
            30: "【语言规范性 {score}/100 - 较差质量】\n- 大量使用口语化或非规范表达\n- 多处术语使用不当\n- 存在明显错别字和语法错误\n- 多处表述含糊、指代不明",
        },
    }

    def build_instructions(self, scores: Scores) -> dict[str, str]:
        """Build quality instructions from scores."""
        instructions = {}
        for dim in Scores.DIMENSIONS:
            score = getattr(scores, dim)
            level = self._get_level(score)
            template = self.QUALITY_INSTRUCTIONS[dim][level]
            instructions[dim] = template.format(score=score)
        return instructions

    def _get_level(self, score: int) -> int:
        """Map a score to the nearest predefined level."""
        levels = sorted(self.QUALITY_INSTRUCTIONS["format"].keys())
        closest = min(levels, key=lambda l: abs(l - score))
        return closest

    def build_full_quality_section(self, scores: Scores) -> str:
        """Build the complete quality instruction section for the prompt."""
        instructions = self.build_instructions(scores)
        return "\n\n".join(instructions.values())
