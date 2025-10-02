"""
天气信息模块
从 wttr.in 获取天气数据并格式化显示
"""

import requests
import json
import time
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class WeatherData:
    """天气数据结构"""
    city: str
    temperature: str
    condition: str
    humidity: str
    wind: str
    feels_like: str
    last_updated: datetime
    forecast: list = None

class WeatherModule:
    """天气模块"""
    
    def __init__(self):
        self.cache = {}
        self.last_update = {}
        self.update_interval = 1800  # 30分钟，默认值
        
    async def get_weather(self, city: str = "Shanghai", config: Dict[str, Any] = None) -> Optional[WeatherData]:
        """获取天气信息"""
        if config:
            self.update_interval = config.get('update_interval', 1800)
            
        # 检查缓存
        cache_key = city.lower()
        now = datetime.now()
        
        if (cache_key in self.cache and 
            cache_key in self.last_update and
            (now - self.last_update[cache_key]).seconds < self.update_interval):
            logger.debug(f"使用缓存的天气数据: {city}")
            return self.cache[cache_key]
        
        # 获取新数据
        weather_data = await self._fetch_weather_data(city, config)
        if weather_data:
            self.cache[cache_key] = weather_data
            self.last_update[cache_key] = now
            logger.info(f"天气数据更新成功: {city}")
        
        return weather_data
    
    async def _fetch_weather_data(self, city: str, config: Dict[str, Any] = None) -> Optional[WeatherData]:
        """从 wttr.in 获取天气数据（文本格式）"""
        try:
            # 使用 wttr.in 的文本格式输出，更美观
            # ?lang=zh 中文
            # 不使用任何格式参数，获取完整的ASCII艺术天气显示
            url = f"https://wttr.in/{city}?lang=zh"
            
            # 设置请求头
            headers = {
                'User-Agent': 'curl/7.68.0'  # wttr.in 推荐使用 curl 的 User-Agent
            }
            
            # 异步请求
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                lambda: requests.get(url, headers=headers, timeout=10)
            )
            
            if response.status_code != 200:
                logger.error(f"天气API请求失败: {response.status_code}")
                return None
                
            # 获取文本格式的天气数据
            weather_text = response.text
            
            # 创建简化的天气数据对象，主要存储文本内容
            weather_data = WeatherData(
                city=city,
                temperature="",  # 文本格式中包含
                condition="",    # 文本格式中包含
                humidity="",     # 文本格式中包含
                wind="",         # 文本格式中包含
                feels_like="",   # 文本格式中包含
                last_updated=datetime.now(),
                forecast=weather_text  # 将完整的文本存储在 forecast 字段中
            )
            
            return weather_data
            
        except Exception as e:
            logger.error(f"获取天气数据失败: {e}")
            return None
            
            return weather_data
            
        except requests.RequestException as e:
            logger.error(f"网络请求错误: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析错误: {e}")
            return None
        except KeyError as e:
            logger.error(f"数据格式错误: {e}")
            return None
        except Exception as e:
            logger.error(f"获取天气数据失败: {e}")
            return None
    
    def _parse_forecast(self, forecast_data: list) -> list:
        """解析预报数据"""
        forecast = []
        for day_data in forecast_data[:3]:  # 只取前3天
            try:
                date = day_data['date']
                max_temp = day_data['maxtempC']
                min_temp = day_data['mintempC']
                condition = day_data['hourly'][0]['lang_zh'][0]['value'] if 'lang_zh' in day_data['hourly'][0] else day_data['hourly'][0]['weatherDesc'][0]['value']
                
                forecast.append({
                    'date': date,
                    'max_temp': f"{max_temp}°C",
                    'min_temp': f"{min_temp}°C",
                    'condition': condition
                })
            except (KeyError, IndexError) as e:
                logger.warning(f"预报数据解析错误: {e}")
                continue
                
        return forecast
    
    def format_weather_display(self, weather_data: WeatherData, config: Dict[str, Any] = None) -> str:
        """格式化天气显示内容"""
        if not weather_data:
            return "天气信息获取失败"
            
        # 如果有文本格式的天气数据（来自 wttr.in），直接返回
        if weather_data.forecast and isinstance(weather_data.forecast, str):
            return weather_data.forecast
            
        # 兼容旧的 JSON 格式（如果需要的话）
        lines = []
        
        # 标题
        title = config.get('title', '天气信息') if config else '天气信息'
        lines.append(f"🌤️  {title} - {weather_data.city}")
        lines.append("=" * 40)
        lines.append("")
        
        # 当前天气
        lines.append(f"🌡️  温度: {weather_data.temperature}")
        lines.append(f"☁️  天气: {weather_data.condition}")
        
        if config and config.get('show_temperature', True):
            lines.append(f"🤔  体感: {weather_data.feels_like}")
            
        if config and config.get('show_humidity', False):
            lines.append(f"💧  湿度: {weather_data.humidity}")
            
        lines.append(f"💨  风速: {weather_data.wind}")
        lines.append("")
        
        # 预报信息
        if weather_data.forecast and config and config.get('show_forecast', False):
            lines.append("📅 未来预报:")
            lines.append("-" * 20)
            for forecast in weather_data.forecast:
                date_str = forecast['date']
                lines.append(f"{date_str}: {forecast['condition']}")
                lines.append(f"    {forecast['min_temp']} ~ {forecast['max_temp']}")
            lines.append("")
        
        # 更新时间
        update_time = weather_data.last_updated.strftime("%H:%M")
        lines.append(f"🕐 更新时间: {update_time}")
        
        return "\n".join(lines)
    
    def get_cache_status(self) -> Dict[str, Any]:
        """获取缓存状态"""
        status = {}
        for city, last_update in self.last_update.items():
            age = (datetime.now() - last_update).seconds
            status[city] = {
                'last_update': last_update.strftime("%Y-%m-%d %H:%M:%S"),
                'age_seconds': age,
                'is_fresh': age < self.update_interval
            }
        return status
    
    def clear_cache(self):
        """清理缓存"""
        self.cache.clear()
        self.last_update.clear()
        logger.info("天气模块缓存已清理")

# 全局天气模块实例
weather_module = WeatherModule()