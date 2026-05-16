# Intelligent Document Parser

面向非结构化文档的智能解析与结构化提取引擎。支持 PDF、Word 与图片格式，输出标准化 JSON/CSV，可直接对接下游系统。

## 架构概览

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Input Files    │────▶│  Document Loader │────▶│ Extracted Text  │
│ (PDF/DOCX/PNG)  │     │ (pdfplumber/     │     │    Blocks       │
└─────────────────┘     │  python-docx)    │     └─────────────────┘
                        └──────────────────┘              │
                                                          ▼
                        ┌──────────────────┐     ┌─────────────────┐
                        │  Export Targets  │◀────│ Extraction      │
                        │ (JSON/CSV/STDOUT)│     │ Engine          │
                        └──────────────────┘     │ (Pydantic/Regex)│
                                                 └─────────────────┘
                                                          │
                        ┌──────────────────┐              │
                        │   config.yaml    │─────────────▶│
                        └──────────────────┘     (Schema & Rules)
```

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 解析单份 PDF
python main.py parse sample_contract.pdf --output result.json

# 3. 批量处理目录
python main.py batch ./contracts/ --format csv --output results.csv

# 4. 运行测试
pytest tests/ -v
```

## 技术栈

| 模块 | 技术 |
|------|------|
| 文档加载 | pdfplumber, python-docx, Pillow |
| 数据建模 | Pydantic |
| 解析引擎 | 正则 + 启发式规则 |
| CLI 入口 | Typer |
| 配置管理 | PyYAML + Pydantic Settings |
| 测试框架 | pytest |
| 日志 | structlog |

## 项目结构

```
intelligent-document-parser/
├── main.py              # CLI 入口与命令编排
├── config.yaml          # 解析规则与字段 Schema 配置
├── requirements.txt     # Python 依赖
├── README.md            # 项目文档
├── core/                # 核心业务模块
│   ├── __init__.py
│   ├── loader.py        # 文档加载器（按 MIME 分派）
│   ├── extractor.py     # 字段提取引擎
│   └── exporter.py      # 多格式导出器
├── parsers/             # 格式专用解析器
│   ├── __init__.py
│   └── text_parser.py   # 文本块清洗与分割
├── config/              # 配置管理
│   ├── __init__.py
│   └── settings.py      # YAML → Pydantic dataclass
├── utils/               # 工具函数
│   ├── __init__.py
│   └── logger.py        # 结构化日志
└── tests/               # 测试
    ├── __init__.py
    ├── test_loader.py
    ├── test_extractor.py
    └── test_exporter.py
```

## 配置说明

编辑 `config.yaml` 自定义解析字段与规则：

```yaml
schema:
  contract:
    fields:
      - name: contract_no
        pattern: "合同编号[：:]\\s*(\\w+)"
      - name: party_a
        pattern: "甲方[：:]\\s*(.+)"
      - name: amount
        pattern: "金额[：:]\\s*([\\d,.]+)"
        type: float
```

## License

MIT
