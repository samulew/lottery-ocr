"""
提示词设计

用于 AI 模型识别彩票的提示词模板。
"""

DEFAULT_PROMPT = """从这张双色球彩票中提取信息，只返回 JSON 格式，不要其他说明。

规则：
- 单式：左边6个红球（1-33）+ 右边1个蓝球（1-16）
- 复式：红球7-20个，蓝球2-16个
- 号码范围：红球1-33，蓝球1-16（严格限制）
- 数字不用前导零（用 4 不用 04）

JSON格式：
{
  "draw_date": "YYYY-MM-DD",
  "bets": [
    {
      "red_balls": [1到33的整数，6个或更多],
      "blue_balls": [1到16的整数，1个或更多]
    }
  ]
}

示例：
{
  "draw_date": "2024-12-22",
  "bets": [
    {
      "red_balls": [5, 12, 18, 23, 29, 31],
      "blue_balls": [8]
    }
  ]
}

只返回 JSON，不要任何解释。"""


def get_ocr_prompt(custom_prompt: str = None) -> str:
    """
    获取 OCR 提示词

    Args:
        custom_prompt: 自定义提示词，如果为 None 则使用默认提示词

    Returns:
        提示词字符串
    """
    return custom_prompt if custom_prompt is not None else DEFAULT_PROMPT
