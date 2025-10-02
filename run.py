#!/usr/bin/env python3
"""
TUI Display System - 启动脚本
桌游店门口显示系统的启动入口
"""

import sys
import os
from pathlib import Path

# 添加src目录到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# 导入并运行主程序
from main import main
import asyncio

if __name__ == "__main__":
    print("=" * 50)
    print("    TUI Display System - 桌游店显示系统")
    print("=" * 50)
    print()
    
    # 检查配置文件
    config_file = "config.yaml"
    if not os.path.exists(config_file):
        print(f"❌ 配置文件不存在: {config_file}")
        print("请确保config.yaml文件存在于项目根目录")
        sys.exit(1)
    
    print(f"✅ 找到配置文件: {config_file}")
    print("🚀 正在启动显示系统...")
    print()
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 程序被用户中断，再见！")
    except Exception as e:
        print(f"\n❌ 程序运行出错: {e}")
        sys.exit(1)