"""
ANSI动画模块
加载和播放ANSI动画文件
"""

import os
import time
import asyncio
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import re

logger = logging.getLogger(__name__)

@dataclass
class AnimationFrame:
    """动画帧数据"""
    content: str
    duration: float = 3.0  # 默认帧持续时间

@dataclass
class Animation:
    """动画数据"""
    name: str
    frames: List[AnimationFrame]
    loop: bool = True
    total_duration: float = 0.0

class AnimationModule:
    """ANSI动画模块"""
    
    def __init__(self):
        self.animations = {}
        self.current_animation = None
        self.is_playing = False
        self.animation_task = None
        
    def load_animation(self, file_path: str, config: Dict[str, Any] = None) -> Optional[Animation]:
        """加载动画文件"""
        try:
            if not os.path.exists(file_path):
                logger.error(f"动画文件不存在: {file_path}")
                return None
                
            # 检查缓存
            cache_key = file_path
            if cache_key in self.animations:
                logger.debug(f"使用缓存的动画: {file_path}")
                return self.animations[cache_key]
            
            # 读取文件
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # 解析动画
            animation = self._parse_animation_content(content, file_path, config)
            
            if animation:
                self.animations[cache_key] = animation
                logger.info(f"动画加载成功: {file_path}, 帧数: {len(animation.frames)}")
                return animation
            else:
                logger.error(f"动画解析失败: {file_path}")
                return None
                
        except Exception as e:
            logger.error(f"加载动画文件失败: {e}")
            return None
    
    def _parse_animation_content(self, content: str, file_path: str, config: Dict[str, Any] = None) -> Optional[Animation]:
        """解析动画内容"""
        try:
            animation_name = os.path.basename(file_path)
            
            # 首先检查内容是否包含帧分隔符，如果有则按多帧处理
            frame_separator = config.get('frame_separator', '---FRAME---') if config else '---FRAME---'
            
            if frame_separator in content:
                # 包含帧分隔符，按多帧动画处理
                return self._parse_text_animation(content, animation_name, config)
            elif '[2J[3J[H' in content or '\x1b[2J\x1b[3J\x1b[H' in content:
                # 包含ANSI清屏序列，按ANSI动画处理
                return self._parse_ansi_animation(content, animation_name, config)
            else:
                # 不包含帧分隔符，按单帧ANSI文件处理
                return self._parse_ansi_file(content, animation_name, config)
                
        except Exception as e:
            logger.error(f"解析动画内容失败: {e}")
            return None
    
    def _parse_ansi_file(self, content: str, name: str, config: Dict[str, Any] = None) -> Animation:
        """解析ANSI文件"""
        # 清理ANSI内容，移除清屏和光标定位命令
        cleaned_content = self._clean_ansi_content(content)
        
        # 对于单帧ANSI文件，创建单帧动画
        frame = AnimationFrame(
            content=cleaned_content,
            duration=config.get('frame_duration', 0.1) if config else 0.1
        )
        
        animation = Animation(
            name=name,
            frames=[frame],
            loop=config.get('loop', True) if config else True,
            total_duration=frame.duration
        )
        
        return animation
    
    def _parse_ansi_animation(self, content: str, name: str, config: Dict[str, Any] = None) -> Animation:
        """解析ANSI动画文件（使用清屏序列分割帧）"""
        frame_duration = config.get('frame_duration', 0.5) if config else 0.5  # ANSI动画通常播放更快
        
        # 分割帧：使用ANSI清屏序列作为分隔符
        # 支持文本形式和实际转义序列
        frames = []
        
        # 先尝试按文本形式的ANSI序列分割
        if '[2J[3J[H' in content:
            frame_contents = content.split('[2J[3J[H')
        elif '\x1b[2J\x1b[3J\x1b[H' in content:
            frame_contents = content.split('\x1b[2J\x1b[3J\x1b[H')
        else:
            # 如果都没有，按行分割
            frame_contents = [content]
        
        for i, frame_content in enumerate(frame_contents):
            if frame_content.strip():  # 跳过空帧
                # 为每帧添加清屏序列（除了第一帧，因为它可能不以清屏序列开头）
                if i > 0 or not frame_content.startswith('[2J[3J[H'):
                    frame_content = '[2J[3J[H' + frame_content
                
                # 清理ANSI内容
                cleaned_content = self._clean_ansi_content(frame_content.strip())
                frame = AnimationFrame(
                    content=cleaned_content,
                    duration=frame_duration
                )
                frames.append(frame)
        
        total_duration = sum(frame.duration for frame in frames)
        
        animation = Animation(
            name=name,
            frames=frames,
            loop=config.get('loop', True) if config else True,
            total_duration=total_duration
        )
        
        return animation
    
    def _parse_text_animation(self, content: str, name: str, config: Dict[str, Any] = None) -> Animation:
        """解析文本动画文件（多帧）"""
        # 按特定分隔符分割帧（例如 "---FRAME---"）
        frame_separator = config.get('frame_separator', '---FRAME---') if config else '---FRAME---'
        frame_duration = config.get('frame_duration', 3.0) if config else 3.0
        
        if frame_separator in content:
            frame_contents = content.split(frame_separator)
            frames = []
            
            for frame_content in frame_contents:
                if frame_content.strip():  # 跳过空帧
                    # 清理每一帧的ANSI内容
                    cleaned_content = self._clean_ansi_content(frame_content.strip())
                    frame = AnimationFrame(
                        content=cleaned_content,
                        duration=frame_duration
                    )
                    frames.append(frame)
        else:
            # 如果没有分隔符，按行分割创建简单的文字动画
            lines = content.strip().split('\n')
            frames = []
            
            for line in lines:
                if line.strip():
                    frame = AnimationFrame(
                        content=line,
                        duration=frame_duration
                    )
                    frames.append(frame)
        
        total_duration = sum(frame.duration for frame in frames)
        
        animation = Animation(
            name=name,
            frames=frames,
            loop=config.get('loop', True) if config else True,
            total_duration=total_duration
        )
        
        return animation
    
    def _clean_ansi_content(self, content: str) -> str:
        """清理ANSI内容，移除可能导致显示问题的控制序列，并转换文本形式的ANSI序列"""
        # 首先将文本形式的ANSI序列转换为实际的转义字符
        content = content.replace('[', '\x1b[')
        
        # 移除清屏命令 [2J
        content = re.sub(r'\x1b\[2J', '', content)
        # 移除光标定位命令 [H 或 [1;1H
        content = re.sub(r'\x1b\[H', '', content)
        content = re.sub(r'\x1b\[\d+;\d+H', '', content)
        # 移除其他可能的光标控制命令
        content = re.sub(r'\x1b\[\d*[ABCD]', '', content)
        
        return content

    def get_current_frame(self, animation: Animation, config: Dict[str, Any] = None) -> str:
        """获取当前帧内容（用于显示引擎）"""
        if not animation or not animation.frames:
            return "动画数据无效"
        
        try:
            # 获取播放配置
            speed = config.get('speed', 1.0) if config else 1.0
            
            # 计算当前应该显示的帧
            current_time = time.time()
            
            # 如果没有开始时间，设置开始时间
            if not hasattr(self, 'animation_start_time') or self.current_animation != animation:
                self.animation_start_time = current_time
                self.current_animation = animation
            
            # 计算经过的时间
            elapsed_time = (current_time - self.animation_start_time) * speed
            
            # 计算当前帧索引
            total_frame_time = 0
            frame_index = 0
            
            for i, frame in enumerate(animation.frames):
                if elapsed_time < total_frame_time + frame.duration:
                    frame_index = i
                    break
                total_frame_time += frame.duration
            else:
                # 如果超过了总时长
                if animation.loop:
                    # 循环播放，重置时间
                    self.animation_start_time = current_time
                    frame_index = 0
                else:
                    # 不循环，显示最后一帧
                    frame_index = len(animation.frames) - 1
            
            return animation.frames[frame_index].content
            
        except Exception as e:
            logger.error(f"获取动画帧失败: {e}")
            return "动画帧获取失败"

    async def play_animation(self, animation: Animation, config: Dict[str, Any] = None) -> str:
        """播放动画并返回当前帧内容（异步版本，用于完整播放）"""
        if not animation or not animation.frames:
            return "动画数据无效"
        
        try:
            # 获取播放配置
            speed = config.get('speed', 1.0) if config else 1.0
            loop = config.get('loop', animation.loop) if config else animation.loop
            
            self.current_animation = animation
            self.is_playing = True
            
            frame_index = 0
            start_time = time.time()
            
            while self.is_playing:
                # 获取当前帧
                frame = animation.frames[frame_index]
                
                # 应用速度调整
                adjusted_duration = frame.duration / speed
                
                # 返回当前帧内容
                current_content = frame.content
                
                # 等待帧持续时间
                await asyncio.sleep(adjusted_duration)
                
                # 移动到下一帧
                frame_index += 1
                
                # 检查是否需要循环
                if frame_index >= len(animation.frames):
                    if loop:
                        frame_index = 0
                    else:
                        self.is_playing = False
                        break
                
                # 如果是单帧动画且不循环，直接返回
                if len(animation.frames) == 1 and not loop:
                    return current_content
            
            return current_content
            
        except Exception as e:
            logger.error(f"播放动画失败: {e}")
            self.is_playing = False
            return "动画播放失败"
    
    def stop_animation(self):
        """停止当前动画"""
        self.is_playing = False
        if self.animation_task:
            self.animation_task.cancel()
            self.animation_task = None
        logger.info("动画播放已停止")
    
    def format_animation_display(self, file_path: str, config: Dict[str, Any] = None) -> str:
        """格式化动画显示内容"""
        try:
            # 加载动画
            animation = self.load_animation(file_path, config)
            if not animation:
                return "动画加载失败"
            
            lines = []
            
            # 标题
            title = config.get('title', '动画播放') if config else '动画播放'
            lines.append(f"🎬 {title}")
            lines.append("=" * 40)
            lines.append("")
            
            # 如果是单帧动画，直接显示内容
            if len(animation.frames) == 1:
                lines.append(animation.frames[0].content)
            else:
                # 多帧动画显示第一帧
                lines.append(animation.frames[0].content)
                lines.append("")
                lines.append(f"📊 动画信息: {len(animation.frames)} 帧")
                lines.append(f"⏱️  总时长: {animation.total_duration:.1f}秒")
                if animation.loop:
                    lines.append("🔄 循环播放")
            
            return "\n".join(lines)
            
        except Exception as e:
            logger.error(f"格式化动画显示失败: {e}")
            return "动画显示失败"
    
    def get_animation_info(self, file_path: str) -> Dict[str, Any]:
        """获取动画信息"""
        try:
            animation = self.load_animation(file_path)
            if not animation:
                return {}
            
            return {
                'name': animation.name,
                'frame_count': len(animation.frames),
                'total_duration': animation.total_duration,
                'loop': animation.loop,
                'file_path': file_path,
                'file_size': os.path.getsize(file_path) if os.path.exists(file_path) else 0
            }
            
        except Exception as e:
            logger.error(f"获取动画信息失败: {e}")
            return {}
    
    def create_sample_animation(self, output_path: str):
        """创建示例动画文件"""
        try:
            sample_content = """
🎲 欢迎来到桌游店！ 🎲

---FRAME---

🎯 各种精彩桌游等你来玩！ 🎯

---FRAME---

🏆 和朋友一起享受游戏时光！ 🏆

---FRAME---

🎊 快来加入我们吧！ 🎊
"""
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(sample_content.strip())
            
            logger.info(f"示例动画文件创建成功: {output_path}")
            
        except Exception as e:
            logger.error(f"创建示例动画失败: {e}")
    
    def clear_cache(self):
        """清空动画缓存"""
        self.animations.clear()
        logger.info("动画缓存已清空")

# 全局动画模块实例
animation_module = AnimationModule()