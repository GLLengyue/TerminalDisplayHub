"""
TUI显示引擎
负责内容的循环显示、布局管理和用户界面
"""

import asyncio
import os
import sys
import time
import logging
from typing import Dict, Any, Optional, List
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.layout import Layout
from rich.live import Live
from rich.align import Align
from rich import box
from datetime import datetime

from config_manager import config_manager, DisplayConfig
from weather_module import weather_module
from qrcode_module import qrcode_module
from animation_module import animation_module

logger = logging.getLogger(__name__)

class DisplayEngine:
    """TUI显示引擎"""
    
    def __init__(self):
        self.console = Console()
        self.is_running = False
        self.current_display_index = 0
        self.display_start_time = None
        self.live_display = None
        
    async def start(self):
        """启动显示引擎"""
        try:
            # 加载配置
            if not config_manager.load_config():
                logger.error("配置加载失败，无法启动显示引擎")
                return False
            
            if not config_manager.displays:
                logger.error("没有启用的显示项，无法启动")
                return False
            
            logger.info("显示引擎启动中...")
            self.is_running = True
            
            # 创建布局
            layout = self._create_layout()
            
            # 启动实时显示
            with Live(layout, console=self.console, refresh_per_second=4) as live:
                self.live_display = live
                await self._display_loop(layout)
                
        except KeyboardInterrupt:
            logger.info("用户中断，正在停止...")
        except Exception as e:
            logger.error(f"显示引擎运行错误: {e}")
        finally:
            self.stop()
    
    def _create_layout(self) -> Layout:
        """创建显示布局"""
        layout = Layout()
        
        # 创建主要区域
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="footer", size=3)
        )
        
        return layout
    
    async def _display_loop(self, layout: Layout):
        """主显示循环"""
        while self.is_running:
            try:
                # 获取当前显示配置
                current_display = config_manager.displays[self.current_display_index]
                
                # 记录显示开始时间
                if self.display_start_time is None:
                    self.display_start_time = time.time()
                
                # 更新布局内容
                await self._update_layout(layout, current_display)
                
                # 强制刷新显示
                if self.live_display:
                    self.live_display.refresh()
                
                # 检查是否需要切换到下一个显示项
                elapsed_time = time.time() - self.display_start_time
                if elapsed_time >= current_display.duration:
                    await self._switch_to_next_display()
                
                # 短暂等待
                await asyncio.sleep(0.25)
                
            except Exception as e:
                logger.error(f"显示循环错误: {e}")
                await asyncio.sleep(1)
    
    async def _update_layout(self, layout: Layout, display_config: DisplayConfig):
        """更新布局内容"""
        try:
            # 更新头部
            self._update_header(layout, display_config)
            
            # 更新主内容区域
            await self._update_main_content(layout, display_config)
            
            # 更新底部
            self._update_footer(layout, display_config)
            
        except Exception as e:
            logger.error(f"更新布局失败: {e}")
    
    def _update_header(self, layout: Layout, display_config: DisplayConfig):
        """更新头部信息"""
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            progress = self._get_display_progress(display_config)
            
            header_text = f"🏪 桌游店显示屏 | {current_time} | 进度: {progress}"
            
            header_panel = Panel(
                Align.center(header_text),
                style=config_manager.styles.primary_color,
                box=box.ROUNDED
            )
            
            layout["header"].update(header_panel)
            
        except Exception as e:
            logger.error(f"更新头部失败: {e}")
    
    async def _update_main_content(self, layout: Layout, display_config: DisplayConfig):
        """更新主内容区域"""
        try:
            content = await self._generate_content(display_config)
            
            # 对于天气内容，使用Rich的ANSI处理功能以保持wttr.in的ASCII艺术格式
            if display_config.type == 'weather':
                from rich.text import Text
                # 使用Text.from_ansi()正确处理ANSI转义序列
                formatted_content = Text.from_ansi(content)
                formatted_content.no_wrap = True  # 禁止自动换行
                content_display = Align.center(formatted_content)
            elif display_config.type == 'animation':
                from rich.text import Text
                # 动画内容也可能包含ANSI转义序列
                formatted_content = Text.from_ansi(content)
                formatted_content.no_wrap = True
                content_display = Align.center(formatted_content)
            else:
                # 其他内容类型使用普通居中对齐
                content_display = Align.center(content)
            
            # 创建面板
            panel = Panel(
                content_display,
                title=self._get_display_title(display_config),
                box=box.ROUNDED,
                style=config_manager.styles.text_color
            )
            
            layout["main"].update(panel)
            
        except Exception as e:
            logger.error(f"更新主内容失败: {e}")
            error_panel = Panel(
                Align.center(f"内容加载失败: {str(e)}"),
                title="错误",
                box=box.ROUNDED
            )
            layout["main"].update(error_panel)
    
    def _update_footer(self, layout: Layout, display_config: DisplayConfig):
        """更新底部信息"""
        try:
            # 显示当前项信息和下一项预告
            current_index = self.current_display_index + 1
            total_displays = len(config_manager.displays)
            next_index = (self.current_display_index + 1) % total_displays + 1
            
            remaining_time = self._get_remaining_time(display_config)
            
            footer_text = f"当前: {current_index}/{total_displays} | 剩余时间: {remaining_time}s | 下一项: {next_index}/{total_displays}"
            
            footer_panel = Panel(
                Align.center(footer_text),
                style=config_manager.styles.secondary_color,
                box=box.ROUNDED
            )
            
            layout["footer"].update(footer_panel)
            
        except Exception as e:
            logger.error(f"更新底部失败: {e}")
    
    async def _generate_content(self, display_config: DisplayConfig) -> str:
        """根据显示类型生成内容"""
        try:
            if display_config.type == "weather":
                return await self._generate_weather_content(display_config)
            elif display_config.type == "qrcode":
                return self._generate_qrcode_content(display_config)
            elif display_config.type == "animation":
                return await self._generate_animation_content(display_config)
            elif display_config.type == "text":
                return self._generate_text_content(display_config)
            else:
                return f"未知的显示类型: {display_config.type}"
                
        except Exception as e:
            logger.error(f"生成内容失败: {e}")
            return f"内容生成失败: {str(e)}"
    
    async def _generate_weather_content(self, display_config: DisplayConfig) -> str:
        """生成天气内容"""
        try:
            city = display_config.config.get('city', 'Shanghai')
            weather_data = await weather_module.get_weather(city, display_config.config)
            
            if weather_data:
                return weather_module.format_weather_display(weather_data, display_config.config)
            else:
                return "天气信息获取失败，请检查网络连接"
                
        except Exception as e:
            logger.error(f"生成天气内容失败: {e}")
            return f"天气显示错误: {str(e)}"
    
    def _generate_qrcode_content(self, display_config: DisplayConfig) -> str:
        """生成二维码内容"""
        try:
            data = display_config.config.get('url', 'https://example.com')
            size = display_config.config.get('size', 'medium')
            
            # 使用正确的方法名 generate_qrcode
            qr_ascii = qrcode_module.generate_qrcode(data, {'size': size})
            
            if qr_ascii:
                # 为二维码添加居中对齐
                lines = qr_ascii.split('\n')
                centered_lines = []
                for line in lines:
                    centered_lines.append(line.center(80))  # 二维码需要更宽的空间
                
                return '\n'.join(centered_lines)
            else:
                return "二维码生成失败"
            
        except Exception as e:
            logger.error(f"生成二维码内容失败: {e}")
            return f"二维码显示错误: {str(e)}"
    
    async def _generate_animation_content(self, display_config: DisplayConfig) -> str:
        """生成动画内容"""
        try:
            file_path = display_config.config.get('file', 'examples/sample_animation.txt')
            speed = display_config.config.get('speed', 1.0)
            
            # 首先加载动画
            animation = animation_module.load_animation(file_path, display_config.config)
            
            if animation:
                # 使用同步方法获取当前帧
                animation_frame = animation_module.get_current_frame(animation, {'speed': speed})
                
                if animation_frame:
                    # 直接返回动画帧内容，让Rich的Text.from_ansi()处理ANSI转义序列
                    return animation_frame
                else:
                    return "动画帧获取失败"
            else:
                return "动画加载失败"
                
        except Exception as e:
            logger.error(f"生成动画内容失败: {e}")
            return f"动画显示错误: {str(e)}"
    
    def _generate_text_content(self, display_config: DisplayConfig) -> str:
        """生成文本内容"""
        try:
            text = display_config.config.get('content', '默认文本内容')
            align = display_config.config.get('align', 'center')  # 支持align配置
            
            # 处理多行文本的对齐
            lines = text.split('\n')
            aligned_lines = []
            
            for line in lines:
                if align == 'left':
                    aligned_lines.append(line.ljust(60))
                elif align == 'right':
                    aligned_lines.append(line.rjust(60))
                else:  # center (默认)
                    aligned_lines.append(line.center(60))
            
            return '\n'.join(aligned_lines)
            
        except Exception as e:
            logger.error(f"生成文本内容失败: {e}")
            return f"文本显示错误: {str(e)}"
    
    async def _switch_to_next_display(self):
        """切换到下一个显示项"""
        try:
            self.current_display_index = (self.current_display_index + 1) % len(config_manager.displays)
            self.display_start_time = time.time()  # 立即设置新的开始时间
            
            logger.debug(f"切换到显示项: {self.current_display_index}")
            
            # 移除切换间隔等待，让切换立即生效
            # await asyncio.sleep(config_manager.global_config.cycle_interval)
            
        except Exception as e:
            logger.error(f"切换显示项失败: {e}")
    
    def _get_display_progress(self, display_config: DisplayConfig) -> str:
        """获取当前显示项的进度"""
        if self.display_start_time is None:
            return "0%"
        
        elapsed_time = time.time() - self.display_start_time
        progress = min(100, int((elapsed_time / display_config.duration) * 100))
        return f"{progress}%"
    
    def _get_remaining_time(self, display_config: DisplayConfig) -> int:
        """获取剩余时间"""
        if self.display_start_time is None:
            return display_config.duration
        
        elapsed_time = time.time() - self.display_start_time
        remaining = max(0, int(display_config.duration - elapsed_time))
        return remaining
    
    def _get_display_title(self, display_config: DisplayConfig) -> str:
        """获取显示项标题"""
        type_names = {
            'weather': '天气信息',
            'qrcode': '二维码',
            'animation': '动画播放',
            'text': '文本信息'
        }
        
        base_title = type_names.get(display_config.type, display_config.type)
        
        # 如果配置中有自定义标题，使用自定义标题
        if 'title' in display_config.config:
            return display_config.config['title']
        
        return base_title
    
    def stop(self):
        """停止显示引擎"""
        self.is_running = False
        if hasattr(animation_module, 'stop_animation'):
            animation_module.stop_animation()
        logger.info("显示引擎已停止")
    
    def get_status(self) -> Dict[str, Any]:
        """获取显示引擎状态"""
        return {
            'is_running': self.is_running,
            'current_display_index': self.current_display_index,
            'total_displays': len(config_manager.displays) if config_manager.displays else 0,
            'current_display_type': config_manager.displays[self.current_display_index].type if config_manager.displays else None,
            'uptime': time.time() - self.display_start_time if self.display_start_time else 0
        }

# 全局显示引擎实例
display_engine = DisplayEngine()