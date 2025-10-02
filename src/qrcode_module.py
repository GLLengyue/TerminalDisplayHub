"""
二维码模块
生成二维码并在TUI中显示
"""

import qrcode
import logging
from typing import Dict, Any, Optional, List
from io import StringIO

logger = logging.getLogger(__name__)

class QRCodeModule:
    """二维码模块"""
    
    def __init__(self):
        self.cache = {}
        
    def generate_qrcode(self, data: str, config: Dict[str, Any] = None) -> Optional[str]:
        """生成二维码的ASCII艺术表示"""
        try:
            # 检查缓存
            cache_key = f"{data}_{config.get('size', 'medium') if config else 'medium'}"
            if cache_key in self.cache:
                logger.debug("使用缓存的二维码")
                return self.cache[cache_key]
            
            # 根据配置设置二维码参数
            size_config = self._get_size_config(config.get('size', 'medium') if config else 'medium')
            
            # 创建二维码实例
            qr = qrcode.QRCode(
                version=size_config['version'],
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=size_config['box_size'],
                border=size_config['border'],
            )
            
            # 添加数据
            qr.add_data(data)
            qr.make(fit=True)
            
            # 生成ASCII艺术
            ascii_qr = self._qr_to_ascii(qr, size_config)
            
            # 缓存结果
            self.cache[cache_key] = ascii_qr
            
            logger.info(f"二维码生成成功: {data[:50]}...")
            return ascii_qr
            
        except Exception as e:
            logger.error(f"二维码生成失败: {e}")
            return None
    
    def _get_size_config(self, size: str) -> Dict[str, int]:
        """获取尺寸配置"""
        size_configs = {
            'small': {
                'version': 1,
                'box_size': 1,
                'border': 1
            },
            'medium': {
                'version': 1,
                'box_size': 1,
                'border': 2
            },
            'large': {
                'version': 2,
                'box_size': 1,
                'border': 2
            }
        }
        return size_configs.get(size, size_configs['medium'])
    
    def _qr_to_ascii(self, qr, size_config: Dict[str, int]) -> str:
        """将二维码转换为ASCII艺术"""
        try:
            # 获取二维码矩阵
            matrix = qr.get_matrix()
            
            # 转换为ASCII
            lines = []
            for row in matrix:
                line = ""
                for cell in row:
                    if cell:
                        line += "██"  # 使用双字符块来保持方形
                    else:
                        line += "  "  # 空白
                lines.append(line)
            
            return "\n".join(lines)
            
        except Exception as e:
            logger.error(f"ASCII转换失败: {e}")
            return "二维码生成失败"
    
    def format_qrcode_display(self, url: str, config: Dict[str, Any] = None) -> str:
        """格式化二维码显示内容"""
        lines = []
        
        # 标题
        title = config.get('title', '扫码访问') if config else '扫码访问'
        lines.append(f"📱 {title}")
        lines.append("=" * 40)
        lines.append("")
        
        # 描述文字
        if config and config.get('description'):
            description = config['description']
            lines.append(description)
            lines.append("")
        
        # 生成二维码
        qr_ascii = self.generate_qrcode(url, config)
        if qr_ascii:
            # 居中显示二维码
            qr_lines = qr_ascii.split('\n')
            for qr_line in qr_lines:
                lines.append(f"  {qr_line}")  # 简单的左边距
        else:
            lines.append("二维码生成失败")
        
        lines.append("")
        
        # 显示URL（如果不太长）
        if len(url) <= 50:
            lines.append(f"🔗 链接: {url}")
        else:
            lines.append(f"🔗 链接: {url[:47]}...")
        
        lines.append("")
        lines.append("请使用手机扫描上方二维码")
        
        return "\n".join(lines)
    
    def validate_url(self, url: str) -> bool:
        """验证URL格式"""
        try:
            # 简单的URL验证
            if not url:
                return False
                
            # 检查是否以http://或https://开头
            if not (url.startswith('http://') or url.startswith('https://')):
                return False
                
            # 检查长度（二维码有数据限制）
            if len(url) > 2000:
                logger.warning("URL过长，可能影响二维码生成")
                return False
                
            return True
            
        except Exception as e:
            logger.error(f"URL验证失败: {e}")
            return False
    
    def get_qrcode_info(self, data: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """获取二维码信息"""
        try:
            size_config = self._get_size_config(config.get('size', 'medium') if config else 'medium')
            
            # 创建临时二维码来获取信息
            qr = qrcode.QRCode(
                version=size_config['version'],
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=size_config['box_size'],
                border=size_config['border'],
            )
            qr.add_data(data)
            qr.make(fit=True)
            
            matrix = qr.get_matrix()
            
            return {
                'data_length': len(data),
                'version': qr.version,
                'matrix_size': len(matrix),
                'error_correction': 'L',
                'estimated_size': f"{len(matrix) * 2}x{len(matrix)} 字符"
            }
            
        except Exception as e:
            logger.error(f"获取二维码信息失败: {e}")
            return {}
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        logger.info("二维码缓存已清空")

# 全局二维码模块实例
qrcode_module = QRCodeModule()