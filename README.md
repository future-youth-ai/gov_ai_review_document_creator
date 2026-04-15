# 乐昌市政府标书生成器

批量生成以假乱真的PDF招标书，为AI标书真伪鉴别工具提供评测数据集。

## 功能

- 5维评分控制生成质量（格式排版、条款严谨度、采购要素完整性、文档逻辑、语言规范性）
- 支持工程类和采购类标书
- 基于离线模式库 + LLM智能生成
- 批量生成，自动输出元数据CSV

## 安装

```bash
pip install -r requirements.txt
```

## 配置

编辑 `config/llm_api.yaml` 配置LLM API：

```yaml
providers:
  openai:
    api_key: "${OPENAI_API_KEY}"
active_provider: "openai"
```

设置环境变量：
```bash
export OPENAI_API_KEY="your-key"
```

## 使用

### 生成单份标书

```bash
python main.py generate --type engineering \
  --scores "format:80,clause:60,element:70,logic:50,language:90" \
  --output output/test/
```

### 批量生成（随机评分）

```bash
python main.py generate --type procurement \
  --count 100 \
  --score-range "format:30-100,clause:30-100,element:30-100,logic:30-100,language:30-100" \
  --output output/batch_001/
```

### 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--type` | 标书类型 | `engineering` / `procurement` |
| `--scores` | 固定评分 | `format:80,clause:60,...` |
| `--count` | 生成数量 | `100` |
| `--score-range` | 评分范围 | `format:30-100,...` |
| `--output` | 输出目录 | `output/batch_001/` |
| `--config` | 配置文件 | `config/llm_api.yaml` |

## 项目结构

```
├── config/llm_api.yaml    # LLM API配置
├── src/                   # 源代码
│   ├── cli.py             # CLI入口
│   ├── types.py           # 数据类型
│   ├── config_loader.py   # 配置加载
│   ├── pattern_lib/       # 模式库模块
│   ├── generator/         # 生成引擎模块
│   └── renderer/          # PDF渲染模块
├── patterns/              # 模式库YAML模板
├── fonts/                 # 中文字体文件
├── output/                # 生成输出
└── tests/                 # 测试
```

## 测试

```bash
pytest tests/ -v
```
