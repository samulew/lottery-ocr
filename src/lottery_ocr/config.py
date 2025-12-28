"""
配置管理

支持从环境变量、配置文件等多种方式加载配置。
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class OCRConfig:
    """
    OCR API 配置

    Attributes:
        api_key: API 密钥
        api_url: API 端点地址
        model: 模型名称
        temperature: 温度参数（0.0-1.0）
        max_tokens: 最大 token 数量
        timeout: 请求超时时间（秒）
    """

    api_key: str
    api_url: str = "https://api.siliconflow.cn/v1/chat/completions"
    model: str = "deepseek-ai/deepseek-vl2"
    temperature: float = 0.1
    max_tokens: int = 1024
    timeout: int = 30

    def __post_init__(self):
        """验证配置"""
        if not self.api_key:
            raise ValueError("API 密钥不能为空")
        if not 0.0 <= self.temperature <= 1.0:
            raise ValueError("温度参数必须在 0.0-1.0 之间")
        if self.max_tokens <= 0:
            raise ValueError("最大 token 数必须大于 0")
        if self.timeout <= 0:
            raise ValueError("超时时间必须大于 0")

    @classmethod
    def from_dict(cls, config_dict: dict) -> "OCRConfig":
        """从字典创建配置"""
        return cls(**config_dict)


def load_config_from_env(env_file: Optional[Path] = None) -> OCRConfig:
    """
    从环境变量加载配置

    Args:
        env_file: .env 文件路径，默认为当前目录的 .env 文件

    Returns:
        OCRConfig 实例

    Raises:
        ValueError: 当必需的环境变量缺失时

    Environment Variables:
        LOTTERY_OCR_API_KEY: API 密钥（必需）
        LOTTERY_OCR_API_URL: API 端点地址（可选）
        LOTTERY_OCR_MODEL: 模型名称（可选）
        LOTTERY_OCR_TEMPERATURE: 温度参数（可选）
        LOTTERY_OCR_MAX_TOKENS: 最大 token 数（可选）
        LOTTERY_OCR_TIMEOUT: 超时时间（可选）
    """
    # 加载 .env 文件
    if env_file is None:
        env_file = Path.cwd() / ".env"

    if env_file.exists():
        load_dotenv(env_file)

    # 从环境变量读取配置
    api_key = os.getenv("LOTTERY_OCR_API_KEY")
    if not api_key:
        raise ValueError(
            "未找到 API 密钥。请设置环境变量 LOTTERY_OCR_API_KEY 或创建 .env 文件"
        )

    return OCRConfig(
        api_key=api_key,
        api_url=os.getenv(
            "LOTTERY_OCR_API_URL", "https://api.siliconflow.cn/v1/chat/completions"
        ),
        model=os.getenv("LOTTERY_OCR_MODEL", "deepseek-ai/deepseek-vl2"),
        temperature=float(os.getenv("LOTTERY_OCR_TEMPERATURE", "0.1")),
        max_tokens=int(os.getenv("LOTTERY_OCR_MAX_TOKENS", "1024")),
        timeout=int(os.getenv("LOTTERY_OCR_TIMEOUT", "30")),
    )


@dataclass
class AppConfig:
    """
    应用配置

    Attributes:
        default_image_path: 默认图片路径（CLI 工具使用）
    """

    default_image_path: str = "img/9d33c6e3a812da93b.jpg"

    @classmethod
    def from_env(cls) -> "AppConfig":
        """从环境变量加载应用配置"""
        return cls(
            default_image_path=os.getenv(
                "LOTTERY_OCR_DEFAULT_IMAGE", "img/9d33c6e3a812da93b.jpg"
            )
        )
