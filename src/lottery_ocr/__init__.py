"""
双色球彩票 OCR 识别系统

使用 DeepSeek-VL2 视觉模型智能识别双色球彩票图片，提取开奖日期和号码信息。
"""

__version__ = "1.0.0"
__author__ = "Lottery OCR Team"

from lottery_ocr.core import LotteryOCR, recognize_lottery
from lottery_ocr.models import LotteryBet, LotteryTicket
from lottery_ocr.config import OCRConfig, load_config_from_env

__all__ = [
    "LotteryOCR",
    "recognize_lottery",
    "LotteryBet",
    "LotteryTicket",
    "OCRConfig",
    "load_config_from_env",
]
