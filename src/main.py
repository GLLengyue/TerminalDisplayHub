#!/usr/bin/env python3
"""
TUI Display System - 主应用程序
用于桌游店门口的5寸屏幕显示系统
"""

import asyncio
import signal
import sys
import os
from pathlib import Path
from typing import Optional
import logging

from config_manager import ConfigManager
from display_engine import DisplayEngine
from weather_module import WeatherModule
from qrcode_module import QRCodeModule
from animation_module import AnimationModule


class DisplayApp:
    """主应用程序类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """初始化应用程序
        
        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path
        self.config_manager: Optional[ConfigManager] = None
        self.display_engine: Optional[DisplayEngine] = None
        self.weather_module: Optional[WeatherModule] = None
        self.qrcode_module: Optional[QRCodeModule] = None
        self.animation_module: Optional[AnimationModule] = None
        self.running = False
        
        # 设置日志
        self._setup_logging()
        
    def _setup_logging(self):
        """设置日志系统"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('display_app.log'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """初始化所有模块"""
        try:
            self.logger.info("正在初始化显示系统...")
            
            # 检查配置文件
            if not os.path.exists(self.config_path):
                self.logger.error(f"配置文件不存在: {self.config_path}")
                return False
                
            # 初始化配置管理器
            self.config_manager = ConfigManager(self.config_path)
            if not self.config_manager.load_config():
                self.logger.error("配置文件加载失败")
                return False
                
            # 获取全局配置
            global_config = self.config_manager.get_global_config()
            
            # 设置调试模式
            if global_config.debug:
                logging.getLogger().setLevel(logging.DEBUG)
                self.logger.debug("调试模式已启用")
                
            # 初始化各个模块
            self.weather_module = WeatherModule()
            self.qrcode_module = QRCodeModule()
            self.animation_module = AnimationModule()
            
            # 初始化显示引擎
            self.display_engine = DisplayEngine()
            
            self.logger.info("所有模块初始化完成")
            return True
            
        except Exception as e:
            self.logger.error(f"初始化失败: {e}")
            return False
            
    async def start(self):
        """启动应用程序"""
        if not await self.initialize():
            self.logger.error("应用程序初始化失败")
            return False
            
        try:
            self.logger.info("启动显示系统...")
            self.running = True
            
            # 启动显示引擎
            await self.display_engine.start()
            
            # 主循环
            while self.running:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.info("收到中断信号，正在关闭...")
        except Exception as e:
            self.logger.error(f"运行时错误: {e}")
        finally:
            await self.stop()
            
        return True
        
    async def stop(self):
        """停止应用程序"""
        self.logger.info("正在停止显示系统...")
        self.running = False
        
        if self.display_engine:
            self.display_engine.stop()  # 移除 await，因为 stop() 不是异步方法
            
        # 清理资源
        if self.weather_module:
            self.weather_module.clear_cache()
        if self.qrcode_module:
            self.qrcode_module.clear_cache()
        if self.animation_module:
            self.animation_module.stop_animation()
            
        self.logger.info("显示系统已停止")
        
    def reload_config(self):
        """重新加载配置"""
        try:
            self.logger.info("重新加载配置...")
            if self.config_manager and self.config_manager.reload_config():
                self.logger.info("配置重新加载成功")
                return True
            else:
                self.logger.error("配置重新加载失败")
                return False
        except Exception as e:
            self.logger.error(f"重新加载配置时出错: {e}")
            return False


def signal_handler(signum, frame, app: DisplayApp):
    """信号处理器"""
    print(f"\n收到信号 {signum}，正在关闭应用程序...")
    app.running = False


async def main():
    """主函数"""
    # 检查命令行参数
    config_path = "config.yaml"
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
        
    # 创建应用程序实例
    app = DisplayApp(config_path)
    
    # 设置信号处理
    signal.signal(signal.SIGINT, lambda s, f: signal_handler(s, f, app))
    signal.signal(signal.SIGTERM, lambda s, f: signal_handler(s, f, app))
    
    # 启动应用程序
    success = await app.start()
    
    if success:
        print("显示系统正常退出")
        sys.exit(0)
    else:
        print("显示系统异常退出")
        sys.exit(1)


if __name__ == "__main__":
    # 设置事件循环策略（适用于某些系统）
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    # 运行主程序
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序运行出错: {e}")
        sys.exit(1)