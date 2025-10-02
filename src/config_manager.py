"""
配置文件管理器
负责加载、验证和管理配置文件
"""

import yaml
import os
from typing import Dict, Any, List
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class DisplayConfig:
    """单个显示项配置"""
    type: str
    enabled: bool
    duration: int
    config: Dict[str, Any]

@dataclass
class GlobalConfig:
    """全局配置"""
    cycle_interval: int
    screen_width: int
    screen_height: int
    debug: bool

@dataclass
class StyleConfig:
    """样式配置"""
    primary_color: str
    secondary_color: str
    accent_color: str
    text_color: str
    background_color: str
    border_style: str
    title_bold: bool
    title_underline: bool

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config_data = None
        self.global_config = None
        self.displays = []
        self.styles = None
        
    def load_config(self) -> bool:
        """加载配置文件"""
        try:
            if not os.path.exists(self.config_path):
                logger.error(f"配置文件不存在: {self.config_path}")
                return False
                
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config_data = yaml.safe_load(f)
                
            # 验证配置
            if not self._validate_config():
                return False
                
            # 解析配置
            self._parse_config()
            
            logger.info(f"配置文件加载成功: {self.config_path}")
            return True
            
        except yaml.YAMLError as e:
            logger.error(f"YAML解析错误: {e}")
            return False
        except Exception as e:
            logger.error(f"配置加载失败: {e}")
            return False
    
    def _validate_config(self) -> bool:
        """验证配置文件格式"""
        if not isinstance(self.config_data, dict):
            logger.error("配置文件格式错误：根节点必须是字典")
            return False
            
        # 检查必需的顶级键
        required_keys = ['global', 'displays', 'styles']
        for key in required_keys:
            if key not in self.config_data:
                logger.error(f"缺少必需的配置节: {key}")
                return False
        
        # 验证全局配置
        global_config = self.config_data['global']
        required_global_keys = ['cycle_interval', 'screen_width', 'screen_height']
        for key in required_global_keys:
            if key not in global_config:
                logger.error(f"缺少必需的全局配置: {key}")
                return False
                
        # 验证显示配置
        displays = self.config_data['displays']
        if not isinstance(displays, list) or len(displays) == 0:
            logger.error("displays必须是非空列表")
            return False
            
        for i, display in enumerate(displays):
            if not self._validate_display_config(display, i):
                return False
                
        return True
    
    def _validate_display_config(self, display: Dict[str, Any], index: int) -> bool:
        """验证单个显示配置"""
        required_keys = ['type', 'enabled', 'duration', 'config']
        for key in required_keys:
            if key not in display:
                logger.error(f"显示配置 {index} 缺少必需字段: {key}")
                return False
                
        # 验证类型
        valid_types = ['weather', 'qrcode', 'animation', 'text']
        if display['type'] not in valid_types:
            logger.error(f"显示配置 {index} 类型无效: {display['type']}")
            return False
            
        # 验证数值
        if not isinstance(display['duration'], int) or display['duration'] <= 0:
            logger.error(f"显示配置 {index} duration必须是正整数")
            return False
            
        return True
    
    def _parse_config(self):
        """解析配置数据"""
        # 解析全局配置
        global_data = self.config_data['global']
        self.global_config = GlobalConfig(
            cycle_interval=global_data.get('cycle_interval', 10),
            screen_width=global_data.get('screen_width', 80),
            screen_height=global_data.get('screen_height', 24),
            debug=global_data.get('debug', False)
        )
        
        # 解析显示配置
        self.displays = []
        for display_data in self.config_data['displays']:
            if display_data['enabled']:  # 只加载启用的显示项
                display_config = DisplayConfig(
                    type=display_data['type'],
                    enabled=display_data['enabled'],
                    duration=display_data['duration'],
                    config=display_data['config']
                )
                self.displays.append(display_config)
        
        # 解析样式配置
        style_data = self.config_data['styles']
        self.styles = StyleConfig(
            primary_color=style_data.get('primary_color', 'bright_blue'),
            secondary_color=style_data.get('secondary_color', 'bright_green'),
            accent_color=style_data.get('accent_color', 'bright_yellow'),
            text_color=style_data.get('text_color', 'white'),
            background_color=style_data.get('background_color', 'black'),
            border_style=style_data.get('border_style', 'rounded'),
            title_bold=style_data.get('title_bold', True),
            title_underline=style_data.get('title_underline', False)
        )
    
    def get_global_config(self) -> GlobalConfig:
        """获取全局配置"""
        if self.global_config is None:
            raise RuntimeError("配置尚未加载，请先调用 load_config()")
        return self.global_config
    
    def get_displays_by_type(self, display_type: str) -> List[DisplayConfig]:
        """根据类型获取显示配置"""
        return [d for d in self.displays if d.type == display_type]
    
    def reload_config(self) -> bool:
        """重新加载配置文件"""
        logger.info("重新加载配置文件...")
        return self.load_config()
    
    def get_total_cycle_time(self) -> int:
        """获取完整循环时间"""
        return sum(d.duration for d in self.displays) + \
               (len(self.displays) * self.global_config.cycle_interval)

# 全局配置管理器实例
config_manager = ConfigManager()