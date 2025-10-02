# 配置文档 - TUI Display System

本文档详细说明如何通过 `config.yaml` 文件自定义显示内容。

## 📋 配置文件概览

配置文件采用YAML格式，包含以下主要部分：

```yaml
global:           # 全局设置
displays:         # 显示内容配置
styles:           # 样式配置
```

## 🌐 全局配置 (global)

全局配置控制整个系统的基本行为。

```yaml
global:
  cycle_interval: 10        # 循环播放间隔（秒）
  screen_width: 80          # 屏幕宽度（字符数）
  screen_height: 24         # 屏幕高度（行数）
  debug: false              # 调试模式开关
```

### 参数详解

| 参数 | 类型 | 范围 | 默认值 | 说明 |
|------|------|------|--------|------|
| `cycle_interval` | 整数 | 1-60 | 10 | 显示项切换间隔，影响播放节奏 |
| `screen_width` | 整数 | 40-200 | 80 | 显示区域宽度，根据实际屏幕调整 |
| `screen_height` | 整数 | 10-50 | 24 | 显示区域高度，根据实际屏幕调整 |
| `debug` | 布尔 | true/false | false | 启用后会输出详细日志到文件 |

## 📱 显示内容配置 (displays)

这是配置的核心部分，定义了所有可显示的内容类型。

### 🌤️ 天气配置 (weather)

```yaml
displays:
  - type: weather
    enabled: true                    # 是否启用天气显示
    duration: 15                     # 显示持续时间（秒）
    config:
      city: "Shanghai"               # 城市名称
      update_interval: 1800          # 更新间隔（秒，30分钟）
      show_forecast: true            # 是否显示预报
      show_temperature: true         # 是否显示温度
      show_humidity: false           # 是否显示湿度
      title: "今日天气"              # 显示标题
```

#### 支持的城市格式
- 中文城市名：`"上海"`, `"北京"`, `"广州"`
- 英文城市名：`"Shanghai"`, `"Beijing"`, `"New York"`
- 城市代码：`"CHXX0116"` (上海的代码)

### 📱 二维码配置 (qrcode)

```yaml
displays:
  - type: qrcode
    enabled: true                    # 是否启用二维码显示
    duration: 20                     # 显示持续时间（秒）
    config:
      url: "http://192.168.1.100:8000"  # 要编码的URL
      title: "扫码访问"               # 显示标题
      description: "扫描二维码获取更多信息"  # 描述文字
      size: "medium"                 # 二维码大小
```

#### 二维码大小选项
- `small`: 适合较长的URL，显示较小
- `medium`: 平衡大小和可读性（推荐）
- `large`: 最大尺寸，适合短URL

### 🎬 ANSI动画配置 (animation)

```yaml
displays:
  - type: animation
    enabled: true                    # 是否启用动画显示
    duration: 30                     # 显示持续时间（秒）
    config:
      file: "examples/sample_animation.txt"  # 动画文件路径
      loop: true                     # 是否循环播放动画
      speed: 1.0                     # 播放速度倍数
      title: "欢迎使用"              # 显示标题
```

#### 动画文件路径
- 支持相对路径：`"examples/my_animation.txt"`
- 支持绝对路径：`"/home/user/animations/welcome.txt"`
- 文件必须存在且可读
- 使用 `---FRAME---` 分隔符分割动画帧

#### 播放速度设置
- `0.5`: 慢速播放，适合详细展示
- `1.0`: 正常速度（推荐）
- `2.0`: 快速播放，适合简单动画

### 📝 静态文本配置 (text)

```yaml
displays:
  - type: text
    enabled: true                    # 是否启用文本显示
    duration: 10                     # 显示持续时间（秒）
    config:
      content: |                     # 显示内容（支持多行）
        📢 系统公告
        
        系统维护时间: 每周日 02:00-04:00
        技术支持: support@example.com
        
        感谢您的使用！
      title: "重要通知"              # 显示标题
      align: "center"                # 对齐方式
```

#### 对齐方式选项
- `left`: 左对齐
- `center`: 居中对齐
- `right`: 右对齐

## 🎨 样式配置 (styles)

样式配置控制整个界面的视觉效果。

```yaml
styles:
  primary_color: "bright_blue"       # 主要颜色
  secondary_color: "bright_green"    # 次要颜色
  accent_color: "bright_yellow"      # 强调颜色
  text_color: "white"                # 文字颜色
  background_color: "black"          # 背景颜色
  border_style: "solid"              # 边框样式
  title_bold: true                   # 标题是否加粗
  title_underline: false             # 标题是否下划线
```

### 颜色选项

支持以下颜色名称：
- 基础颜色：`black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white`
- 亮色版本：`bright_black`, `bright_red`, `bright_green`, `bright_blue`, `bright_magenta`, `bright_cyan`, `bright_yellow`, `bright_white`

### 边框样式选项
- `solid`: 实线边框
- `rounded`: 圆角边框（推荐）
- `double`: 双线边框
- `none`: 无边框

## 🔄 循环播放配置

系统会根据每个显示项的 `duration` 设置自动循环播放所有启用的内容。

### 循环逻辑
1. 系统按配置顺序显示每个启用的内容
2. 每个内容显示指定的 `duration` 时间
3. 显示完所有内容后，重新开始循环
4. 可以通过 `global.cycle_interval` 调整循环检查频率

### 优化建议
- 总循环时间 = 所有启用项的 `duration` 之和
- 建议单项显示时间：10-30秒
- 总循环时间建议：60-120秒
- 避免单项时间过短（<5秒）或过长（>60秒）

## 📝 配置示例

### 基础配置示例

```yaml
# 适合小屏幕的基础配置
global:
  cycle_interval: 10
  screen_width: 60
  screen_height: 20
  debug: false

displays:
  - type: weather
    enabled: true
    duration: 15
    config:
      city: "Shanghai"
      title: "今日天气"
      
  - type: qrcode
    enabled: true
    duration: 20
    config:
      url: "https://github.com/your-project"
      title: "项目主页"
      
styles:
  primary_color: "bright_green"
  border_style: "rounded"
```

### 完整配置示例

```yaml
# 功能完整的配置示例
global:
  cycle_interval: 10
  screen_width: 80
  screen_height: 24
  debug: false

displays:
  - type: weather
    enabled: true
    duration: 15
    config:
      city: "Shanghai"
      update_interval: 1800
      show_forecast: true
      show_temperature: true
      show_humidity: false
      title: "今日天气"
      
  - type: qrcode
    enabled: true
    duration: 20
    config:
      url: "http://192.168.1.100:8000"
      title: "本地服务"
      description: "访问本地Web服务"
      size: "medium"
      
  - type: animation
    enabled: true
    duration: 30
    config:
      file: "examples/sample_animation.txt"
      loop: true
      speed: 1.0
      title: "系统动画"
      
  - type: text
    enabled: true
    duration: 10
    config:
      content: |
        📊 系统状态监控
        
        CPU使用率: 15%
        内存使用率: 68%
        磁盘空间: 256GB可用
        
        最后更新: 2024-01-15 14:30
      title: "系统信息"
      align: "center"

styles:
  primary_color: "bright_blue"
  secondary_color: "bright_green"
  accent_color: "bright_yellow"
  text_color: "white"
  background_color: "black"
  border_style: "solid"
  title_bold: true
  title_underline: false
```

## 🔧 高级配置技巧

### 1. 条件显示
虽然配置文件不直接支持条件逻辑，但可以通过启用/禁用不同的配置组合来实现：

```yaml
# 白天配置（手动切换）
displays:
  - type: weather
    enabled: true
  - type: qrcode
    enabled: true
  - type: animation
    enabled: false  # 白天不显示动画

# 晚上配置（手动切换）
# displays:
#   - type: weather
#     enabled: false
#   - type: animation
#     enabled: true  # 晚上显示动画
```

### 2. 多语言支持
可以创建不同语言的配置文件：

```bash
config_cn.yaml    # 中文配置
config_en.yaml    # 英文配置
```

启动时指定配置文件：
```bash
python3 run.py config_cn.yaml
```

### 3. 环境特定配置
为不同环境创建配置：

```bash
config_dev.yaml   # 开发环境
config_prod.yaml  # 生产环境
```

### 4. 配置验证
系统会自动验证配置文件的正确性，常见错误：

- **YAML语法错误**: 检查缩进和冒号
- **必需字段缺失**: 确保所有必需字段都有值
- **类型错误**: 确保数值字段使用数字，布尔字段使用true/false
- **文件路径错误**: 确保动画文件路径正确

## 🚨 注意事项

1. **配置文件编码**: 使用UTF-8编码保存配置文件
2. **YAML语法**: 注意缩进必须使用空格，不能使用Tab
3. **文件路径**: 使用正斜杠(/)作为路径分隔符
4. **URL格式**: 二维码URL必须包含协议(http://或https://)
5. **颜色兼容性**: 某些终端可能不支持所有颜色
6. **屏幕尺寸**: 根据实际屏幕调整宽度和高度设置

## 🔄 配置热重载

系统支持配置热重载，修改配置文件后：

1. 保存配置文件
2. 系统会自动检测变化
3. 在下一个循环周期应用新配置

无需重启程序即可看到配置变化的效果。

---

通过合理配置这些参数，你可以创建出完全符合需求的显示效果！