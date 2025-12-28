"""
双色球彩票 OCR 识别 - Streamlit Web 应用

使用核心模块提供可视化识别界面。
"""

import sys
from pathlib import Path

import requests
import streamlit as st
from PIL import Image
from pydantic import ValidationError

from lottery_ocr import LotteryOCR
from lottery_ocr.config import load_config_from_env


def setup_page():
    """设置页面配置"""
    st.set_page_config(
        page_title="双色球彩票 OCR 识别",
        page_icon="🎲",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_custom_styles():
    """应用自定义 CSS 样式"""
    st.markdown(
        """
    <style>
        /* 主标题样式 */
        .main-title {
            text-align: center;
            color: #FF4B4B;
            font-size: 3em;
            font-weight: bold;
            margin-bottom: 0.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }

        /* 副标题样式 */
        .subtitle {
            text-align: center;
            color: #666;
            font-size: 1.2em;
            margin-bottom: 2em;
        }

        /* 红球样式 */
        .red-ball {
            display: inline-block;
            width: 50px;
            height: 50px;
            line-height: 50px;
            text-align: center;
            border-radius: 50%;
            background: linear-gradient(135deg, #FF6B6B 0%, #EE5A6F 100%);
            color: white;
            font-weight: bold;
            font-size: 1.2em;
            margin: 5px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            animation: bounce 0.5s ease-in-out;
        }

        /* 蓝球样式 */
        .blue-ball {
            display: inline-block;
            width: 50px;
            height: 50px;
            line-height: 50px;
            text-align: center;
            border-radius: 50%;
            background: linear-gradient(135deg, #4E9FFF 0%, #1E88E5 100%);
            color: white;
            font-weight: bold;
            font-size: 1.2em;
            margin: 5px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            animation: bounce 0.5s ease-in-out;
        }

        /* 信息卡片 */
        .info-card {
            background: #f8f9fa;
            border-left: 4px solid #FF4B4B;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }

        /* 弹跳动画 */
        @keyframes bounce {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }

        /* 上传区域样式 */
        .uploadedFile {
            border: 2px dashed #FF4B4B;
            border-radius: 10px;
            padding: 20px;
        }

        /* 按钮样式优化 */
        .stButton > button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            font-size: 1.1em;
            font-weight: bold;
            padding: 0.75em 1.5em;
            border-radius: 10px;
            border: none;
            box-shadow: 0 4px 6px rgba(0,0,0,0.2);
            transition: all 0.3s ease;
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 8px rgba(0,0,0,0.3);
        }
    </style>
    """,
        unsafe_allow_html=True,
    )


def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.image(
            "https://via.placeholder.com/300x100/FF4B4B/FFFFFF?text=双色球OCR",
            use_container_width=True,
        )
        st.markdown("---")

        st.markdown("### 📋 使用说明")
        st.info(
            """
        1️⃣ 上传彩票图片（支持 PNG、JPG、JPEG）

        2️⃣ 点击「开始识别」按钮

        3️⃣ 等待 AI 分析图片

        4️⃣ 查看识别结果
        """
        )

        st.markdown("---")
        st.markdown("### 🎯 支持的投注类型")
        st.success("✅ 单式投注（6红1蓝）")
        st.success("✅ 复式投注（多红多蓝）")
        st.success("✅ 多注投注")

        st.markdown("---")
        st.markdown("### ℹ️ 技术信息")
        st.markdown(
            """
        - **模型**: DeepSeek-VL2
        - **服务商**: 硅基智能
        - **识别类型**: OCR + AI 解析
        """
        )


def render_lottery_results(lottery_ticket):
    """
    渲染识别结果

    Args:
        lottery_ticket: 识别后的彩票数据
    """
    st.success("✅ 识别成功！")

    # 显示开奖日期
    st.markdown(
        f"""
    <div class="info-card">
        <h3 style="margin:0; color:#FF4B4B;">📅 开奖日期</h3>
        <p style="font-size:1.5em; font-weight:bold; margin:10px 0;">{lottery_ticket.draw_date}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # 显示投注信息
    st.markdown(f"### 🎯 投注信息（共 {len(lottery_ticket.bets)} 注）")

    for idx, bet in enumerate(lottery_ticket.bets, 1):
        # 判断投注类型
        bet_icon = "🎫" if bet.is_single else "🎰"

        st.markdown(f"#### {bet_icon} 第 {idx} 注 - {bet.bet_type}")

        # 显示红球
        st.markdown("**🔴 红球区域:**")
        red_balls_html = "".join([f'<div class="red-ball">{ball:02d}</div>' for ball in bet.red_balls])
        st.markdown(f'<div style="text-align:center;">{red_balls_html}</div>', unsafe_allow_html=True)

        # 显示蓝球
        st.markdown("**🔵 蓝球区域:**")
        blue_balls_html = "".join(
            [f'<div class="blue-ball">{ball:02d}</div>' for ball in bet.blue_balls]
        )
        st.markdown(f'<div style="text-align:center;">{blue_balls_html}</div>', unsafe_allow_html=True)

        st.markdown("---")

    # JSON 输出（可展开）
    with st.expander("📊 查看 JSON 数据"):
        st.json(lottery_ticket.model_dump(mode="json"))


def main():
    """主应用函数"""
    setup_page()
    apply_custom_styles()

    # 标题区域
    st.markdown('<h1 class="main-title">🎲 双色球彩票 OCR 识别系统</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">使用 AI 智能识别双色球彩票信息</p>', unsafe_allow_html=True)

    # 渲染侧边栏
    render_sidebar()

    # 主内容区域
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📤 上传彩票图片")
        uploaded_file = st.file_uploader(
            "选择图片文件", type=["png", "jpg", "jpeg"], help="支持 PNG、JPG、JPEG 格式的图片"
        )

        if uploaded_file is not None:
            # 显示上传的图片
            image = Image.open(uploaded_file)
            st.image(image, caption="已上传的彩票图片", use_container_width=True)

            # 显示图片信息
            st.markdown(
                f"""
            <div class="info-card">
                <strong>📄 文件名:</strong> {uploaded_file.name}<br>
                <strong>📏 图片尺寸:</strong> {image.size[0]} × {image.size[1]} px<br>
                <strong>💾 文件大小:</strong> {uploaded_file.size / 1024:.2f} KB
            </div>
            """,
                unsafe_allow_html=True,
            )

    with col2:
        st.markdown("### 🔍 识别结果")

        if uploaded_file is not None:
            if st.button("🚀 开始识别", use_container_width=True):
                with st.spinner("🔄 AI 正在分析彩票图片，请稍候..."):
                    try:
                        # 加载配置
                        config = load_config_from_env()

                        # 读取图片字节
                        image_bytes = uploaded_file.getvalue()

                        # 使用核心模块进行识别
                        ocr = LotteryOCR(config)
                        lottery_ticket = ocr.recognize(
                            image_source=image_bytes, verbose=False  # Web应用不显示详细日志
                        )

                        # 显示识别结果
                        render_lottery_results(lottery_ticket)

                    except ValueError as e:
                        st.error(f"⚙️ 配置错误: {str(e)}")
                        st.info("💡 请确保已设置环境变量 LOTTERY_OCR_API_KEY 或创建 .env 文件")
                    except requests.exceptions.Timeout:
                        st.error("⏱️ 请求超时，请检查网络连接后重试")
                    except requests.exceptions.RequestException as e:
                        st.error(f"🌐 网络请求失败: {str(e)}")
                    except ValidationError as e:
                        st.error(f"❌ 数据验证失败: {str(e)}")
                    except Exception as e:
                        st.error(f"❌ 识别失败: {str(e)}")
                        with st.expander("🔍 查看详细错误信息"):
                            st.code(str(e))
        else:
            st.info("👆 请先上传彩票图片")

    # 底部信息
    st.markdown("---")
    st.markdown(
        """
    <div style="text-align:center; color:#666; padding:20px;">
        <p>⚡ Powered by DeepSeek-VL2 & Streamlit</p>
        <p style="font-size:0.9em;">© 2024 双色球彩票 OCR 识别系统 | 仅供学习交流使用</p>
    </div>
    """,
        unsafe_allow_html=True,
    )


def run_app():
    """应用入口点（用于 pyproject.toml 配置的命令行入口）"""
    main()


if __name__ == "__main__":
    main()
