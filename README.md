# OKLAB Color Picker plugin for Krita

<img src="1.webp" alt="OKLAB 拾色器插件预览" />

> 专为数字绘画设计的 **OKLAB / OKLCH** 拾色器插件。  
> **OKLAB / OKLCH** color picker dock plugin designed specifically for digital painting in Krita.

- **Author / 作者**：`@画画的小杰` · X: [@JaycoBob\_art](https://x.com/JaycoBob_art)
- **Compatibility / 适用版本**：Krita 6.0+（兼容 Krita 5.x）
- **License / 协议**：[GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html)

### 致谢与算法来源
本插件的 **OKLab / OKLCH** 色彩空间转换矩阵与 **OKHSV** 拾色映射算法，基于 **Björn Ottosson** 公开的研究与实现（以纯 Python 独立实现，无第三方色彩库依赖）：
- [A perceptual color space for image processing (Oklab)](https://bottosson.github.io/posts/oklab/)
- [Two new color spaces for color picking (Okhsv and Okhsl)](https://bottosson.github.io/posts/colorpicker/)

---

## 主要功能

<img src="2.webp" alt="OKLAB拾色器功能说明" />

- **多模式拾色**：支持三角形、正方形、圆形拾色区以及 16 列传统色相调色盘一键切换，切换模式时自动同步当前颜色。
- **配色辅助**：内置单色、互补色、类比色三种配色参考，并在前景色下方提供快捷配色色块（左键临时替换，右键直接应用）。
- **明度 / 色度微调**：滑块实时显示明度与色度百分比，支持鼠标滚轮精细调节；点击百分比可打开对比编辑弹窗，直观查看修改前后的颜色变化。
- **色值复制与输入**：界面实时显示 OKLCH 数值，点击即可复制（`Ctrl+点击` 复制 HEX）；点击右上角 `#` 按钮可打开色值输入窗口直接编辑或粘贴色值。
- **历史色记录**：底部 12 格色彩历史条方便快速回选最近用过的颜色，并附带一键清空按钮。
- **主题适配**：自动适配 Krita 亮/暗界面主题，并跟随 Krita 语言设置自动切换。

### 支持语言（9 种）
| 简体中文 | 繁体中文 | English |
| :---: | :---: | :---: |
| 日本語 | 한국어 | Español |
| Français | Deutsch | Português |

### 安装方法
1. 前往右侧 **Releases** 下载最新版 `kritapykrita_oklab_color_picker.zip`。
2. 打开 Krita → **工具 → 脚本 → 从文件导入 Python 插件** → 选择压缩包。
3. 重启 Krita → **设置 → 配置 Krita → Python 插件管理器** 勾选启用，再次重启后在 **设置 → 面板** 中打开 **OKLAB 拾色器**。

---

### Credits & References
The **OKLab / OKLCH** color space conversion matrices and **OKHSV** color-picking math used in this plugin are implemented in pure Python based on the published work by **Björn Ottosson**:
- [A perceptual color space for image processing (Oklab)](https://bottosson.github.io/posts/oklab/)
- [Two new color spaces for color picking (Okhsv and Okhsl)](https://bottosson.github.io/posts/colorpicker/)

## Key Features

- **Multiple Picker Modes**: Switch freely between triangle, square, and circle picker areas, plus a 16-column traditional-hue palette mode. Your current color stays in sync when switching modes.
- **Color Harmony Tools**: Built-in monochromatic, complementary, and analogous harmony guides with quick circular swatches below FG/BG (left-click to swap temporarily, right-click to apply directly).
- **Precision Lightness & Chroma Sliders**: Live percentage readouts beside each slider with smooth mouse-wheel fine tuning. Click any percentage to open a before/after comparison editor.
- **Easy Color Copy & Input**: Live OKLCH readout with one-click copy (`Ctrl+Click` to copy HEX). Click the `#` button in the corner to enter or paste OKLCH / HEX color codes directly.
- **Color History**: 12-slot history bar for quick access to recent colors, complete with a one-click clear button.
- **Theme Adaptation**: Automatically matches Krita's light or dark theme and switches languages automatically.

### Supported Languages (9)
| Simplified Chinese | Traditional Chinese | English |
| :---: | :---: | :---: |
| Japanese | Korean | Spanish |
| French | German | Portuguese |

### Installation
1. Download the latest `kritapykrita_oklab_color_picker.zip` from **Releases**.
2. In Krita, go to **Tools → Scripts → Import Python Plugin from File** and select the ZIP archive.
3. Restart Krita, enable **OKLAB Color Picker** in **Settings → Configure Krita → Python Plugin Manager**, restart again, and open the docker under **Settings → Dockers**.

---

## License

本插件采用 [GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html) 协议开源。

本插件完全免费分享使用，但请勿打包收费转售此插件，使用本插件创作的任何美术作品、商稿及周边商品均可自由商用。

This plugin is licensed under [GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html).

It is completely free to share and use—please do not repackage and resell this plugin for profit. Any artwork, commissions, or merchandise created using this plugin may be used freely for commercial purposes.
