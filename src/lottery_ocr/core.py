"""
核心 OCR 功能

提供双色球彩票的识别功能。
"""

import base64
import json
import re
from pathlib import Path
from typing import Union

import requests
from pydantic import ValidationError

from lottery_ocr.config import OCRConfig
from lottery_ocr.models import LotteryTicket
from lottery_ocr.prompts import get_ocr_prompt


class LotteryOCR:
    """
    双色球彩票 OCR 识别器

    使用 DeepSeek-VL2 视觉模型进行图片识别。
    """

    def __init__(self, config: OCRConfig):
        """
        初始化识别器

        Args:
            config: OCR 配置对象
        """
        self.config = config

    def encode_image(self, image_source: Union[str, Path, bytes]) -> str:
        """
        编码图片为 Base64

        Args:
            image_source: 图片文件路径或图片字节数据

        Returns:
            Base64 编码的字符串

        Raises:
            FileNotFoundError: 图片文件不存在
            Exception: 读取图片失败
        """
        if isinstance(image_source, (str, Path)):
            # 从文件路径读取
            image_path = Path(image_source)
            if not image_path.exists():
                raise FileNotFoundError(f"图片文件不存在: {image_path}")

            try:
                with open(image_path, "rb") as f:
                    image_bytes = f.read()
            except Exception as e:
                raise Exception(f"读取图片失败: {str(e)}")
        else:
            # 直接使用字节数据
            image_bytes = image_source

        return base64.b64encode(image_bytes).decode("utf-8")

    def call_api(self, image_base64: str, prompt: str = None) -> dict:
        """
        调用 DeepSeek-VL2 API 进行 OCR 识别

        Args:
            image_base64: Base64 编码的图片
            prompt: 自定义提示词，如果为 None 则使用默认提示词

        Returns:
            API 响应的 JSON 数据

        Raises:
            Exception: API 请求失败
        """
        actual_prompt = get_ocr_prompt(prompt)

        payload = {
            "model": self.config.model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_base64}"},
                        },
                        {"type": "text", "text": actual_prompt},
                    ],
                }
            ],
            "stream": False,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }

        try:
            response = requests.post(
                self.config.api_url,
                headers=headers,
                json=payload,
                timeout=self.config.timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            # 打印详细错误信息
            error_detail = ""
            try:
                error_detail = response.json()
                print("\n【API 错误详情】")
                print(json.dumps(error_detail, indent=2, ensure_ascii=False))
            except:
                error_detail = response.text
                print("\n【API 错误响应】")
                print(error_detail)
            raise Exception(f"API 请求失败: {str(e)}\n详情: {error_detail}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API 请求失败: {str(e)}")

    def extract_json(self, text: str) -> dict:
        """
        从文本中提取 JSON 数据

        Args:
            text: 包含 JSON 的文本

        Returns:
            提取的 JSON 字典

        Raises:
            ValueError: 无法从文本中提取有效的 JSON
        """
        # 预处理：修复前导零问题（如 04 -> 4）
        text = re.sub(r"\b0+(\d+)\b", r"\1", text)

        # 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 尝试提取 JSON 代码块
        json_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
        if json_match:
            try:
                cleaned_text = re.sub(r"\b0+(\d+)\b", r"\1", json_match.group(1))
                return json.loads(cleaned_text)
            except json.JSONDecodeError:
                pass

        # 尝试提取花括号内容
        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        if json_match:
            try:
                cleaned_text = re.sub(r"\b0+(\d+)\b", r"\1", json_match.group(0))
                return json.loads(cleaned_text)
            except json.JSONDecodeError:
                pass

        raise ValueError(f"无法从响应中提取 JSON 数据:\n{text}")

    def parse_response(self, api_response: dict) -> LotteryTicket:
        """
        解析 API 响应并验证数据

        Args:
            api_response: API 返回的响应

        Returns:
            验证后的彩票数据

        Raises:
            ValueError: API 响应格式错误
            ValidationError: 数据验证失败
        """
        if "choices" not in api_response or len(api_response["choices"]) == 0:
            raise ValueError("API 响应格式错误：缺少 choices 字段")

        content = api_response["choices"][0]["message"]["content"]
        lottery_data = self.extract_json(content)
        lottery_ticket = LotteryTicket(**lottery_data)
        return lottery_ticket

    def recognize(
        self, image_source: Union[str, Path, bytes], verbose: bool = False, prompt: str = None
    ) -> LotteryTicket:
        """
        识别彩票图片（主入口函数）

        Args:
            image_source: 图片文件路径或图片字节数据
            verbose: 是否打印详细信息
            prompt: 自定义提示词

        Returns:
            识别并验证后的彩票数据

        Raises:
            FileNotFoundError: 图片文件不存在
            ValidationError: 数据验证失败
            Exception: 识别过程中的其他错误
        """
        if verbose:
            print("【步骤 1】编码图片...")
        image_base64 = self.encode_image(image_source)

        if verbose:
            print(f"✓ 图片编码成功，大小: {len(image_base64)} 字符")
            print("\n【步骤 2】调用 API...")

        api_response = self.call_api(image_base64, prompt)

        if verbose:
            print("✓ API 调用成功")
            print("\n【步骤 3】解析数据...")
            content = api_response["choices"][0]["message"]["content"]
            print(f"\n【API 原始返回】\n{content}\n")

        lottery_ticket = self.parse_response(api_response)

        if verbose:
            print("✓ 数据验证通过")

        return lottery_ticket


def recognize_lottery(
    image_source: Union[str, Path, bytes],
    api_key: str = None,
    api_url: str = None,
    verbose: bool = False,
    config: OCRConfig = None,
) -> LotteryTicket:
    """
    识别双色球彩票（便捷函数）

    Args:
        image_source: 图片文件路径或图片字节数据
        api_key: API 密钥（如果提供了 config 则忽略）
        api_url: API 地址（如果提供了 config 则忽略）
        verbose: 是否打印详细信息
        config: OCR 配置对象（优先使用）

    Returns:
        识别并验证后的彩票数据

    Raises:
        ValueError: 未提供 API 密钥或配置
        FileNotFoundError: 图片文件不存在
        ValidationError: 数据验证失败
        Exception: 识别过程中的其他错误
    """
    if config is None:
        if api_key is None:
            raise ValueError("必须提供 api_key 或 config 参数")
        config = OCRConfig(
            api_key=api_key,
            api_url=api_url or "https://api.siliconflow.cn/v1/chat/completions",
        )

    ocr = LotteryOCR(config)
    return ocr.recognize(image_source, verbose=verbose)
