# OKLAB Color Picker for Krita

基于感知均匀 **OKLAB / OKLCH** 色彩空间的 Krita 专业拾色器面板插件。  
Perceptually uniform **OKLAB / OKLCH** color picker dock plugin for Krita.

- **Author / 作者**：`@画画的小杰` · X: [@JaycoBob\_art](https://x.com/JaycoBob_art)
- **Compatibility / 适用版本**：Krita 6.0+（兼容 Krita 5.x）
- **License / 协议**：[CC BY-NC-SA 4.0](https://www.google.com/search?q=https%3A%2F%2Fcreativecommons.org%2Flicenses%2Fby-nc-sa%2F4.0%2F)（免费分享，禁止商用 / Free for personal & non-commercial use）

---

## 主要功能

- **多模式拾色区**：支持三角形、正方形、圆形 OKHSL/OKHSV 明度色度区以及 16 列传统色相调色盘模式一键切换。
- **配色辅助与迷你色块**：内置单色、互补色、类比色三种配色指示环；前景色下方提供靠右竖排的圆形配色色块（左键临时交换、右键直接应用）。
- **精确 L / C 滑块与弹窗输入**：滑块实时显示 sRGB 亮度归一化百分比与色度峰值归一化百分比；点击左侧百分比区域可弹出旧/新双色块对比窗口，支持百分比与原始 L/C 数值双向同步输入和鼠标滚轮微调（色度自动锁定当前色域上限）。
- **调色盘模式弹窗**：点击调色盘左侧百分比可弹窗直接调整 `0–100%` 色度（对应 sRGB 最大色度峰值 `0.3214`）。
- **OKLCH / HEX 数值与历史色条**：左下角实时显示 4 位小数 `L`、色度 `C`、色相 `H`（左半区点击复制 OKLCH / `Ctrl+点击` 复制 HEX）；右上角 `#` 按钮打开色值输入弹窗（含 `150ms` 渐隐动画复制按钮）；底部 12 格色彩历史条支持一键清空重置。
- **主题与多语言**：支持亮/暗主题与 9 种界面语言自动切换，内置中英双语 `Manual.html`。

### 安装方法
1. 前往右侧 **Releases** 下载最新版的 `kritapykrita_oklab_color_picker.zip`。
2. 打开 Krita → **工具 → 脚本 → 从文件导入 Python 插件** → 选择压缩包。
3. 重启 Krita → **设置 → 配置 Krita → Python 插件管理器** 勾选启用，再次重启后在 **设置 → 面板** 中打开 **OKLAB 拾色器**。

---

## Key Features

- **Switchable Picker Modes**: Toggle between triangle, square, and circle OKLab/OKHSV value-chroma areas, plus a 16-column traditional-hue painter's palette mode.
- **Color Harmony & Mini Swatches**: Monochromatic, complementary, and analogous ring markers with right-aligned vertical circular swatches below FG/BG (left-click to temporarily swap, right-click to apply directly).
- **Precision L / C Sliders & Popup Editor**: Live normalized lightness and chroma percentages beside the sliders. Click the percentage label to open a side-by-side Old/New comparison dialog with bidirectionally synced percentage and raw L/C inputs plus mouse-wheel nudging (chroma clamped to current gamut limit).
- **Palette Mode Chroma Editor**: Click the percentage readout above the palette chroma bar to adjust `0–100%` chroma (scaled to max sRGB chroma `0.3214`).
- **OKLCH / HEX Readout & Color History**: Live 4-decimal `L`, `C`, `H` readout with click-to-copy OKLCH / `Ctrl+Click` for HEX; `#` button opens a live input dialog with animated copy buttons; 12-slot color history bar with one-click clear.
- **Themes & Localization**: Automatic light/dark theme adaptation, 9 interface languages, and bilingual `Manual.html`.

### Installation
1. Download the latest `kritapykrita_oklab_color_picker.zip` from **Releases**.
2. In Krita, go to **Tools → Scripts → Import Python Plugin from File** and select the ZIP archive.
3. Restart Krita, enable **OKLAB Color Picker** in **Settings → Configure Krita → Python Plugin Manager**, restart again, and open the docker under **Settings → Dockers**.

---

## License

本插件基于 **CC BY-NC-SA 4.0** 协议发布，可免费使用、修改与分享，**禁止任何形式的商业用途**。  
Licensed under [CC BY-NC-SA 4.0](https://www.google.com/search?q=https%3A%2F%2Fcreativecommons.org%2Flicenses%2Fby-nc-sa%2F4.0%2F) — attribution required, free to share and adapt, **non-commercial use only**.
