# TUI Display System - 桌游店显示系统

一个基于Python的TUI（文本用户界面）显示系统，专为桌游店门口的5寸ARM Linux屏幕设计。系统支持天气信息、二维码展示、ANSI动画播放等功能，并可通过配置文件灵活自定义显示内容。

## 🎯 项目特色

- **🌤️ 天气信息**: 自动获取上海天气预报，每30分钟更新
- **📱 二维码展示**: 支持URL二维码生成和ASCII艺术显示
- **🎬 ANSI动画**: 播放彩色ANSI动画文件
- **⚙️ 灵活配置**: 通过YAML配置文件自定义所有显示内容
- **🔄 自动循环**: 支持多内容自动轮播，可配置显示时长
- **💻 ARM优化**: 专为ARM Linux系统优化，适合小屏幕显示

## 📋 系统要求

- Python 3.8+
- ARM Linux系统（推荐）或其他Linux发行版
- 网络连接（用于获取天气信息）
- 终端支持ANSI颜色和Unicode字符

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd Displays
```

### 2. 安装依赖

#### 方法一：使用安装脚本（推荐）
```bash
chmod +x scripts/install.sh
./scripts/install.sh
```

#### 方法二：手动安装
```bash
# 创建虚拟环境（可选）
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip3 install -r requirements.txt
```

### 3. 配置系统

编辑 `config.yaml` 文件，根据需要调整配置：

```yaml
# 全局设置
global:
  loop_interval: 5          # 循环间隔（秒）
  screen_width: 80          # 屏幕宽度
  screen_height: 24         # 屏幕高度
  debug: false              # 调试模式

# 显示内容配置
display_items:
  weather:
    enabled: true           # 启用天气显示
    duration: 10           # 显示时长（秒）
    city: "Shanghai"       # 城市名称
    
  qrcode:
    enabled: true          # 启用二维码显示
    duration: 8            # 显示时长（秒）
    url: "https://example.com"  # 要编码的URL
    title: "扫码关注"      # 标题
    
  animation:
    enabled: true          # 启用动画显示
    duration: 6            # 显示时长（秒）
    file: "examples/sample_animation.ans"  # 动画文件路径
```

### 4. 运行系统

```bash
# 直接运行
python3 run.py

# 或者使用可执行脚本
./run.py
```

## 📁 项目结构

```
Displays/
├── src/                    # 源代码目录
│   ├── __init__.py        # 包初始化文件
│   ├── main.py            # 主应用程序
│   ├── config_manager.py  # 配置管理器
│   ├── weather_module.py  # 天气模块
│   ├── qrcode_module.py   # 二维码模块
│   ├── animation_module.py # 动画模块
│   └── display_engine.py  # 显示引擎
├── examples/              # 示例文件
│   └── sample_animation.ans # 示例ANSI动画
├── scripts/               # 脚本文件
│   └── install.sh         # 安装脚本
├── config.yaml            # 配置文件
├── requirements.txt       # Python依赖
├── run.py                 # 启动脚本
├── setup.py              # 安装脚本
└── README.md             # 项目文档
```

## ⚙️ 配置详解

### 全局配置 (global)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `loop_interval` | int | 5 | 主循环间隔时间（秒） |
| `screen_width` | int | 80 | 屏幕宽度（字符数） |
| `screen_height` | int | 24 | 屏幕高度（行数） |
| `debug` | bool | false | 是否启用调试模式 |

### 天气配置 (weather)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | bool | true | 是否启用天气显示 |
| `duration` | int | 10 | 显示时长（秒） |
| `city` | str | "Shanghai" | 城市名称 |
| `show_forecast` | bool | true | 是否显示预报 |
| `cache_duration` | int | 1800 | 缓存时长（秒） |

### 二维码配置 (qrcode)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | bool | true | 是否启用二维码显示 |
| `duration` | int | 8 | 显示时长（秒） |
| `url` | str | "" | 要编码的URL |
| `title` | str | "" | 显示标题 |
| `description` | str | "" | 描述文字 |
| `size` | str | "medium" | 二维码大小 (small/medium/large) |

### 动画配置 (animation)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `enabled` | bool | true | 是否启用动画显示 |
| `duration` | int | 6 | 显示时长（秒） |
| `file` | str | "" | 动画文件路径 |
| `loop` | bool | true | 是否循环播放 |
| `frame_delay` | float | 0.5 | 帧间延迟（秒） |

### 样式配置 (style)

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `primary_color` | str | "cyan" | 主要颜色 |
| `secondary_color` | str | "yellow" | 次要颜色 |
| `background_color` | str | "black" | 背景颜色 |
| `border_style` | str | "rounded" | 边框样式 |

## 🎨 自定义ANSI动画

### 动画文件格式

ANSI动画文件使用 `.ans` 扩展名，支持以下格式：

1. **单帧动画**: 直接包含ANSI转义序列的文本
2. **多帧动画**: 使用 `---FRAME---` 分隔不同帧

### 示例动画文件

```
[2J[H[31m欢迎来到桌游店！[0m
[32m营业时间: 10:00-22:00[0m

---FRAME---

[2J[H[33m新游戏每周更新！[0m
[34m联系电话: 123-456-7890[0m
```

### ANSI颜色代码

| 代码 | 颜色 | 代码 | 颜色 |
|------|------|------|------|
| `[30m` | 黑色 | `[31m` | 红色 |
| `[32m` | 绿色 | `[33m` | 黄色 |
| `[34m` | 蓝色 | `[35m` | 紫色 |
| `[36m` | 青色 | `[37m` | 白色 |
| `[0m` | 重置 | `[1m` | 加粗 |

## 🔧 高级配置

### 系统服务配置

在ARM Linux系统上，可以将程序配置为系统服务：

1. 运行安装脚本时选择创建systemd服务
2. 或手动创建服务文件：

```bash
sudo cp tui-display.service /etc/systemd/system/
sudo systemctl enable tui-display
sudo systemctl start tui-display
```

### 开机自启动

```bash
# 启用服务
sudo systemctl enable tui-display

# 检查状态
sudo systemctl status tui-display

# 查看日志
sudo journalctl -u tui-display -f
```

## 🐛 故障排除

### 常见问题

1. **配置文件错误**
   ```
   ❌ 配置文件加载失败
   ```
   - 检查 `config.yaml` 语法是否正确
   - 确保所有必需字段都已填写

2. **网络连接问题**
   ```
   ❌ 无法获取天气信息
   ```
   - 检查网络连接
   - 确认可以访问 wttr.in

3. **依赖缺失**
   ```
   ModuleNotFoundError: No module named 'xxx'
   ```
   - 重新安装依赖：`pip3 install -r requirements.txt`

4. **权限问题**
   ```
   Permission denied
   ```
   - 确保脚本有执行权限：`chmod +x run.py`

### 调试模式

在 `config.yaml` 中启用调试模式：

```yaml
global:
  debug: true
```

这将输出详细的日志信息到 `display_app.log` 文件。

## 📝 开发说明

### 添加新的显示模块

1. 在 `src/` 目录创建新模块文件
2. 实现必要的接口方法
3. 在 `display_engine.py` 中注册新模块
4. 更新配置文件模板

### 代码结构

- **配置管理**: `config_manager.py` - 处理YAML配置文件
- **显示引擎**: `display_engine.py` - 核心显示逻辑
- **功能模块**: 各个 `*_module.py` - 具体功能实现
- **主程序**: `main.py` - 应用程序入口

## 📄 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📞 支持

如有问题，请：
1. 查看本文档的故障排除部分
2. 检查项目的 Issue 页面
3. 提交新的 Issue

---

**享受你的桌游店显示系统！** 🎲🎯🏆