"""
数据模型定义

定义双色球彩票的数据结构，使用 Pydantic 进行数据验证。
"""

from datetime import date
from typing import List

from pydantic import BaseModel, Field, field_validator


class LotteryBet(BaseModel):
    """
    单个投注组合

    Attributes:
        red_balls: 红球号码列表，6-20个号码，范围1-33
        blue_balls: 蓝球号码列表，1-16个号码，范围1-16
    """

    red_balls: List[int] = Field(..., description="红球号码列表，至少6个，范围1-33")
    blue_balls: List[int] = Field(..., description="蓝球号码列表，至少1个，范围1-16")

    @field_validator("red_balls")
    @classmethod
    def validate_red_balls(cls, v: List[int]) -> List[int]:
        """验证红球号码"""
        if len(v) < 6:
            raise ValueError("红球至少需要6个")
        if len(v) > 20:
            raise ValueError("红球最多20个")
        if not all(1 <= ball <= 33 for ball in v):
            raise ValueError("红球号码必须在1-33之间")
        if len(v) != len(set(v)):
            raise ValueError("红球号码不能重复")
        return sorted(v)

    @field_validator("blue_balls")
    @classmethod
    def validate_blue_balls(cls, v: List[int]) -> List[int]:
        """验证蓝球号码"""
        if len(v) < 1:
            raise ValueError("蓝球至少需要1个")
        if len(v) > 16:
            raise ValueError("蓝球最多16个")
        if not all(1 <= ball <= 16 for ball in v):
            raise ValueError("蓝球号码必须在1-16之间")
        if len(v) != len(set(v)):
            raise ValueError("蓝球号码不能重复")
        return sorted(v)

    @property
    def is_single(self) -> bool:
        """判断是否为单式投注"""
        return len(self.red_balls) == 6 and len(self.blue_balls) == 1

    @property
    def bet_type(self) -> str:
        """获取投注类型"""
        return "单式投注" if self.is_single else "复式投注"


class LotteryTicket(BaseModel):
    """
    彩票票据信息

    Attributes:
        draw_date: 开奖日期
        bets: 投注组合列表
    """

    draw_date: date = Field(..., description="开奖日期")
    bets: List[LotteryBet] = Field(..., description="投注组合列表")

    @field_validator("bets")
    @classmethod
    def validate_bets(cls, v: List[LotteryBet]) -> List[LotteryBet]:
        """验证投注列表"""
        if len(v) < 1:
            raise ValueError("至少需要一个投注组合")
        return v

    @property
    def total_bets(self) -> int:
        """获取总投注数"""
        return len(self.bets)
