"""
双色球彩票 OCR 识别 - 命令行工具

提供命令行界面进行彩票识别。
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from lottery_ocr import LotteryOCR, recognize_lottery
from lottery_ocr.config import AppConfig, OCRConfig, load_config_from_env


def print_header():
    """打印程序头部"""
    print("=" * 60)
    print("双色球彩票 OCR 识别程序")
    print("=" * 60)


def print_result(lottery_ticket, verbose: bool = True):
    """
    打印识别结果

    Args:
        lottery_ticket: 识别后的彩票数据
        verbose: 是否显示详细信息
    """
    print("\n" + "=" * 60)
    print("【识别结果】")
    print("=" * 60)
    print(f"开奖日期: {lottery_ticket.draw_date}")
    print(f"投注数量: {len(lottery_ticket.bets)} 注\n")

    for idx, bet in enumerate(lottery_ticket.bets, 1):
        print(f"第 {idx} 注:")
        print(f"  红球 ({len(bet.red_balls)}个): {bet.red_balls}")
        print(f"  蓝球 ({len(bet.blue_balls)}个): {bet.blue_balls}")
        print(f"  类型: {bet.bet_type}")
        print()

    # 输出 JSON 格式
    if verbose:
        print("=" * 60)
        print("【JSON 格式输出】")
        print("=" * 60)
        print(lottery_ticket.model_dump_json(indent=2))

    print("\n" + "=" * 60)
    print("✓ 处理完成")
    print("=" * 60)


def recognize_from_file(
    image_path: Path, config: OCRConfig, verbose: bool = True
) -> Optional[object]:
    """
    从文件识别彩票

    Args:
        image_path: 图片文件路径
        config: OCR 配置
        verbose: 是否显示详细信息

    Returns:
        识别后的彩票数据，如果失败则返回 None
    """
    try:
        print(f"\n【识别图片】{image_path}")

        if not image_path.exists():
            print(f"\n❌ 错误: 图片文件不存在: {image_path}")
            return None

        print("\n开始识别...")

        # 使用核心模块进行识别
        ocr = LotteryOCR(config)
        lottery_ticket = ocr.recognize(
            image_source=image_path,
            verbose=verbose,  # 显示详细信息
        )

        # 输出结果
        print_result(lottery_ticket, verbose)

        return lottery_ticket

    except ValidationError as e:
        print(f"\n❌ 数据验证失败: {str(e)}")
        if verbose:
            import traceback

            traceback.print_exc()
        return None
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        if verbose:
            import traceback

            traceback.print_exc()
        return None


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description="双色球彩票 OCR 识别工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用默认图片路径识别
  lottery-ocr

  # 指定图片路径
  lottery-ocr -i img/ticket.jpg

  # 指定 API 密钥
  lottery-ocr -i img/ticket.jpg -k YOUR_API_KEY

  # 简洁模式（不显示详细日志）
  lottery-ocr -i img/ticket.jpg -q

  # 使用 .env 文件配置（推荐）
  lottery-ocr -i img/ticket.jpg

环境变量:
  LOTTERY_OCR_API_KEY       API 密钥（必需）
  LOTTERY_OCR_API_URL       API 端点地址
  LOTTERY_OCR_MODEL         模型名称
  LOTTERY_OCR_DEFAULT_IMAGE 默认图片路径
        """,
    )

    parser.add_argument(
        "-i",
        "--image",
        type=str,
        help="图片文件路径（如果不指定，使用默认路径或环境变量配置）",
    )

    parser.add_argument("-k", "--api-key", type=str, help="API 密钥（也可通过环境变量设置）")

    parser.add_argument(
        "-u", "--api-url", type=str, help="API 端点地址（也可通过环境变量设置）"
    )

    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="简洁模式（不显示详细日志）",
    )

    parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="输出 JSON 结果到文件",
    )

    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version="lottery-ocr 1.0.0",
    )

    return parser


def main():
    """命令行工具主入口"""
    parser = create_parser()
    args = parser.parse_args()

    print_header()

    # 加载配置
    try:
        if args.api_key:
            # 使用命令行参数提供的配置
            config = OCRConfig(
                api_key=args.api_key,
                api_url=args.api_url
                or "https://api.siliconflow.cn/v1/chat/completions",
            )
        else:
            # 从环境变量加载配置
            config = load_config_from_env()
    except ValueError as e:
        print(f"\n❌ 配置错误: {str(e)}")
        print("\n💡 提示:")
        print("  1. 设置环境变量 LOTTERY_OCR_API_KEY")
        print("  2. 或创建 .env 文件")
        print("  3. 或使用 -k 参数指定 API 密钥")
        sys.exit(1)

    # 确定图片路径
    if args.image:
        image_path = Path(args.image)
    else:
        # 使用默认路径
        app_config = AppConfig.from_env()
        image_path = Path(app_config.default_image_path)

    # 执行识别
    verbose = not args.quiet
    lottery_ticket = recognize_from_file(image_path, config, verbose)

    if lottery_ticket is None:
        sys.exit(1)

    # 保存到文件
    if args.output:
        output_path = Path(args.output)
        try:
            output_path.write_text(
                lottery_ticket.model_dump_json(indent=2), encoding="utf-8"
            )
            print(f"\n✓ 结果已保存到: {output_path}")
        except Exception as e:
            print(f"\n❌ 保存文件失败: {str(e)}")
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
