# 双色球彩票 OCR 识别系统 🎲

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

使用 DeepSeek-VL2 视觉模型智能识别双色球彩票图片，自动提取开奖日期和号码信息。

## ✨ 特性

- 🤖 **AI 驱动**: 使用先进的 DeepSeek-VL2 视觉语言模型
- 🎯 **高准确率**: 支持单式、复式、多注等多种投注类型
- 🚀 **易于使用**: 提供 CLI 工具和 Web 界面两种使用方式
- 📦 **现代化**: 符合现代 Python 最佳实践，使用 pyproject.toml 管理
- 🔒 **类型安全**: 使用 Pydantic 进行数据验证
- 🎨 **美观界面**: Streamlit Web 应用提供友好的用户体验

## 📋 目录

- [安装](#-安装)
- [快速开始](#-快速开始)
- [使用方法](#-使用方法)
- [配置](#-配置)
- [项目结构](#-项目结构)
- [双色球规则](#-双色球规则)
- [开发](#-开发)

## 🚀 安装

### 使用 pip 安装

```bash
# 克隆仓库
git clone https://github.com/yourusername/lottery-ocr.git
cd lottery-ocr

# 安装包（开发模式）
pip install -e .

# 或者安装开发依赖
pip install -e ".[dev]"
```

### 使用虚拟环境

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Linux/Mac:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

# 安装
pip install -e .
```

## ⚡ 快速开始

### 1. 配置 API 密钥

创建 `.env` 文件（或复制 `.env.example`）：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API 密钥：

```env
LOTTERY_OCR_API_KEY=your_api_key_here
```

> 💡 从 [硅基智能](https://siliconflow.cn) 获取 API 密钥

### 2. 运行识别

```bash
# 使用命令行工具
lottery-ocr -i img/ticket.jpg

# 或启动 Web 应用
lottery-ocr-app
```

## 📖 使用方法

### 1. 命令行工具

最简单的使用方式：

```bash
# 使用默认图片
lottery-ocr

# 指定图片路径
lottery-ocr -i path/to/ticket.jpg

# 保存结果到 JSON 文件
lottery-ocr -i ticket.jpg -o result.json

# 简洁模式
lottery-ocr -i ticket.jpg -q
```

高级选项：

```bash
# 查看帮助
lottery-ocr --help

# 使用命令行参数指定 API 密钥
lottery-ocr -i ticket.jpg -k YOUR_API_KEY

# 指定 API 端点
lottery-ocr -i ticket.jpg -u https://custom-api.com
```

输出示例：

```
============================================================
双色球彩票 OCR 识别程序
============================================================

【识别图片】img/ticket.jpg

开始识别...
【步骤 1】编码图片...
✓ 图片编码成功，大小: 294960 字符

【步骤 2】调用 API...
✓ API 调用成功

【步骤 3】解析数据...
✓ 数据验证通过

============================================================
【识别结果】
============================================================
开奖日期: 2024-12-22
投注数量: 1 注

第 1 注:
  红球 (6个): [5, 12, 18, 23, 29, 31]
  蓝球 (1个): [8]
  类型: 单式投注
```

### 2. Web 应用

启动 Streamlit Web 界面：

```bash
lottery-ocr-app
```

或者：

```bash
streamlit run src/lottery_ocr/app.py
```

然后在浏览器中访问 `http://localhost:8501`

### 3. Python API

在你的 Python 代码中使用：

```python
from lottery_ocr import recognize_lottery
from lottery_ocr.config import load_config_from_env

# 方式 1: 使用环境变量配置
config = load_config_from_env()
ticket = recognize_lottery("path/to/ticket.jpg", config=config)

# 方式 2: 直接指定 API 密钥
ticket = recognize_lottery(
    "path/to/ticket.jpg",
    api_key="your_api_key"
)

# 访问识别结果
print(f"开奖日期: {ticket.draw_date}")
for i, bet in enumerate(ticket.bets, 1):
    print(f"第 {i} 注:")
    print(f"  红球: {bet.red_balls}")
    print(f"  蓝球: {bet.blue_balls}")
    print(f"  类型: {bet.bet_type}")

# 导出为 JSON
json_str = ticket.model_dump_json(indent=2)
print(json_str)
```

使用完整的 OCR 类：

```python
from lottery_ocr import LotteryOCR
from lottery_ocr.config import OCRConfig

# 创建配置
config = OCRConfig(
    api_key="your_api_key",
    api_url="https://api.siliconflow.cn/v1/chat/completions",
    temperature=0.1,
    max_tokens=1024,
    timeout=30
)

# 创建识别器
ocr = LotteryOCR(config)

# 识别图片
ticket = ocr.recognize("path/to/ticket.jpg", verbose=True)
```

批量处理示例：

```python
from pathlib import Path
from lottery_ocr import LotteryOCR
from lottery_ocr.config import load_config_from_env

# 加载配置
config = load_config_from_env()
ocr = LotteryOCR(config)

# 批量识别
image_dir = Path("img")
for image_path in image_dir.glob("*.jpg"):
    try:
        ticket = ocr.recognize(image_path)
        print(f"{image_path.name}: {ticket.draw_date}")
    except Exception as e:
        print(f"{image_path.name}: 识别失败 - {e}")
```

## ⚙️ 配置

### 环境变量

| 变量名 | 说明 | 默认值 | 必需 |
|--------|------|--------|------|
| `LOTTERY_OCR_API_KEY` | API 密钥 | - | ✅ |
| `LOTTERY_OCR_API_URL` | API 端点 | `https://api.siliconflow.cn/v1/chat/completions` | ❌ |
| `LOTTERY_OCR_MODEL` | 模型名称 | `deepseek-ai/deepseek-vl2` | ❌ |
| `LOTTERY_OCR_TEMPERATURE` | 温度参数 | `0.1` | ❌ |
| `LOTTERY_OCR_MAX_TOKENS` | 最大 token 数 | `1024` | ❌ |
| `LOTTERY_OCR_TIMEOUT` | 超时时间（秒） | `30` | ❌ |
| `LOTTERY_OCR_DEFAULT_IMAGE` | 默认图片路径 | `img/9d33c6e3a812da93b.jpg` | ❌ |

### 配置文件

支持通过 `.env` 文件配置：

```env
# .env
LOTTERY_OCR_API_KEY=sk-xxxxx
LOTTERY_OCR_MODEL=deepseek-ai/deepseek-vl2
LOTTERY_OCR_TEMPERATURE=0.1
```

## 📁 项目结构

```
lottery-ocr/
├── src/
│   └── lottery_ocr/          # 主包
│       ├── __init__.py        # 包初始化
│       ├── core.py            # 核心 OCR 功能
│       ├── models.py          # 数据模型
│       ├── config.py          # 配置管理
│       ├── prompts.py         # 提示词模板
│       ├── cli.py             # 命令行工具
│       ├── app.py             # Streamlit Web 应用
│       └── py.typed           # 类型标记文件
├── tests/                     # 测试目录
├── docs/                      # 文档目录
├── img/                       # 测试图片
├── pyproject.toml             # 项目配置（现代 Python 标准）
├── .env.example               # 环境变量模板
├── .gitignore                 # Git 忽略文件
├── README.md                  # 项目文档
└── CLAUDE.md                  # Claude Code 指导文档
```

## 🎯 双色球规则

### 支持的投注类型

| 类型 | 红球数量 | 蓝球数量 | 说明 |
|------|---------|---------|------|
| 单式 | 6 | 1 | 标准投注 |
| 复式 | 7-20 | 1-16 | 多号码组合 |
| 多注 | - | - | 一张彩票多个投注 |

**号码范围：**
- 红球：1-33
- 蓝球：1-16

### 数据模型

```python
from lottery_ocr import LotteryBet, LotteryTicket

# 单式投注
bet = LotteryBet(
    red_balls=[5, 12, 18, 23, 29, 31],
    blue_balls=[8]
)

# 复式投注
bet = LotteryBet(
    red_balls=[1, 5, 12, 18, 23, 29, 31],  # 7个红球
    blue_balls=[8, 12]  # 2个蓝球
)

# 完整彩票
ticket = LotteryTicket(
    draw_date="2024-12-22",
    bets=[bet]
)
```

## 🛠️ 开发

### 安装开发依赖

```bash
pip install -e ".[dev]"
```

### 代码格式化

```bash
# 使用 Black 格式化代码
black src/ tests/

# 使用 Ruff 检查代码
ruff check src/ tests/
```

### 类型检查

```bash
mypy src/
```

### 运行测试

```bash
pytest
```

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证。

## 🙏 致谢

- [DeepSeek-VL2](https://github.com/deepseek-ai/DeepSeek-VL2) - 强大的视觉语言模型
- [硅基智能](https://siliconflow.cn) - API 服务提供商
- [Streamlit](https://streamlit.io) - 快速构建 Web 应用
- [Pydantic](https://docs.pydantic.dev) - 数据验证库

## ⚠️ 免责声明

本项目仅供学习交流使用，请勿用于非法用途。

---

**⭐ 如果这个项目对你有帮助，请给个 Star！**
