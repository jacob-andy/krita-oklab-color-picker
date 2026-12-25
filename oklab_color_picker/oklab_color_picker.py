# SPDX-License-Identifier: CC-BY-NC-SA-4.0
# OKLAB Color Picker (OKLAB 拾色器)
# Author: @画画的小杰
# License: Free for personal & non-commercial sharing only (免费分享，禁止商用)

import json
import math
import os
import re
import time

try:
    from PyQt6.QtCore import Qt, QSize, QRectF, QLocale, QEvent, QPointF, QTimer, pyqtSignal
    from PyQt6.QtGui import (
        QColor,
        QFont,
        QFontMetrics,
        QImage,
        QLinearGradient,
        QPainter,
        QPainterPath,
        QPalette,
        QPen,
        QPixmap,
    )
    from PyQt6.QtWidgets import (
        QApplication,
        QDialog,
        QFrame,
        QLabel,
        QLineEdit,
        QGridLayout,
        QHBoxLayout,
        QPushButton,
        QSizePolicy,
        QVBoxLayout,
        QWidget,
    )
except ImportError:
    from PyQt5.QtCore import Qt, QSize, QRectF, QLocale, QEvent, QPointF, QTimer, pyqtSignal
    from PyQt5.QtGui import (
        QColor,
        QFont,
        QFontMetrics,
        QImage,
        QLinearGradient,
        QPainter,
        QPainterPath,
        QPalette,
        QPen,
        QPixmap,
    )
    from PyQt5.QtWidgets import (
        QApplication,
        QDialog,
        QFrame,
        QLabel,
        QLineEdit,
        QGridLayout,
        QHBoxLayout,
        QPushButton,
        QSizePolicy,
        QVBoxLayout,
        QWidget,
    )

from krita import DockWidget, ManagedColor
from builtins import Application, i18n


TRANSLATIONS = {'zh_CN': {'title': 'OKLAB 拾色器',
           'shape_triangle': 'OKHSV 动态尖点三角形',
           'shape_square': 'OKHSL Cmax 方形',
           'shape_circle': 'OKHSV 球形',
           'shape_palette': 'OKLAB 色度调色盘 (16×11)',
           'harmony_mono': '单色模式',
           'harmony_comp': '对比色模式',
           'harmony_analogous': '类比色模式',
           'harmony_swatch_tip': '左键：临时切换此配色（保持拾色器原选色）\n右键：直接应用到当前颜色',
           'chroma_tip': 'OKLAB 彩度 (Chroma) 滑块',
           'fg_tip': '前景色（点击切换编辑）',
           'bg_tip': '背景色（点击切换编辑）',
           'swap_tip': '交换前景色与背景色',
           'prev_tip': '之前的颜色（点击恢复，画笔落笔后自动清除）',
           'history_tip': '点击应用历史颜色',
           'alpha_tip': '透明度 (Alpha) 滑块',
           'oklch_input_btn_tip': '输入 OKLCH 颜色值',
           'oklch_input_title': '输入 OKLCH 颜色值',
           'oklch_input_hint': '支持格式: oklch(0.57 0.1768 336.2) 或 oklch(0.57 0.1768 336.2 / 86.85%)',
           'oklch_input_invalid': '格式无效，请输入如 oklch(0.57 0.1768 336.2 / 86.85%)',
           'oklch_ok': '应用',
           'oklch_cancel': '取消',
           'hex_copy': '复制',
           'hex_copied': '✓',
           'hex_input_invalid': 'HEX 格式无效，请输入如 #912b64',
           'copy_tip': '点击复制 OKLCH 标准格式\n按住 Ctrl 点击复制 HEX 颜色代码',
           'copied_oklch': '✓ 已复制 OKLCH',
           'copied_hex': '✓ 已复制 HEX',
           'history_clear_tip': '清空历史色记录',
           'pct_title_L': '输入亮度百分比',
           'pct_title_C': '输入色度百分比',
           'pct_hint_L': '说明：按 sRGB 亮度归一化计算百分比（50% 对应中灰 #808080），右侧显示原始 L 值。可输入 0–100 或滚轮微调（按住 Shift 更精细）。',
           'pct_hint_C': '说明：按 sRGB 最大色度（0.3214）归一化计算百分比，可用上限随色相与明度变化。可输入或滚轮微调（按住 Shift 更精细）。',
           'pct_old': '旧',
           'pct_new': '新'},
 'en': {'title': 'OKLAB Color Picker',
        'shape_triangle': 'OKHSV Variable-Apex Triangle',
        'shape_square': 'OKHSL Cmax Square',
        'shape_circle': 'OKHSV Sphere / Circle',
        'shape_palette': 'OKLAB Chroma Palette (16×11)',
        'harmony_mono': 'Monochromatic Mode',
        'harmony_comp': 'Complementary Mode',
        'harmony_analogous': 'Analogous Mode',
        'harmony_swatch_tip': 'Left-click: temporarily swap color (keeps picker unchanged)\nRight-click: apply directly to current color',
        'chroma_tip': 'OKLAB Chroma Slider',
        'fg_tip': 'Foreground Color (Click to edit)',
        'bg_tip': 'Background Color (Click to edit)',
        'swap_tip': 'Swap Foreground & Background Colors',
        'prev_tip': 'Previous color (click to restore; clears on canvas stroke)',
        'history_tip': 'Click to apply color from history',
        'alpha_tip': 'Opacity (Alpha) Slider',
        'oklch_input_btn_tip': 'Enter OKLCH color value',
        'oklch_input_title': 'Enter OKLCH Color',
        'oklch_input_hint': 'Format: oklch(0.57 0.1768 336.2) or oklch(0.57 0.1768 336.2 / 86.85%)',
        'oklch_input_invalid': 'Invalid format. Example: oklch(0.57 0.1768 336.2 / 86.85%)',
        'oklch_ok': 'Apply',
        'oklch_cancel': 'Cancel',
        'hex_copy': 'Copy',
        'hex_copied': '✓',
        'hex_input_invalid': 'Invalid HEX format. Example: #912b64',
        'copy_tip': 'Click to copy standard OKLCH\nCtrl+Click to copy HEX color',
        'copied_oklch': '✓ Copied OKLCH',
        'copied_hex': '✓ Copied HEX',
        'history_clear_tip': 'Clear color history',
        'pct_title_L': 'Enter Lightness (%)',
        'pct_title_C': 'Enter Chroma (%)',
        'pct_hint_L': 'Note: Lightness % is normalized on the sRGB lightness curve (50% = #808080 mid-gray), with raw L shown on the '
                      'right. Type 0–100 or scroll (Shift: fine step).',
        'pct_hint_C': 'Note: Chroma % is normalized against max sRGB chroma (0.3214); usable limit varies with hue and lightness. Type or '
                      'scroll (Shift: fine step).',
        'pct_old': 'Old',
        'pct_new': 'New'},
 'zh_TW': {'title': 'OKLAB 拾色器',
           'shape_triangle': '三角形顏色明度區',
           'shape_square': '方形顏色明度區',
           'shape_circle': '圓形顏色明度區',
           'shape_palette': 'OKLAB 彩度調色盤 (16×11)',
           'harmony_mono': '單色模式',
           'harmony_comp': '對比色模式',
           'harmony_analogous': '類比色模式',
           'harmony_swatch_tip': '左鍵：暫時切換此配色（保持拾色器原選色）\n右鍵：直接套用到目前顏色',
           'chroma_tip': 'OKLAB 彩度滑桿',
           'fg_tip': '前景色（點擊切換編輯）',
           'bg_tip': '背景色（點擊切換編輯）',
           'swap_tip': '交換前景色與背景色',
           'history_tip': '點擊套用歷史顏色',
           'copy_tip': '點擊複製 OKLCH 標準格式\n按住 Ctrl 點擊複製 HEX 顏色代碼',
           'copied_oklch': '✓ 已複製 OKLCH',
           'copied_hex': '✓ 已複製 HEX',
           'history_clear_tip': '清空歷史色記錄',
           'pct_title_L': '輸入亮度百分比',
           'pct_title_C': '輸入色度百分比',
           'pct_hint_L': '說明：依 sRGB 亮度歸一化計算百分比（50% 對應中灰 #808080），右側顯示原始 L 值。可輸入 0–100 或滾輪微調（按住 Shift 更精細）。',
           'pct_hint_C': '說明：依 sRGB 最大色度（0.3214）歸一化計算百分比，可用上限隨色相與明度變化。可輸入或滾輪微調（按住 Shift 更精細）。',
           'pct_old': '舊',
           'pct_new': '新'},
 'ja': {'title': 'OKLAB カラーピッカー',
        'shape_triangle': '三角形（明度・彩度エリア）',
        'shape_square': '正方形（明度・彩度エリア）',
        'shape_circle': '円形（明度・彩度エリア）',
        'shape_palette': 'OKLAB 彩度パレット (16×11)',
        'chroma_tip': 'OKLAB 彩度スライダー',
        'fg_tip': '描画色（クリックで編集）',
        'bg_tip': '背景色（クリックで編集）',
        'swap_tip': '描画色と背景色を入れ替え',
        'history_tip': 'クリックで履歴の色を適用',
        'history_clear_tip': '色履歴をクリア',
        'pct_title_L': '明度パーセント入力',
        'pct_title_C': '彩度パーセント入力',
        'pct_hint_L': '説明：sRGB 明度基準で正規化した％表示（50%＝#808080）。右側に元の L 値を表示します。0〜100 入力やホイールで微調整（Shift で精密）。',
        'pct_hint_C': '説明：sRGB 最大彩度（0.3214）で正規化した％表示。上限は色相と明度により変化します。入力やホイールで微調整（Shift で精密）。',
        'pct_old': '前',
        'pct_new': '新'},
 'ko': {'title': 'OKLAB 컬러 피커',
        'shape_triangle': '삼각형 명도/채도 영역',
        'shape_square': '사각형 명도/채도 영역',
        'shape_circle': '원형 명도/채도 영역',
        'shape_palette': 'OKLAB 채도 팔레트 (16×11)',
        'chroma_tip': 'OKLAB 채도 슬라이더',
        'fg_tip': '전경색 (클릭하여 편집)',
        'bg_tip': '배경색 (클릭하여 편집)',
        'swap_tip': '전경색 / 배경색 바꾸기',
        'history_tip': '클릭하여 기록 색상 적용',
        'history_clear_tip': '색상 기록 지우기',
        'pct_title_L': '명도 백분율 입력',
        'pct_title_C': '채도 백분율 입력',
        'pct_hint_L': '설명: sRGB 명도 기준으로 정규화된 % 표시(50% = #808080). 오른쪽에 원본 L 값이 표시됩니다. 0–100 입력 또는 휠 조절(Shift 정밀).',
        'pct_hint_C': '설명: sRGB 최대 채도(0.3214)로 정규화된 % 표시. 상한은 색상과 명도에 따라 달라집니다. 입력 또는 휠 조절(Shift 정밀).',
        'pct_old': '이전',
        'pct_new': '새'},
 'es': {'title': 'Selector OKLAB',
        'shape_triangle': 'Área triangular',
        'shape_square': 'Área cuadrada',
        'shape_circle': 'Área circular',
        'shape_palette': 'Paleta OKLAB (16×11)',
        'chroma_tip': 'Control de croma OKLAB',
        'fg_tip': 'Color frontal (clic para editar)',
        'bg_tip': 'Color de fondo (clic para editar)',
        'swap_tip': 'Intercambiar frontal y fondo',
        'history_tip': 'Clic para aplicar color del historial',
        'history_clear_tip': 'Borrar historial de colores',
        'pct_title_L': 'Introducir luminosidad (%)',
        'pct_title_C': 'Introducir croma (%)',
        'pct_hint_L': 'Nota: El % se normaliza según la luminosidad sRGB (50% = gris #808080), con el valor L original a la derecha. '
                      'Escribe 0–100 o usa la rueda (Shift: fino).',
        'pct_hint_C': 'Nota: El % de croma se normaliza al máximo sRGB (0.3214); el límite varía con tono y luminosidad. Escribe o usa la '
                      'rueda (Shift: fino).',
        'pct_old': 'Ant',
        'pct_new': 'Nue'},
 'fr': {'title': 'Sélecteur OKLAB',
        'shape_triangle': 'Zone triangulaire',
        'shape_square': 'Zone carrée',
        'shape_circle': 'Zone circulaire',
        'shape_palette': 'Palette OKLAB (16×11)',
        'chroma_tip': 'Curseur de chroma OKLAB',
        'fg_tip': 'Couleur de premier plan (cliquer)',
        'bg_tip': "Couleur d'arrière-plan (cliquer)",
        'swap_tip': 'Inverser premier/arrière-plan',
        'history_tip': 'Cliquer pour appliquer la couleur',
        'history_clear_tip': "Effacer l'historique des couleurs",
        'pct_title_L': 'Saisir la luminosité (%)',
        'pct_title_C': 'Saisir la chroma (%)',
        'pct_hint_L': 'Note : Le % est normalisé selon la luminosité sRGB (50 % = #808080), avec la valeur L brute à droite. Saisie 0–100 '
                      'ou molette (Shift : fin).',
        'pct_hint_C': 'Note : La chroma % est normalisée au max sRGB (0.3214) ; la limite varie selon teinte et luminosité. Saisie ou '
                      'molette (Shift : fin).',
        'pct_old': 'Anc',
        'pct_new': 'Nouv'},
 'de': {'title': 'OKLAB-Farbwähler',
        'shape_triangle': 'Dreieck-Farbbereich',
        'shape_square': 'Quadrat-Farbbereich',
        'shape_circle': 'Kreis-Farbbereich',
        'shape_palette': 'OKLAB-Palette (16×11)',
        'chroma_tip': 'OKLAB-Chroma-Regler',
        'fg_tip': 'Vordergrundfarbe (zum Bearbeiten klicken)',
        'bg_tip': 'Hintergrundfarbe (zum Bearbeiten klicken)',
        'swap_tip': 'Vorder- und Hintergrundfarbe tauschen',
        'history_tip': 'Klicken, um Verlaufsfarbe anzuwenden',
        'history_clear_tip': 'Farbverlauf löschen',
        'pct_title_L': 'Helligkeit eingeben (%)',
        'pct_title_C': 'Chroma eingeben (%)',
        'pct_hint_L': 'Hinweis: Helligkeit % ist auf die sRGB-Helligkeit normiert (50 % = #808080), rechts steht der Rohwert L. 0–100 '
                      'eingeben oder Mausrad (Shift: fein).',
        'pct_hint_C': 'Hinweis: Chroma % ist auf das sRGB-Maximum (0.3214) normiert; Limit je nach Farbton/Helligkeit. Eingabe oder '
                      'Mausrad (Shift: fein).',
        'pct_old': 'Alt',
        'pct_new': 'Neu'},
 'pt': {'title': 'Seletor OKLAB',
        'shape_triangle': 'Área triangular',
        'shape_square': 'Área quadrada',
        'shape_circle': 'Área circular',
        'fg_tip': 'Cor de primeiro plano (clique para editar)',
        'bg_tip': 'Cor de fundo (clique para editar)',
        'swap_tip': 'Trocar frente e fundo',
        'history_tip': 'Clique para aplicar cor do histórico',
        'history_clear_tip': 'Limpar histórico de cores',
        'pct_title_L': 'Inserir luminosidade (%)',
        'pct_title_C': 'Inserir croma (%)',
        'pct_hint_L': 'Nota: A luminosidade % é normalizada pela curva sRGB (50% = #808080), com o valor L bruto à direita. Digite 0–100 '
                      'ou use a roda (Shift: fino).',
        'pct_hint_C': 'Nota: A croma % é normalizada pelo máximo sRGB (0.3214); limite varia com matiz e luminosidade. Digite ou use a '
                      'roda (Shift: fino).',
        'pct_old': 'Ant',
        'pct_new': 'Nov'}}


_CACHED_LANG = None


def _detect_lang():
    global _CACHED_LANG
    if _CACHED_LANG is not None:
        return _CACHED_LANG
    _CACHED_LANG = _detect_lang_uncached()
    return _CACHED_LANG


def _detect_lang_uncached():
    try:
        probe = i18n("File")
        if probe == "文件":
            return "zh_CN"
        if probe in ("檔案", "文件 "):
            return "zh_TW"
        if probe == "ファイル":
            return "ja"
        if probe == "파일":
            return "ko"
        if probe == "Archivo":
            return "es"
        if probe == "Fichier":
            return "fr"
        if probe == "Datei":
            return "de"
        if probe == "Arquivo":
            return "pt"
    except Exception:
        pass
    env_lang = (os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LANG") or "").lower()
    loc_name = QLocale().name().lower()
    for code in (env_lang, loc_name):
        if not code:
            continue
        if "zh_tw" in code or "zh_hk" in code or "hant" in code:
            return "zh_TW"
        if "zh" in code:
            return "zh_CN"
        if "ja" in code:
            return "ja"
        if "ko" in code:
            return "ko"
        if "es" in code:
            return "es"
        if "fr" in code:
            return "fr"
        if "de" in code:
            return "de"
        if "pt" in code:
            return "pt"
    return "en"


def _tr(key):
    lang = _detect_lang()
    tbl = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    return tbl.get(key, TRANSLATIONS["en"].get(key, key))


# ---------------------------------------------------------------------------
# Exact OKLAB / OKLCH <-> sRGB Conversions (Björn Ottosson)
# ---------------------------------------------------------------------------

def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    if c <= 0.0:
        return 0.0
    if c >= 1.0:
        return 1.0
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


def _cbrt(x):
    if x >= 0.0:
        return x ** (1.0 / 3.0)
    return -((-x) ** (1.0 / 3.0))


def srgb_to_oklab(r, g, b):
    lr = _srgb_to_linear(r)
    lg = _srgb_to_linear(g)
    lb = _srgb_to_linear(b)

    l = 0.4122214708 * lr + 0.5363325363 * lg + 0.0514459929 * lb
    m = 0.2119034982 * lr + 0.6806995451 * lg + 0.1073969566 * lb
    s = 0.0883024619 * lr + 0.2817188376 * lg + 0.6299787005 * lb

    l_ = _cbrt(l)
    m_ = _cbrt(m)
    s_ = _cbrt(s)

    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    b_ok = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, a, b_ok


def oklab_to_linear_rgb(L, a, b_ok):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b_ok
    m_ = L - 0.1055613458 * a - 0.0638541728 * b_ok
    s_ = L - 0.0894841775 * a - 1.2914855480 * b_ok

    l = l_ * l_ * l_
    m = m_ * m_ * m_
    s = s_ * s_ * s_

    r = +4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return r, g, b


def _in_srgb_gamut(L, a, b_ok):
    r, g, b = oklab_to_linear_rgb(L, a, b_ok)
    return (-1e-5 <= r <= 1.00001) and (-1e-5 <= g <= 1.00001) and (-1e-5 <= b <= 1.00001)


def max_chroma_at_L(L, cos_h, sin_h):
    if L <= 0.0 or L >= 1.0:
        return 0.0
    lo, hi = 0.0, 0.33
    for _ in range(12):
        mid = 0.5 * (lo + hi)
        if _in_srgb_gamut(L, mid * cos_h, mid * sin_h):
            lo = mid
        else:
            hi = mid
    return lo


def find_cusp_oklab(hue_rad):
    """Find (L_cusp, C_cusp) of maximum sRGB chroma for a given OKLCH hue angle."""
    cos_h = math.cos(hue_rad)
    sin_h = math.sin(hue_rad)
    best_L = 0.65
    best_C = 0.0
    for i in range(1, 32):
        L = i / 32.0
        C = max_chroma_at_L(L, cos_h, sin_h)
        if C > best_C:
            best_C = C
            best_L = L
    # Refine around best_L
    lo_L = max(0.02, best_L - 1.0 / 32.0)
    hi_L = min(0.98, best_L + 1.0 / 32.0)
    for _ in range(8):
        m1 = lo_L + (hi_L - lo_L) / 3.0
        m2 = hi_L - (hi_L - lo_L) / 3.0
        c1 = max_chroma_at_L(m1, cos_h, sin_h)
        c2 = max_chroma_at_L(m2, cos_h, sin_h)
        if c1 < c2:
            lo_L = m1
            if c2 > best_C:
                best_C, best_L = c2, m2
        else:
            hi_L = m2
            if c1 > best_C:
                best_C, best_L = c1, m1
    return best_L, best_C


def _srgb_v_to_L(v):
    """Map UI lightness/value v in [0, 1] via standard sRGB tone curve to OKLab L in [0, 1]."""
    v = max(0.0, min(1.0, float(v)))
    return _cbrt(_srgb_to_linear(v))


def _L_to_srgb_v(L):
    """Inverse: map OKLab L in [0, 1] back to UI sRGB tone-curve position v in [0, 1]."""
    L = max(0.0, min(1.0, float(L)))
    return max(0.0, min(1.0, _linear_to_srgb(L * L * L)))


def okhsv_to_lc(s, v, L_cusp, C_cusp, cos_h=1.0, sin_h=0.0):
    """Exact Björn Ottosson OKHSV (s, v) -> OKLAB (L, C) with scale_L gamut normalization."""
    if v <= 0.0:
        return 0.0, 0.0
    S_cusp = C_cusp / max(1e-6, L_cusp)
    T_cusp = C_cusp / max(1e-6, 1.0 - L_cusp)
    S_0 = 0.5
    k = 1.0 - S_0 / S_cusp
    denom = S_0 + T_cusp - T_cusp * k * s
    if abs(denom) < 1e-6:
        denom = 1e-6
    L_v = 1.0 - s * S_0 / denom
    C_v = s * T_cusp * S_0 / denom
    v_ok = _srgb_v_to_L(v)
    L = v_ok * L_v
    C = v_ok * C_v

    L_vt = L_v
    C_vt = C_v

    rs, gs, bs = oklab_to_linear_rgb(L_vt, C_vt * cos_h, C_vt * sin_h)
    max_rgb = max(rs, gs, bs)
    scale_L = _cbrt(1.0 / max_rgb) if max_rgb > 1e-6 else 1.0
    L *= scale_L
    C *= scale_L
    return max(0.0, min(1.0, L)), max(0.0, C)


def lc_to_okhsv(L, C, L_cusp, C_cusp, cos_h=1.0, sin_h=0.0):
    """Exact inverse OKLAB (L, C) -> OKHSV (s, v) matching scale_L normalization."""
    if L <= 1e-6:
        return 0.0, 0.0
    S_cusp = C_cusp / max(1e-6, L_cusp)
    T_cusp = C_cusp / max(1e-6, 1.0 - L_cusp)
    S_0 = 0.5
    k = 1.0 - S_0 / S_cusp

    # Solve s from C / L = C_v / L_v (invariant to scale_L)
    if C <= 1e-6:
        return 0.0, _L_to_srgb_v(L)
    ratio = C / max(1e-6, L)
    num = ratio * (S_0 + T_cusp)
    den = T_cusp * S_0 + ratio * (T_cusp * k + S_0)
    s = max(0.0, min(1.0, num / den)) if abs(den) > 1e-6 else 0.0
    denom_v = S_0 + T_cusp - T_cusp * k * s
    if abs(denom_v) < 1e-6:
        denom_v = 1e-6
    L_v = 1.0 - s * S_0 / denom_v
    C_v = s * T_cusp * S_0 / denom_v
    L_vt = L_v
    C_vt = C_v
    rs, gs, bs = oklab_to_linear_rgb(L_vt, C_vt * cos_h, C_vt * sin_h)
    max_rgb = max(rs, gs, bs)
    scale_L = _cbrt(1.0 / max_rgb) if max_rgb > 1e-6 else 1.0
    L_unscaled = L / max(1e-6, scale_L)
    v_ok = max(0.0, min(1.0, L_unscaled / L_v)) if L_v > 1e-6 else 0.0
    v = _L_to_srgb_v(v_ok)
    return s, v


def _disk_to_square(dx, dy):
    """Exact inverse elliptical grid mapping: unit disk (dx^2+dy^2<=1) -> [-1, 1]^2."""
    r2 = dx * dx + dy * dy
    if r2 > 1.0:
        inv_r = 1.0 / math.sqrt(r2)
        dx *= inv_r
        dy *= inv_r
    u2 = dx * dx
    v2 = dy * dy
    k = 2.0 * math.sqrt(2.0)
    sx = 0.5 * (math.sqrt(max(0.0, 2.0 + u2 - v2 + dx * k)) - math.sqrt(max(0.0, 2.0 + u2 - v2 - dx * k)))
    sy = 0.5 * (math.sqrt(max(0.0, 2.0 - u2 + v2 + dy * k)) - math.sqrt(max(0.0, 2.0 - u2 + v2 - dy * k)))
    return max(-1.0, min(1.0, sx)), max(-1.0, min(1.0, sy))


def _square_to_disk(sx, sy):
    """Exact elliptical grid mapping: [-1, 1]^2 -> unit disk."""
    sx = max(-1.0, min(1.0, sx))
    sy = max(-1.0, min(1.0, sy))
    return sx * math.sqrt(max(0.0, 1.0 - 0.5 * sy * sy)), sy * math.sqrt(max(0.0, 1.0 - 0.5 * sx * sx))


def oklch_to_qcolor(L, C, hue_rad):
    a = C * math.cos(hue_rad)
    b_ok = C * math.sin(hue_rad)
    if C > 1e-6 and not _in_srgb_gamut(L, a, b_ok):
        mc = max_chroma_at_L(L, math.cos(hue_rad), math.sin(hue_rad))
        a = mc * math.cos(hue_rad)
        b_ok = mc * math.sin(hue_rad)
    lr, lg, lb = oklab_to_linear_rgb(L, a, b_ok)
    r = int(round(_linear_to_srgb(lr) * 255.0))
    g = int(round(_linear_to_srgb(lg) * 255.0))
    b = int(round(_linear_to_srgb(lb) * 255.0))
    return QColor(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def qcolor_to_oklch(col):
    L, a, b_ok = srgb_to_oklab(col.redF(), col.greenF(), col.blueF())
    C = math.hypot(a, b_ok)
    h = math.atan2(b_ok, a) if C > 1e-5 else None
    if h is not None and h < 0.0:
        h += 2.0 * math.pi
    return max(0.0, min(1.0, L)), C, h


# ---------------------------------------------------------------------------
# Top-Left Shape Selector Pill (Triangle / Square / Circle)
# ---------------------------------------------------------------------------

class _ShapeIconBtn(QPushButton):
    def __init__(self, shape_id, tooltip, parent=None):
        super(_ShapeIconBtn, self).__init__(parent)
        self.shape_id = shape_id
        self._is_dark = True
        self._hovered = False
        self.setCheckable(True)
        self.setFixedSize(22, 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tooltip)
        self.setFlat(True)
        self.setStyleSheet("QPushButton { background: transparent; border: none; }")

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super(_ShapeIconBtn, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super(_ShapeIconBtn, self).leaveEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)

        if self.isChecked():
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#3b7dd8"))
            p.drawRoundedRect(r, 5.5, 5.5)
            fg = QColor("#ffffff")
        elif self._hovered:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(255, 255, 255, 34) if self._is_dark else QColor(0, 0, 0, 24))
            p.drawRoundedRect(r, 5.5, 5.5)
            fg = QColor("#f0f0f0") if self._is_dark else QColor("#1e1e1e")
        else:
            fg = QColor("#b9b9b9") if self._is_dark else QColor("#565656")

        pen = QPen(fg, 1.65)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        cx, cy = r.center().x(), r.center().y()
        if self.shape_id == "triangle":
            tri = QPainterPath()
            tri.moveTo(cx + 5.2, cy)
            tri.lineTo(cx - 4.2, cy - 5.0)
            tri.lineTo(cx - 4.2, cy + 5.0)
            tri.closeSubpath()
            p.drawPath(tri)
        elif self.shape_id == "square":
            p.drawRoundedRect(QRectF(cx - 4.4, cy - 4.4, 8.8, 8.8), 1.4, 1.4)
        elif self.shape_id == "circle":
            p.drawEllipse(QPointF(cx, cy), 4.7, 4.7)
        else:
            # Unified 3x2 rounded-rect wireframe grid matching user's 调色盘.svg
            grid_pen = QPen(fg, 1.35)
            grid_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            grid_pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(grid_pen)
            box = QRectF(cx - 5.8, cy - 4.0, 11.6, 8.0)
            p.drawRoundedRect(box, 2.1, 2.1)
            p.drawLine(QPointF(box.left(), cy), QPointF(box.right(), cy))
            p.drawLine(QPointF(cx - 1.9, box.top()), QPointF(cx - 1.9, box.bottom()))
            p.drawLine(QPointF(cx + 1.9, box.top()), QPointF(cx + 1.9, box.bottom()))
        p.end()


class ShapeSwitcherPill(QFrame):
    shapeChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super(ShapeSwitcherPill, self).__init__(parent)
        self._is_dark = True
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(1)

        self._btns = {}
        for sid, tip_key in (("triangle", "shape_triangle"), ("square", "shape_square"), ("circle", "shape_circle"), ("palette", "shape_palette")):
            b = _ShapeIconBtn(sid, _tr(tip_key), self)
            b.clicked.connect(lambda _=False, s=sid: self._select(s))
            lay.addWidget(b)
            self._btns[sid] = b
        self.set_shape("triangle")
        self.adjustSize()

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        for b in self._btns.values():
            b.set_dark(self._is_dark)
        self.update()

    def set_shape(self, shape_id):
        if shape_id not in self._btns:
            shape_id = "triangle"
        for sid, b in self._btns.items():
            b.blockSignals(True)
            b.setChecked(sid == shape_id)
            b.blockSignals(False)

    def _select(self, shape_id):
        self.set_shape(shape_id)
        self.shapeChanged.emit(shape_id)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        r = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        bg = QColor(44, 44, 44, 215) if self._is_dark else QColor(246, 246, 246, 225)
        bd = QColor(255, 255, 255, 32) if self._is_dark else QColor(0, 0, 0, 32)
        p.setBrush(bg)
        p.setPen(QPen(bd, 1.0))
        p.drawRoundedRect(r, 8.0, 8.0)
        p.end()


class _HarmonyIconBtn(QPushButton):
    def __init__(self, harmony_id, tip, parent=None):
        super(_HarmonyIconBtn, self).__init__(parent)
        self.harmony_id = harmony_id
        self._is_dark = True
        self.setCheckable(True)
        self.setFixedSize(22, 22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(tip)

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        r = QRectF(self.rect()).adjusted(1.0, 1.0, -1.0, -1.0)
        if self.isChecked():
            bg = QColor(255, 255, 255, 44) if self._is_dark else QColor(0, 0, 0, 28)
            p.setBrush(bg)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(r, 5.0, 5.0)
            fg = QColor("#f2f2f2") if self._is_dark else QColor("#202020")
        elif self.underMouse():
            bg = QColor(255, 255, 255, 22) if self._is_dark else QColor(0, 0, 0, 14)
            p.setBrush(bg)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(r, 5.0, 5.0)
            fg = QColor("#e0e0e0") if self._is_dark else QColor("#353535")
        else:
            fg = QColor("#b9b9b9") if self._is_dark else QColor("#565656")

        pen = QPen(fg, 1.35)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)

        cx, cy = r.center().x(), r.center().y()
        rad = 5.6
        ring_r = QRectF(cx - rad, cy - rad, rad * 2.0, rad * 2.0)
        p.drawEllipse(ring_r)
        p.setBrush(fg)
        p.setPen(Qt.PenStyle.NoPen)
        if self.harmony_id == "mono":
            p.drawPie(ring_r, 72 * 16, 36 * 16)
        elif self.harmony_id == "comp":
            p.drawPie(ring_r, 72 * 16, 36 * 16)
            p.drawPie(ring_r, 252 * 16, 36 * 16)
        else:  # analogous
            for start_deg in (41, 79, 117):
                p.drawPie(ring_r, start_deg * 16, 22 * 16)
        p.end()


class HarmonySwitcherPill(QFrame):
    harmonyChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super(HarmonySwitcherPill, self).__init__(parent)
        self._is_dark = True
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(2, 2, 2, 2)
        lay.setSpacing(1)

        self._btns = {}
        for hid, tip_key in (("mono", "harmony_mono"), ("comp", "harmony_comp"), ("analogous", "harmony_analogous")):
            b = _HarmonyIconBtn(hid, _tr(tip_key), self)
            b.clicked.connect(lambda _=False, h=hid: self._select(h))
            lay.addWidget(b)
            self._btns[hid] = b
        self.set_harmony("mono")
        self.adjustSize()

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        for b in self._btns.values():
            b.set_dark(self._is_dark)
        self.update()

    def set_harmony(self, harmony_id):
        if harmony_id not in self._btns:
            harmony_id = "mono"
        for hid, b in self._btns.items():
            b.blockSignals(True)
            b.setChecked(hid == harmony_id)
            b.blockSignals(False)

    def _select(self, harmony_id):
        self.set_harmony(harmony_id)
        self.harmonyChanged.emit(harmony_id)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        r = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        bg = QColor(44, 44, 44, 215) if self._is_dark else QColor(246, 246, 246, 225)
        bd = QColor(255, 255, 255, 32) if self._is_dark else QColor(0, 0, 0, 32)
        p.setBrush(bg)
        p.setPen(QPen(bd, 1.0))
        p.drawRoundedRect(r, 8.0, 8.0)
        p.end()


# ---------------------------------------------------------------------------
# Top-Right FG / BG Rounded-Rectangle Control
# ---------------------------------------------------------------------------

class FgBgControl(QWidget):
    """Overlapping rounded-rectangle FG/BG swatches with temporary previous-color comparison swatch and OKLCH input button."""

    targetChanged = pyqtSignal(str)
    swapRequested = pyqtSignal()
    prevClicked = pyqtSignal(QColor)
    oklchInputRequested = pyqtSignal()

    def __init__(self, parent=None):
        super(FgBgControl, self).__init__(parent)
        self._fg = QColor("#ff5533")
        self._bg = QColor("#ffffff")
        self._prev = None
        self._active = "fg"
        self._is_dark = True
        self._hover_input = False
        self.setFixedSize(72, 46)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self._update_tooltip()

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_colors(self, fg_col, bg_col):
        self._fg = QColor(fg_col)
        self._bg = QColor(bg_col)
        self.update()

    def set_prev_color(self, col):
        self._prev = QColor(col) if (col is not None and QColor(col).isValid()) else None
        self.update()

    def _update_tooltip(self):
        self.setToolTip(_tr("fg_tip") if self._active == "fg" else _tr("bg_tip"))

    def _prev_rect(self):
        return QRectF(3.0, 3.0, 24.0, 25.0)

    def _fg_rect(self):
        return QRectF(29.0, 3.0, 25.0, 25.0)

    def _bg_rect(self):
        return QRectF(44.0, 18.0, 25.0, 25.0)

    def _swap_rect(self):
        return QRectF(57.0, 2.0, 13.0, 13.0)

    def _input_rect(self):
        return QRectF(28.0, 29.5, 14.0, 14.0)

    def mouseMoveEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        hov = self._input_rect().contains(pos)
        if hov != self._hover_input:
            self._hover_input = hov
            self.update()
        if hov:
            self.setToolTip(_tr("oklch_input_btn_tip"))
        elif self._swap_rect().contains(pos):
            self.setToolTip(_tr("swap_tip"))
        elif self._prev is not None and self._prev_rect().contains(pos):
            self.setToolTip(_tr("prev_tip"))
        elif self._fg_rect().contains(pos):
            self.setToolTip(_tr("fg_tip"))
        elif self._bg_rect().contains(pos):
            self.setToolTip(_tr("bg_tip"))
        else:
            self._update_tooltip()
        super(FgBgControl, self).mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hover_input:
            self._hover_input = False
            self.update()
        super(FgBgControl, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            if self._input_rect().contains(pos):
                self.oklchInputRequested.emit()
                event.accept()
                return
            if self._prev is not None and self._prev_rect().contains(pos):
                self.prevClicked.emit(QColor(self._prev))
                event.accept()
                return
            if self._swap_rect().contains(pos):
                self.swapRequested.emit()
                event.accept()
                return
            if self._fg_rect().contains(pos):
                if self._active != "fg":
                    self._active = "fg"
                    self._update_tooltip()
                    self.update()
                    self.targetChanged.emit("fg")
                event.accept()
                return
            if self._bg_rect().contains(pos):
                if self._active != "bg":
                    self._active = "bg"
                    self._update_tooltip()
                    self.update()
                    self.targetChanged.emit("bg")
                event.accept()
                return
        super(FgBgControl, self).mousePressEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        if self._prev is not None and self._prev.isValid():
            pr = self._prev_rect()
            p.save()
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(self._prev)
            p.drawRoundedRect(pr, 6.0, 6.0)
            bd_p = QColor(255, 255, 255, 85) if self._is_dark else QColor(0, 0, 0, 75)
            p.setPen(QPen(bd_p, 1.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(pr, 6.0, 6.0)
            p.restore()

        fg_r = self._fg_rect()
        bg_r = self._bg_rect()

        def _draw_swatch(rect, col, is_act):
            p.save()
            if col.alpha() < 255:
                clip = QPainterPath()
                clip.addRoundedRect(rect, 6.5, 6.5)
                p.save()
                p.setClipPath(clip)
                cs = 5.0
                c1 = QColor(180, 180, 180) if self._is_dark else QColor(215, 215, 215)
                c2 = QColor(115, 115, 115) if self._is_dark else QColor(175, 175, 175)
                y0 = rect.top()
                row = 0
                while y0 < rect.bottom():
                    x0 = rect.left()
                    col_i = 0
                    while x0 < rect.right():
                        p.fillRect(QRectF(x0, y0, cs, cs), c1 if (row + col_i) % 2 == 0 else c2)
                        x0 += cs
                        col_i += 1
                    y0 += cs
                    row += 1
                p.restore()
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(col)
            p.drawRoundedRect(rect, 6.5, 6.5)
            if is_act:
                p.setPen(QPen(QColor("#3b7dd8"), 2.2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(rect.adjusted(0.4, 0.4, -0.4, -0.4), 6.5, 6.5)
            else:
                bd = QColor(255, 255, 255, 70) if self._is_dark else QColor(0, 0, 0, 65)
                p.setPen(QPen(bd, 1.2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(rect, 6.5, 6.5)
            p.restore()

        # Draw inactive behind active
        if self._active == "fg":
            _draw_swatch(bg_r, self._bg, False)
            _draw_swatch(fg_r, self._fg, True)
        else:
            _draw_swatch(fg_r, self._fg, False)
            _draw_swatch(bg_r, self._bg, True)

        # Tiny crisp swap icon in top-right corner
        sr = self._swap_rect()
        ic_col = QColor("#d1d1d1") if self._is_dark else QColor("#454545")
        pen = QPen(ic_col, 1.4)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.drawLine(QPointF(sr.left() + 2.2, sr.bottom() - 2.2), QPointF(sr.right() - 2.2, sr.top() + 2.2))
        p.drawPolyline([
            QPointF(sr.right() - 5.6, sr.top() + 2.2),
            QPointF(sr.right() - 2.2, sr.top() + 2.2),
            QPointF(sr.right() - 2.2, sr.top() + 5.6),
        ])
        p.drawPolyline([
            QPointF(sr.left() + 2.2, sr.bottom() - 5.6),
            QPointF(sr.left() + 2.2, sr.bottom() - 2.2),
            QPointF(sr.left() + 5.6, sr.bottom() - 2.2),
        ])

        # Circular OKLCH input button below FG & left of BG
        ir = self._input_rect()
        p.save()
        if self._hover_input:
            fill_c = QColor(255, 255, 255, 42) if self._is_dark else QColor(0, 0, 0, 26)
            bd_c = QColor("#5da2ff") if self._is_dark else QColor("#3b7dd8")
        else:
            fill_c = QColor(255, 255, 255, 22) if self._is_dark else QColor(0, 0, 0, 14)
            bd_c = QColor(255, 255, 255, 78) if self._is_dark else QColor(0, 0, 0, 72)
        p.setPen(QPen(bd_c, 1.15))
        p.setBrush(fill_c)
        p.drawEllipse(ir)
        f_in = QFont(self.font())
        f_in.setPointSize(6)
        f_in.setBold(True)
        p.setFont(f_in)
        p.setPen(QColor("#e2e2e2") if self._is_dark else QColor("#2f2f2f"))
        p.drawText(ir.adjusted(0.0, -0.5, 0.0, -0.5), Qt.AlignmentFlag.AlignCenter, "#")
        p.restore()
        p.end()


class HarmonySwatchesWidget(QWidget):
    """Two small circular harmony swatches below FG/BG (left-click: temp swap, right-click: apply directly)."""

    swatchClicked = pyqtSignal(int, QColor)
    swatchApplied = pyqtSignal(int, QColor)

    def __init__(self, parent=None):
        super(HarmonySwatchesWidget, self).__init__(parent)
        self._colors = []
        self._active_idx = -1
        self._hover_idx = -1
        self._is_dark = True
        self.setFixedSize(24, 47)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setToolTip(_tr("harmony_swatch_tip"))

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_colors(self, colors):
        self._colors = [QColor(c) for c in (colors or [])[:2]]
        if self._active_idx >= len(self._colors):
            self._active_idx = -1
        self.update()

    def set_active_idx(self, idx):
        self._active_idx = int(idx)
        self.update()

    def _swatch_rects(self):
        n = len(self._colors)
        if n <= 0:
            return []
        sz = 20.0
        gap = 3.0
        rects = []
        rx = float(self.width()) - sz - 2.0
        y = 2.0
        for _ in range(n):
            rects.append(QRectF(rx, y, sz, sz))
            y += sz + gap
        return rects

    def _hit_idx(self, pos):
        for i, r in enumerate(self._swatch_rects()):
            c = r.center()
            if math.hypot(pos.x() - c.x(), pos.y() - c.y()) <= r.width() * 0.5 + 1.5:
                return i
        return -1

    def mouseMoveEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        hov = self._hit_idx(pos)
        if hov != self._hover_idx:
            self._hover_idx = hov
            self.update()
        super(HarmonySwatchesWidget, self).mouseMoveEvent(event)

    def leaveEvent(self, event):
        if self._hover_idx != -1:
            self._hover_idx = -1
            self.update()
        super(HarmonySwatchesWidget, self).leaveEvent(event)

    def mousePressEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        idx = self._hit_idx(pos)
        if 0 <= idx < len(self._colors):
            if event.button() == Qt.MouseButton.LeftButton:
                self.swatchClicked.emit(idx, QColor(self._colors[idx]))
                event.accept()
                return
            elif event.button() == Qt.MouseButton.RightButton:
                self.swatchApplied.emit(idx, QColor(self._colors[idx]))
                event.accept()
                return
        super(HarmonySwatchesWidget, self).mousePressEvent(event)

    def paintEvent(self, event):
        if not self._colors:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        for i, (r, col) in enumerate(zip(self._swatch_rects(), self._colors)):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(col)
            p.drawEllipse(r)
            if i == self._active_idx:
                p.setPen(QPen(QColor("#3b7dd8"), 1.8))
            elif i == self._hover_idx:
                p.setPen(QPen(QColor("#ffffff") if self._is_dark else QColor("#222222"), 1.3))
            else:
                bd = QColor(255, 255, 255, 78) if self._is_dark else QColor(0, 0, 0, 72)
                p.setPen(QPen(bd, 1.1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(r)
        p.end()


# ---------------------------------------------------------------------------
# Bottom 12-Square Rounded-Rectangle Color History Bar
# ---------------------------------------------------------------------------

class ColorHistoryBar(QWidget):
    """Rounded-rectangle bar divided into 12 square color cells."""

    colorSelected = pyqtSignal(QColor)
    historyCleared = pyqtSignal()

    def __init__(self, parent=None):
        super(ColorHistoryBar, self).__init__(parent)
        self._colors = [QColor("#000000") for _ in range(12)]
        self._filled = 0
        self._is_dark = True
        self._hovered_idx = -1
        self._hover_reset = False
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(_tr("history_tip"))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(25)

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_history(self, hex_list):
        self._colors = []
        for hx in hex_list[:12]:
            c = QColor(hx)
            if c.isValid():
                self._colors.append(c)
        self._filled = len(self._colors)
        while len(self._colors) < 12:
            self._colors.append(QColor("#2c2c2c") if self._is_dark else QColor("#e0e0e0"))
        self.update()

    def get_history_hex(self):
        return [self._colors[i].name() for i in range(self._filled)]

    def push_color(self, col):
        c = QColor(col)
        if not c.isValid():
            return
        hx = c.name().lower()
        existing = [self._colors[i].name().lower() for i in range(self._filled)]
        if existing and existing[0] == hx:
            return
        new_list = [hx] + [x for x in existing if x != hx]
        self.set_history(new_list[:12])

    def _layout_rects(self):
        gap = 5.0
        # 12 square cells + gap + 1 square reset button
        cell = max(13.0, min(23.0, (float(self.width()) - gap - 4.0) / 13.0))
        bar_w = cell * 12.0
        total_w = bar_w + gap + cell
        x0 = (float(self.width()) - total_w) * 0.5
        y0 = (float(self.height()) - cell) * 0.5
        bar_r = QRectF(x0, y0, bar_w, cell)
        rst_r = QRectF(x0 + bar_w + gap, y0, cell, cell)
        return bar_r, rst_r, cell

    def _bar_rect(self):
        bar_r, _, cell = self._layout_rects()
        return bar_r, cell

    def resizeEvent(self, event):
        super(ColorHistoryBar, self).resizeEvent(event)
        _, cell = self._bar_rect()
        target_h = max(19, int(round(cell + 5)))
        if self.height() != target_h:
            self.setFixedHeight(target_h)

    def mouseMoveEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        bar_r, rst_r, cell = self._layout_rects()
        idx = -1
        hov_r = rst_r.contains(pos)
        if bar_r.contains(pos):
            idx = max(0, min(11, int((pos.x() - bar_r.left()) / cell)))
        if idx != self._hovered_idx or hov_r != self._hover_reset:
            self._hovered_idx = idx
            self._hover_reset = hov_r
            self.setToolTip(_tr("history_clear_tip") if hov_r else _tr("history_tip"))
            self.update()
        super(ColorHistoryBar, self).mouseMoveEvent(event)

    def leaveEvent(self, event):
        self._hovered_idx = -1
        self._hover_reset = False
        self.update()
        super(ColorHistoryBar, self).leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            bar_r, rst_r, cell = self._layout_rects()
            if rst_r.contains(pos):
                self.set_history([])
                self.historyCleared.emit()
                event.accept()
                return
            if bar_r.contains(pos):
                idx = max(0, min(11, int((pos.x() - bar_r.left()) / cell)))
                if idx < self._filled:
                    self.colorSelected.emit(QColor(self._colors[idx]))
                event.accept()
                return
        super(ColorHistoryBar, self).mousePressEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        bar_r, cell = self._bar_rect()

        clip = QPainterPath()
        clip.addRoundedRect(bar_r, 6.0, 6.0)
        p.save()
        p.setClipPath(clip)

        empty_col = QColor("#2a2a2a") if self._is_dark else QColor("#dedede")
        for i in range(12):
            cr = QRectF(bar_r.left() + i * cell, bar_r.top(), cell, cell)
            col = self._colors[i] if i < self._filled else empty_col
            p.fillRect(cr, col)

        # Subtle cell dividers
        div_col = QColor(0, 0, 0, 55) if self._is_dark else QColor(0, 0, 0, 35)
        p.setPen(QPen(div_col, 1.0))
        for i in range(1, 12):
            lx = bar_r.left() + i * cell
            p.drawLine(QPointF(lx, bar_r.top()), QPointF(lx, bar_r.bottom()))

        p.restore()

        # Outer rounded-rectangle border
        bd_col = QColor("#4e4e4e") if self._is_dark else QColor("#b9b9b9")
        p.setPen(QPen(bd_col, 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(bar_r, 6.0, 6.0)

        # Hovered cell highlight
        if 0 <= self._hovered_idx < self._filled:
            hr = QRectF(bar_r.left() + self._hovered_idx * cell, bar_r.top(), cell, cell).adjusted(0.8, 0.8, -0.8, -0.8)
            p.setPen(QPen(QColor("#ffffff"), 1.6))
            p.drawRoundedRect(hr, 2.0, 2.0)

        # Right-side reset/clear history button
        _, rst_r, _ = self._layout_rects()
        if self._hover_reset:
            r_bg = QColor(90, 90, 94, 230) if self._is_dark else QColor(228, 228, 232, 240)
            r_bd = QColor("#8a8a8e") if self._is_dark else QColor("#9a9a9e")
            ic_c = QColor("#ffffff") if self._is_dark else QColor("#222222")
        else:
            r_bg = QColor(48, 48, 52, 210) if self._is_dark else QColor(242, 242, 245, 230)
            r_bd = QColor("#4e4e4e") if self._is_dark else QColor("#b9b9b9")
            ic_c = QColor("#c9c9c9") if self._is_dark else QColor("#454545")
        p.setBrush(r_bg)
        p.setPen(QPen(r_bd, 1.1))
        p.drawRoundedRect(rst_r, 5.0, 5.0)
        cx, cy = rst_r.center().x(), rst_r.center().y()
        rr = max(3.2, rst_r.width() * 0.25)
        pen = QPen(ic_c, 1.35)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(QRectF(cx - rr, cy - rr, rr * 2.0, rr * 2.0), 40 * 16, 285 * 16)
        p.drawPolyline([
            QPointF(cx + rr * 0.92, cy - rr * 1.05),
            QPointF(cx + rr * 0.92, cy - rr * 0.15),
            QPointF(cx + rr * 0.05, cy - rr * 0.15),
        ])

        p.end()


# ---------------------------------------------------------------------------
# Main OKLAB Wheel + Triangle / Square / Circle Canvas
# ---------------------------------------------------------------------------

class OklabWheelWidget(QWidget):
    colorChanged = pyqtSignal(QColor)
    colorCommitted = pyqtSignal(QColor)

    RING_TEX_SIZE = 256
    INNER_TEX_SIZE = 96

    def __init__(self, parent=None):
        super(OklabWheelWidget, self).__init__(parent)
        self._hue = 0.45  # radians [0, 2pi)
        self._L = 0.68
        self._C = 0.14
        self._alpha = 1.0
        self._shape = "triangle"  # "triangle", "square", "circle"
        self._harmony = "mono"  # "mono", "comp", "analogous"
        self._is_dark = True

        self._ring_img = QImage()
        self._inner_img = QImage()
        self._inner_key = None
        self._cusp_cache_hue = None
        self._cusp_L = 0.65
        self._cusp_C = 0.15
        self._max_c_lut = []

        self._drag_mode = None  # "ring" or "inner"
        self._target_ring_ang = self._hue
        self._hue_last_t = time.monotonic()
        self._hue_timer = QTimer(self)
        self._hue_timer.setTimerType(getattr(Qt, "TimerType", Qt).PreciseTimer)
        self._hue_timer.setInterval(8)
        self._hue_timer.timeout.connect(self._on_hue_wheel_tick)
        self._hue_commit_timer = QTimer(self)
        self._hue_commit_timer.setSingleShot(True)
        self._hue_commit_timer.setInterval(350)
        self._hue_commit_timer.timeout.connect(lambda: self.colorCommitted.emit(self.current_qcolor()))
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(110, 110)

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_shape(self, shape_id):
        if shape_id in ("triangle", "square", "circle") and shape_id != self._shape:
            self._shape = shape_id
            self._inner_key = None
            self.update()

    def set_harmony(self, harmony_id):
        if harmony_id in ("mono", "comp", "analogous") and harmony_id != self._harmony:
            self._harmony = harmony_id
            self.update()

    def secondary_hues(self):
        ring_ang = self._hue % (2.0 * math.pi)
        if self._harmony == "comp":
            return [(ring_ang + math.pi) % (2.0 * math.pi)]
        if self._harmony == "analogous":
            return [
                (ring_ang - math.pi / 6.0) % (2.0 * math.pi),
                (ring_ang + math.pi / 6.0) % (2.0 * math.pi),
            ]
        return []

    def current_qcolor(self):
        col = oklch_to_qcolor(self._L, self._C, self._hue)
        col.setAlphaF(max(0.0, min(1.0, self._alpha)))
        return col

    def set_qcolor(self, col):
        L, C, h = qcolor_to_oklch(col)
        self._L = L
        self._C = C
        if h is not None:
            self._hue = h
        qc = QColor(col)
        if qc.isValid():
            self._alpha = max(0.0, min(1.0, qc.alphaF()))
        self._ensure_cusp()
        self.update()

    def _wheel_geom(self):
        top_pad = 8.0
        bot_pad = 6.0
        avail_w = max(120.0, float(self.width()) - 16.0)
        avail_h = max(120.0, float(self.height()) - top_pad - bot_pad)
        side = min(avail_w, avail_h)
        cx = float(self.width()) * 0.5
        cy = top_pad + avail_h * 0.5
        r_outer = side * 0.5
        ring_w = max(13.0, min(19.0, side * 0.072 + 2.0))
        r_inner = r_outer - ring_w
        return cx, cy, r_outer, r_inner

    def _ensure_cusp(self):
        if self._cusp_cache_hue is None or abs(self._cusp_cache_hue - self._hue) > 1e-4:
            self._cusp_cache_hue = self._hue
            self._cusp_L, self._cusp_C = find_cusp_oklab(self._hue)
            cos_h = math.cos(self._hue)
            sin_h = math.sin(self._hue)
            self._max_c_lut = [max_chroma_at_L(i / 48.0, cos_h, sin_h) for i in range(49)]

    def _lut_max_c(self, L):
        self._ensure_cusp()
        L = max(0.0, min(1.0, L))
        f = L * 48.0
        i0 = min(47, int(f))
        t = f - i0
        return self._max_c_lut[i0] * (1.0 - t) + self._max_c_lut[i0 + 1] * t

    def max_chroma_for_shape(self, L):
        self._ensure_cusp()
        L = max(0.0, min(1.0, float(L)))
        mc = max_chroma_at_L(L, math.cos(self._hue), math.sin(self._hue))
        if self._shape == "triangle":
            l_r = _L_to_srgb_v(L)
            l_cusp_r = _L_to_srgb_v(self._cusp_L)
            if l_r >= l_cusp_r:
                wp_max = (1.0 - l_r) / max(1e-6, 1.0 - l_cusp_r)
            else:
                wp_max = l_r / max(1e-6, l_cusp_r)
            return max(0.0, min(mc, wp_max * self._cusp_C))
        return mc

    def _ensure_ring_image(self):
        if not self._ring_img.isNull():
            return
        # Precompute perceptually uniform OKLAB hue ring at constant L = 0.72
        sz = self.RING_TEX_SIZE
        cx = cy = sz * 0.5
        ring_L = 0.76
        lut_rgb = []
        for deg in range(360):
            h = math.radians(deg)
            cos_h = math.cos(h)
            sin_h = math.sin(h)
            mc = max_chroma_at_L(ring_L, cos_h, sin_h)
            c_ring = min(0.122, mc)
            lr, lg, lb = oklab_to_linear_rgb(ring_L, c_ring * cos_h, c_ring * sin_h)
            r = max(0, min(255, int(round(_linear_to_srgb(lr) * 255.0))))
            g = max(0, min(255, int(round(_linear_to_srgb(lg) * 255.0))))
            b = max(0, min(255, int(round(_linear_to_srgb(lb) * 255.0))))
            lut_rgb.append((r, g, b))

        buf = bytearray(sz * sz * 4)
        inv_2pi = 360.0 / (2.0 * math.pi)
        for py in range(sz):
            dy = py + 0.5 - cy
            row_off = py * sz * 4
            for px in range(sz):
                dx = px + 0.5 - cx
                if abs(dx) < 8.0 and abs(dy) < 8.0:
                    continue
                ang = math.atan2(-dy, dx)
                if ang < 0.0:
                    ang += 2.0 * math.pi
                deg = int(ang * inv_2pi) % 360
                r, g, b = lut_rgb[deg]
                idx = row_off + px * 4
                buf[idx] = r
                buf[idx + 1] = g
                buf[idx + 2] = b
                buf[idx + 3] = 255
        self._ring_img = QImage(bytes(buf), sz, sz, sz * 4, QImage.Format.Format_RGBA8888).copy()

    def _tri_vertices(self, cx, cy, r_inner):
        self._ensure_cusp()
        rad = max(20.0, r_inner - 5.0)
        p_white = QPointF(cx - rad * 0.5, cy - rad * 0.8660254)
        p_black = QPointF(cx - rad * 0.5, cy + rad * 0.8660254)
        l_cusp_r = _L_to_srgb_v(self._cusp_L)
        py_pure = p_white.y() * l_cusp_r + p_black.y() * (1.0 - l_cusp_r)
        dy = py_pure - cy
        px_pure = cx + math.sqrt(max(16.0, rad * rad - dy * dy))
        p_pure = QPointF(px_pure, py_pure)
        return p_pure, p_white, p_black

    def _ensure_inner_image(self):
        hue_q = round(self._hue, 3)
        key = (self._shape, hue_q)
        if key == self._inner_key and not self._inner_img.isNull():
            return
        self._inner_key = key
        self._ensure_cusp()

        sz = self.INNER_TEX_SIZE
        cx = cy = sz * 0.5
        cos_h = math.cos(self._hue)
        sin_h = math.sin(self._hue)
        L_cusp = self._cusp_L
        C_cusp = self._cusp_C
        buf = bytearray(sz * sz * 4)

        if self._shape == "triangle":
            rad = sz * 0.5
            bx, by = cx - rad * 0.5, cy - rad * 0.8660254
            kx, ky = cx - rad * 0.5, cy + rad * 0.8660254
            l_cusp_r = _L_to_srgb_v(L_cusp)
            ay = by * l_cusp_r + ky * (1.0 - l_cusp_r)
            dy_t = ay - cy
            ax = cx + math.sqrt(max(4.0, rad * rad - dy_t * dy_t))
            denom = (by - ky) * (ax - kx) + (kx - bx) * (ay - ky)
            if abs(denom) < 1e-6:
                denom = 1.0
            for py in range(sz):
                y = py + 0.5
                row_off = py * sz * 4
                for px in range(sz):
                    x = px + 0.5
                    wp = ((by - ky) * (x - kx) + (kx - bx) * (y - ky)) / denom
                    ww = ((ky - ay) * (x - kx) + (ax - kx) * (y - ky)) / denom
                    wk = 1.0 - wp - ww
                    wp = 0.0 if wp < 0.0 else wp
                    ww = 0.0 if ww < 0.0 else ww
                    wk = 0.0 if wk < 0.0 else wk
                    s_w = wp + ww + wk
                    if s_w > 0.0:
                        wp /= s_w
                        ww /= s_w
                    L = _srgb_v_to_L(ww + wp * l_cusp_r)
                    C = min(wp * C_cusp, self._lut_max_c(L))
                    lr, lg, lb = oklab_to_linear_rgb(L, C * cos_h, C * sin_h)
                    idx = row_off + px * 4
                    buf[idx] = max(0, min(255, int(_linear_to_srgb(lr) * 255.0 + 0.5)))
                    buf[idx + 1] = max(0, min(255, int(_linear_to_srgb(lg) * 255.0 + 0.5)))
                    buf[idx + 2] = max(0, min(255, int(_linear_to_srgb(lb) * 255.0 + 0.5)))
                    buf[idx + 3] = 255

        elif self._shape == "square":
            # Vertical = sRGB tone-curve lightness -> OKLab L, horizontal = s * C_max(L, h)
            inv = 1.0 / max(1.0, float(sz - 1))
            for py in range(sz):
                L = _srgb_v_to_L(1.0 - py * inv)
                mc = self._lut_max_c(L)
                row_off = py * sz * 4
                for px in range(sz):
                    s = px * inv
                    C = s * mc
                    lr, lg, lb = oklab_to_linear_rgb(L, C * cos_h, C * sin_h)
                    idx = row_off + px * 4
                    buf[idx] = max(0, min(255, int(_linear_to_srgb(lr) * 255.0 + 0.5)))
                    buf[idx + 1] = max(0, min(255, int(_linear_to_srgb(lg) * 255.0 + 0.5)))
                    buf[idx + 2] = max(0, min(255, int(_linear_to_srgb(lb) * 255.0 + 0.5)))
                    buf[idx + 3] = 255

        else:  # circle -> OKHSV square warped onto unit circle via elliptical grid mapping
            rad = sz * 0.5
            for py in range(sz):
                ndy = (py + 0.5 - cy) / rad
                row_off = py * sz * 4
                for px in range(sz):
                    ndx = (px + 0.5 - cx) / rad
                    sx, sy = _disk_to_square(ndx, ndy)
                    u = (sx + 1.0) * 0.5
                    v = (1.0 - sy) * 0.5
                    L, C = okhsv_to_lc(u, v, L_cusp, C_cusp, cos_h, sin_h)
                    lr, lg, lb = oklab_to_linear_rgb(L, C * cos_h, C * sin_h)
                    idx = row_off + px * 4
                    buf[idx] = max(0, min(255, int(_linear_to_srgb(lr) * 255.0 + 0.5)))
                    buf[idx + 1] = max(0, min(255, int(_linear_to_srgb(lg) * 255.0 + 0.5)))
                    buf[idx + 2] = max(0, min(255, int(_linear_to_srgb(lb) * 255.0 + 0.5)))
                    buf[idx + 3] = 255

        self._inner_img = QImage(bytes(buf), sz, sz, sz * 4, QImage.Format.Format_RGBA8888).copy()

    def _update_hue_from_pos(self, pos):
        cx, cy, _, _ = self._wheel_geom()
        dx = pos.x() - cx
        dy = pos.y() - cy
        if abs(dx) < 1e-4 and abs(dy) < 1e-4:
            return
        ang = math.atan2(-dy, dx)
        if ang < 0.0:
            ang += 2.0 * math.pi
        self._hue = ang % (2.0 * math.pi)
        self._ensure_cusp()
        mc = self._lut_max_c(self._L)
        if self._C > mc:
            self._C = mc
        self.update()
        self.colorChanged.emit(self.current_qcolor())

    def _update_inner_from_pos(self, pos):
        cx, cy, _, r_inner = self._wheel_geom()
        self._ensure_cusp()
        if self._shape == "triangle":
            p_pure, p_white, p_black = self._tri_vertices(cx, cy, r_inner)
            ax, ay = p_pure.x(), p_pure.y()
            bx, by = p_white.x(), p_white.y()
            kx, ky = p_black.x(), p_black.y()
            denom = (by - ky) * (ax - kx) + (kx - bx) * (ay - ky)
            if abs(denom) < 1e-6:
                return
            wp = ((by - ky) * (pos.x() - kx) + (kx - bx) * (pos.y() - ky)) / denom
            ww = ((ky - ay) * (pos.x() - kx) + (ax - kx) * (pos.y() - ky)) / denom
            wk = 1.0 - wp - ww
            wp = max(0.0, wp)
            ww = max(0.0, ww)
            wk = max(0.0, wk)
            s_w = wp + ww + wk
            if s_w > 0.0:
                wp /= s_w
                ww /= s_w
            self._L = _srgb_v_to_L(ww + wp * _L_to_srgb_v(self._cusp_L))
            self._C = max(0.0, min(self._lut_max_c(self._L), wp * self._cusp_C))
        elif self._shape == "square":
            half = max(14.0, (r_inner - 6.0) * 0.70710678)
            x0 = cx - half
            y0 = cy - half
            span = max(1.0, half * 2.0)
            s = max(0.0, min(1.0, (pos.x() - x0) / span))
            L = _srgb_v_to_L(1.0 - (pos.y() - y0) / span)
            self._L = L
            self._C = s * self._lut_max_c(L)
        else:  # circle
            rad = max(16.0, r_inner - 6.0)
            ndx = (pos.x() - cx) / rad
            ndy = (pos.y() - cy) / rad
            sx, sy = _disk_to_square(ndx, ndy)
            u = (sx + 1.0) * 0.5
            v = (1.0 - sy) * 0.5
            cos_h = math.cos(self._hue)
            sin_h = math.sin(self._hue)
            L, C = okhsv_to_lc(u, v, self._cusp_L, self._cusp_C, cos_h, sin_h)
            self._L = L
            self._C = C

        self.update()
        self.colorChanged.emit(self.current_qcolor())

    def _cursor_inner_pos(self, cx, cy, r_inner):
        self._ensure_cusp()
        if self._shape == "triangle":
            p_pure, p_white, p_black = self._tri_vertices(cx, cy, r_inner)
            wp = max(0.0, min(1.0, self._C / self._cusp_C)) if self._cusp_C > 1e-5 else 0.0
            ww = max(0.0, min(1.0 - wp, _L_to_srgb_v(self._L) - wp * _L_to_srgb_v(self._cusp_L)))
            wk = max(0.0, 1.0 - wp - ww)
            return QPointF(
                wp * p_pure.x() + ww * p_white.x() + wk * p_black.x(),
                wp * p_pure.y() + ww * p_white.y() + wk * p_black.y(),
            )
        elif self._shape == "square":
            half = max(14.0, (r_inner - 6.0) * 0.70710678)
            l_r = _L_to_srgb_v(self._L)
            mc = self._lut_max_c(self._L)
            s = max(0.0, min(1.0, self._C / mc)) if mc > 1e-5 else 0.0
            return QPointF((cx - half) + s * (half * 2.0), (cy - half) + (1.0 - l_r) * (half * 2.0))
        else:
            rad = max(16.0, r_inner - 6.0)
            u, v = lc_to_okhsv(self._L, self._C, self._cusp_L, self._cusp_C, math.cos(self._hue), math.sin(self._hue))
            sx = u * 2.0 - 1.0
            sy = 1.0 - v * 2.0
            ndx, ndy = _square_to_disk(sx, sy)
            return QPointF(cx + ndx * rad, cy + ndy * rad)

    def is_on_ring_or_marker(self, pos):
        cx, cy, r_outer, r_inner = self._wheel_geom()
        dist = math.hypot(pos.x() - cx, pos.y() - cy)
        if r_inner - 2.0 <= dist <= r_outer + 5.0:
            return True
        sec_angs = self.secondary_hues()
        if sec_angs:
            r_mid = 0.5 * (r_outer + r_inner)
            for s_ang in sec_angs:
                sx = cx + r_mid * math.cos(s_ang)
                sy = cy - r_mid * math.sin(s_ang)
                if math.hypot(pos.x() - sx, pos.y() - sy) <= 9.5:
                    return True
        return False

    def press_at(self, pos):
        cx, cy, r_outer, r_inner = self._wheel_geom()
        dist = math.hypot(pos.x() - cx, pos.y() - cy)
        if r_inner - 2.0 <= dist <= r_outer + 5.0:
            snapped = False
            sec_angs = self.secondary_hues()
            if sec_angs:
                r_mid = 0.5 * (r_outer + r_inner)
                for s_ang in sec_angs:
                    sx = cx + r_mid * math.cos(s_ang)
                    sy = cy - r_mid * math.sin(s_ang)
                    if math.hypot(pos.x() - sx, pos.y() - sy) <= 9.5:
                        self._hue = s_ang
                        self._ensure_cusp()
                        mc = self._lut_max_c(self._L)
                        if self._C > mc:
                            self._C = mc
                        self._snap_press_pos = pos
                        self._drag_mode = "ring_snap"
                        self.update()
                        self.colorChanged.emit(self.current_qcolor())
                        snapped = True
                        break
            if not snapped:
                self._drag_mode = "ring"
                self._update_hue_from_pos(pos)
            return True
        elif dist < r_inner:
            self._drag_mode = "inner"
            self._update_inner_from_pos(pos)
            return True
        return False

    def move_at(self, pos):
        if not self._drag_mode:
            return False
        if self._drag_mode == "ring_snap":
            sp = getattr(self, "_snap_press_pos", None)
            if sp is not None and math.hypot(pos.x() - sp.x(), pos.y() - sp.y()) <= 3.5:
                return True
            self._drag_mode = "ring"
            self._update_hue_from_pos(pos)
        elif self._drag_mode == "ring":
            self._update_hue_from_pos(pos)
        else:
            self._update_inner_from_pos(pos)
        return True

    def release_at(self):
        if self._drag_mode:
            self._drag_mode = None
            self.colorCommitted.emit(self.current_qcolor())
            return True
        return False

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            if self.press_at(pos):
                event.accept()
                return
        super(OklabWheelWidget, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_mode:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            if self.move_at(pos):
                event.accept()
                return
        super(OklabWheelWidget, self).mouseMoveEvent(event)

    def _on_hue_wheel_tick(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self._hue_last_t))
        self._hue_last_t = now
        alpha = 1.0 - math.exp(-16.0 * dt)
        cur_ang = self._hue % (2.0 * math.pi)
        # Shortest angular difference
        diff = ((self._target_ring_ang - cur_ang + math.pi) % (2.0 * math.pi)) - math.pi
        if abs(diff) > 0.0004:
            next_ang = (cur_ang + diff * alpha) % (2.0 * math.pi)
        else:
            next_ang = self._target_ring_ang % (2.0 * math.pi)
            self._hue_timer.stop()
        self._hue = next_ang % (2.0 * math.pi)
        self._ensure_cusp()
        mc = self._lut_max_c(self._L)
        if self._C > mc:
            self._C = mc
        self.update()
        self.colorChanged.emit(self.current_qcolor())

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            if not self._hue_timer.isActive():
                self._target_ring_ang = self._hue % (2.0 * math.pi)
            steps = delta / 120.0
            # ~0.1 deg precision per wheel notch
            is_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            deg_step = 0.1 if is_shift else 0.5
            self._target_ring_ang += math.radians(deg_step * steps)
            if not self._hue_timer.isActive():
                self._hue_last_t = time.monotonic()
                self._hue_timer.start()
            self._hue_commit_timer.start()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._drag_mode:
            self._drag_mode = None
            self.colorCommitted.emit(self.current_qcolor())
            event.accept()
            return
        super(OklabWheelWidget, self).mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        cx, cy, r_outer, r_inner = self._wheel_geom()
        self._ensure_ring_image()
        self._ensure_inner_image()

        # Vector-clipped anti-aliased hue ring (zero pixel recompute on resize)
        if not self._ring_img.isNull():
            ring_clip = QPainterPath()
            ring_clip.addEllipse(QPointF(cx, cy), r_outer, r_outer)
            inner_hole = QPainterPath()
            inner_hole.addEllipse(QPointF(cx, cy), r_inner, r_inner)
            ring_clip = ring_clip.subtracted(inner_hole)
            p.save()
            p.setClipPath(ring_clip)
            ring_rect = QRectF(cx - r_outer, cy - r_outer, r_outer * 2.0, r_outer * 2.0)
            p.drawImage(ring_rect, self._ring_img)
            p.restore()

        # Vector-clipped anti-aliased inner value/chroma region
        if not self._inner_img.isNull():
            p.save()
            if self._shape == "triangle":
                p_pure, p_white, p_black = self._tri_vertices(cx, cy, r_inner)
                rad = max(20.0, r_inner - 5.0)
                tri_path = QPainterPath()
                tri_path.moveTo(p_pure)
                tri_path.lineTo(p_white)
                tri_path.lineTo(p_black)
                tri_path.closeSubpath()
                p.setClipPath(tri_path)
                dst_rect = QRectF(cx - rad, cy - rad, rad * 2.0, rad * 2.0)
                p.drawImage(dst_rect, self._inner_img)
            elif self._shape == "square":
                half = max(14.0, (r_inner - 6.0) * 0.70710678)
                sq_path = QPainterPath()
                sq_rect = QRectF(cx - half, cy - half, half * 2.0, half * 2.0)
                sq_path.addRect(sq_rect)
                p.setClipPath(sq_path)
                p.drawImage(sq_rect, self._inner_img)
            else:
                rad = max(16.0, r_inner - 6.0)
                cir_path = QPainterPath()
                cir_path.addEllipse(QPointF(cx, cy), rad, rad)
                p.setClipPath(cir_path)
                dst_rect = QRectF(cx - rad, cy - rad, rad * 2.0, rad * 2.0)
                p.drawImage(dst_rect, self._inner_img)

            p.restore()

        # Dual-ring cursor on hue ring (translucent white fill = selected)
        r_mid = 0.5 * (r_outer + r_inner)
        ring_ang = self._hue % (2.0 * math.pi)
        hx = cx + r_mid * math.cos(ring_ang)
        hy = cy - r_mid * math.sin(ring_ang)
        p.setBrush(QColor(255, 255, 255, 130))
        p.setPen(QPen(QColor(0, 0, 0, 170), 3.0))
        p.drawEllipse(QPointF(hx, hy), 6.0, 6.0)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor("#ffffff"), 1.6))
        p.drawEllipse(QPointF(hx, hy), 6.0, 6.0)

        # Secondary harmony markers on hue ring (same size, hollow = unselected)
        sec_angs = self.secondary_hues()
        p.setBrush(Qt.BrushStyle.NoBrush)
        for s_ang in sec_angs:
            sx = cx + r_mid * math.cos(s_ang)
            sy = cy - r_mid * math.sin(s_ang)
            pt = QPointF(sx, sy)
            p.setPen(QPen(QColor(0, 0, 0, 170), 3.0))
            p.drawEllipse(pt, 6.0, 6.0)
            p.setPen(QPen(QColor("#ffffff"), 1.6))
            p.drawEllipse(pt, 6.0, 6.0)

        # Dual-ring cursor inside value/chroma area (always hollow)
        ip = self._cursor_inner_pos(cx, cy, r_inner)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(0, 0, 0, 180), 3.2))
        p.drawEllipse(ip, 5.5, 5.5)
        p.setPen(QPen(QColor("#ffffff"), 1.8))
        p.drawEllipse(ip, 5.5, 5.5)

        p.end()


# ---------------------------------------------------------------------------
# 16x11 OKLAB Chroma-Cutoff Painter's Palette Mode
# ---------------------------------------------------------------------------

class OklabPaletteWidget(QWidget):
    """Left vertical sRGB-Chroma (0..100%) slider + Right 16-hue x 13-lightness (Gamma 2.2) swatch grid with sRGB gamut cutoff."""

    colorChanged = pyqtSignal(QColor)
    colorCommitted = pyqtSignal(QColor)

    COLS = 16
    ROWS = 13
    MAX_CHROMA = 1.00

    def __init__(self, parent=None):
        super(OklabPaletteWidget, self).__init__(parent)
        self._chroma = 0.50
        self._is_dark = True
        self._hovered_cell = None  # (r, c)
        self._selected_cell = None  # (r, c)
        self._dragging_slider = False
        self._target_chroma = self._chroma
        self._pal_last_t = time.monotonic()
        self._pal_timer = QTimer(self)
        self._pal_timer.setTimerType(getattr(Qt, "TimerType", Qt).PreciseTimer)
        self._pal_timer.setInterval(8)
        self._pal_timer.timeout.connect(self._on_pal_smooth_tick)
        self.setMouseTracking(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(110, 110)

        # 13 lightness levels from very bright (0.96) to very dark (0.06) mapped via standard sRGB tone curve
        self._v_levels = [0.96 - r * (0.90 / (self.ROWS - 1)) for r in range(self.ROWS)]
        self._L_levels = [_srgb_v_to_L(v) for v in self._v_levels]
        # 16 traditional color hues (Red -> Orange -> Yellow -> Green -> Cyan -> Blue -> Violet -> Magenta -> Rose)
        # converted accurately to OKLab hue degrees
        _trad_oklab_deg = [29.23, 38.8, 68.86, 97.86, 109.77, 131.28, 142.5, 152.55, 194.77, 245.62, 263.24, 264.05, 286.77, 313.01, 338.2, 9.22]
        self._hues = [math.radians(d) for d in _trad_oklab_deg]

        self._gamut_ready = False
        self._max_c_ok = None
        self._max_c_srgb = None

    def _ensure_gamut_table(self):
        if self._gamut_ready:
            return
        self._gamut_ready = True
        self._max_c_ok = [[0.0] * self.COLS for _ in range(self.ROWS)]
        self._max_c_srgb = [[0.0] * self.COLS for _ in range(self.ROWS)]
        for r in range(self.ROWS):
            L = self._L_levels[r]
            for c in range(self.COLS):
                h = self._hues[c]
                ch, sh = math.cos(h), math.sin(h)
                mc = max_chroma_at_L(L, ch, sh)
                self._max_c_ok[r][c] = mc
                lr, lg, lb = oklab_to_linear_rgb(L, mc * ch, mc * sh)
                sr = _linear_to_srgb(lr)
                sg = _linear_to_srgb(lg)
                sb = _linear_to_srgb(lb)
                self._max_c_srgb[r][c] = max(0.0, min(1.0, max(sr, sg, sb) - min(sr, sg, sb)))

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def _layout_rects(self):
        slider_top = 72.0
        grid_top = 56.0
        slider_w = 34.0
        gap = 6.0
        slider_r = QRectF(2.0, slider_top, slider_w, max(50.0, float(self.height()) - slider_top - 6.0))
        grid_r = QRectF(slider_r.right() + gap, grid_top, max(80.0, float(self.width()) - slider_r.right() - gap - 4.0), max(60.0, float(self.height()) - grid_top - 6.0))
        return slider_r, grid_r

    def _cell_rect(self, grid_r, r, c):
        cw = grid_r.width() / float(self.COLS)
        ch = grid_r.height() / float(self.ROWS)
        pad = 1.0
        return QRectF(grid_r.left() + c * cw + pad, grid_r.top() + r * ch + pad, max(2.0, cw - pad * 2.0), max(2.0, ch - pad * 2.0))

    def _in_gamut_cell(self, r, c):
        self._ensure_gamut_table()
        return self._chroma <= self._max_c_srgb[r][c] + 0.08

    def _cell_color(self, r, c):
        self._ensure_gamut_table()
        L = self._L_levels[r]
        h = self._hues[c]
        max_sc = self._max_c_srgb[r][c]
        frac = min(1.0, self._chroma / max_sc) if max_sc > 1e-5 else 0.0
        C = frac * self._max_c_ok[r][c]
        lr, lg, lb = oklab_to_linear_rgb(L, C * math.cos(h), C * math.sin(h))
        return QColor(
            max(0, min(255, int(_linear_to_srgb(lr) * 255.0 + 0.5))),
            max(0, min(255, int(_linear_to_srgb(lg) * 255.0 + 0.5))),
            max(0, min(255, int(_linear_to_srgb(lb) * 255.0 + 0.5))),
        )

    def _update_slider_from_y(self, y):
        slider_r, _ = self._layout_rects()
        frac = 1.0 - (y - slider_r.top()) / max(1.0, slider_r.height())
        self._chroma = max(0.0, min(self.MAX_CHROMA, frac * self.MAX_CHROMA))
        self.update()

    def _on_pal_smooth_tick(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self._pal_last_t))
        self._pal_last_t = now
        alpha = 1.0 - math.exp(-16.0 * dt)
        dc = self._target_chroma - self._chroma
        if abs(dc) > 0.0002:
            self._chroma += dc * alpha
        else:
            self._chroma = self._target_chroma
            self._pal_timer.stop()
        self.update()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            if not self._pal_timer.isActive():
                self._target_chroma = self._chroma
            steps = delta / 120.0
            self._target_chroma = max(0.0, min(self.MAX_CHROMA, self._target_chroma + 0.005 * steps))
            if not self._pal_timer.isActive():
                self._pal_last_t = time.monotonic()
                self._pal_timer.start()
            event.accept()

    def _open_palette_chroma_popup(self):
        orig_c = self._chroma
        cur_pct = max(0.0, min(100.0, self._chroma * 100.0))

        def _preview_color(pct):
            c_norm = max(0.0, min(1.0, pct / 100.0))
            if self._selected_cell is not None:
                sr, sc = self._selected_cell
                self._ensure_gamut_table()
                L = self._L_levels[sr]
                h = self._hues[sc]
                mc = self._max_c_ok[sr][sc]
                ms = self._max_c_srgb[sr][sc]
                c_ok = (min(c_norm, ms) / ms) * mc if ms > 1e-5 else 0.0
                return oklch_to_qcolor(L, c_ok, h)
            return oklch_to_qcolor(0.65, c_norm * 0.22, math.radians(264.0))

        max_c_peak = OklabGradientSlider.GLOBAL_MAX_CHROMA

        def _raw_num(pct):
            return max(0.0, min(max_c_peak, (pct / 100.0) * max_c_peak))

        def _raw_to_pct(val):
            return max(0.0, min(100.0, (val / max_c_peak) * 100.0)) if max_c_peak > 1e-5 else 0.0

        dlg = _PctPopupDialog(
            "C",
            cur_pct,
            100.0,
            color_fn=_preview_color,
            raw_val_num_fn=_raw_num,
            raw_to_pct_fn=_raw_to_pct,
            max_raw=max_c_peak,
            raw_step=0.005,
            is_dark=self._is_dark,
            parent=self,
        )

        def _apply_pct(pct):
            self._chroma = max(0.0, min(1.0, pct / 100.0))
            self.update()
            if self._selected_cell is not None:
                sr, sc = self._selected_cell
                if self._in_gamut_cell(sr, sc):
                    self.colorChanged.emit(self._cell_color(sr, sc))

        dlg.valueChanged.connect(_apply_pct)
        dlg.adjustSize()
        main_win = QApplication.activeWindow()
        if main_win is not None:
            fg = main_win.frameGeometry()
            dlg.move(fg.center().x() - dlg.width() // 2, fg.center().y() - dlg.height() // 2)
        if not dlg.exec():
            self._chroma = orig_c
            self.update()
            if self._selected_cell is not None and self._in_gamut_cell(*self._selected_cell):
                self.colorChanged.emit(self._cell_color(*self._selected_cell))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            slider_r, grid_r = self._layout_rects()
            pct_r = QRectF(0.0, slider_r.top() - 24.0, slider_r.width() + 4.0, 18.0)
            if pct_r.contains(pos):
                self._open_palette_chroma_popup()
                event.accept()
                return
            if slider_r.adjusted(-4, -10, 4, 10).contains(pos):
                self._dragging_slider = True
                self._update_slider_from_y(pos.y())
                event.accept()
                return
            if grid_r.contains(pos):
                c = max(0, min(self.COLS - 1, int((pos.x() - grid_r.left()) / (grid_r.width() / self.COLS))))
                r = max(0, min(self.ROWS - 1, int((pos.y() - grid_r.top()) / (grid_r.height() / self.ROWS))))
                if self._in_gamut_cell(r, c):
                    self._selected_cell = (r, c)
                    col = self._cell_color(r, c)
                    self.update()
                    self.colorChanged.emit(col)
                    self.colorCommitted.emit(col)
                event.accept()
                return
        super(OklabPaletteWidget, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        if self._dragging_slider:
            self._update_slider_from_y(pos.y())
            event.accept()
            return
        _, grid_r = self._layout_rects()
        hov = None
        if grid_r.contains(pos):
            c = max(0, min(self.COLS - 1, int((pos.x() - grid_r.left()) / (grid_r.width() / self.COLS))))
            r = max(0, min(self.ROWS - 1, int((pos.y() - grid_r.top()) / (grid_r.height() / self.ROWS))))
            if self._in_gamut_cell(r, c):
                hov = (r, c)
        if hov != self._hovered_cell:
            self._hovered_cell = hov
            self.update()
        super(OklabPaletteWidget, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._dragging_slider:
            self._dragging_slider = False
            event.accept()
            return
        super(OklabPaletteWidget, self).mouseReleaseEvent(event)

    def leaveEvent(self, event):
        if self._hovered_cell is not None:
            self._hovered_cell = None
            self.update()
        super(OklabPaletteWidget, self).leaveEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        slider_r, grid_r = self._layout_rects()

        f = QFont(self.font())
        f.setPointSize(8)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#d1d1d1") if self._is_dark else QColor("#313131"))
        pct = self._chroma * 100.0
        pct_txt = "100%" if pct >= 99.95 else f"{pct:.1f}%"
        p.drawText(QRectF(0.0, slider_r.top() - 22.0, slider_r.width() + 4.0, 14.0), Qt.AlignmentFlag.AlignCenter, pct_txt)

        track_r = QRectF(slider_r.center().x() - 4.0, slider_r.top(), 8.0, slider_r.height())
        track_bg = QColor("#343434") if self._is_dark else QColor("#d1d1d1")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(track_bg)
        p.drawRoundedRect(track_r, 4.0, 4.0)

        frac = self._chroma / self.MAX_CHROMA
        fill_h = track_r.height() * frac
        if fill_h > 1.0:
            fill_r = QRectF(track_r.left(), track_r.bottom() - fill_h, track_r.width(), fill_h)
            p.setBrush(QColor("#3b7dd8"))
            p.drawRoundedRect(fill_r, 4.0, 4.0)

        hy = track_r.bottom() - fill_h
        p.setBrush(QColor("#f2f2f2"))
        p.setPen(QPen(QColor("#2c6bc4"), 1.5))
        p.drawEllipse(QPointF(track_r.center().x(), hy), 6.0, 6.0)

        for r in range(self.ROWS):
            for c in range(self.COLS):
                if not self._in_gamut_cell(r, c):
                    continue
                cr = self._cell_rect(grid_r, r, c)
                col = self._cell_color(r, c)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                p.drawRoundedRect(cr, 2.5, 2.5)

        if self._selected_cell is not None:
            sr, sc = self._selected_cell
            if self._in_gamut_cell(sr, sc):
                cr = self._cell_rect(grid_r, sr, sc)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor(0, 0, 0, 180), 2.4))
                p.drawRoundedRect(cr, 2.5, 2.5)
                p.setPen(QPen(QColor("#ffffff"), 1.3))
                p.drawRoundedRect(cr, 2.5, 2.5)

        if self._hovered_cell is not None:
            hr, hc = self._hovered_cell
            if self._in_gamut_cell(hr, hc):
                cr = self._cell_rect(grid_r, hr, hc)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.setPen(QPen(QColor(255, 255, 255, 210), 1.4))
                p.drawRoundedRect(cr, 2.5, 2.5)

        p.end()


class OklchCopyToastWidget(QWidget):
    """Non-interactive floating toast showing copy confirmation."""

    def __init__(self, parent=None):
        super(OklchCopyToastWidget, self).__init__(parent)
        self._msg = ""
        self._is_dark = True
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._clear)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setFixedSize(168, 18)
        self.hide()

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        if self._msg:
            self.update()

    def show_message(self, msg, duration_ms=950):
        self._msg = msg
        self.show()
        self.raise_()
        self._timer.start(duration_ms)
        self.update()

    def _clear(self):
        self._msg = ""
        self.hide()

    def paintEvent(self, event):
        if not self._msg:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        f = QFont(self.font())
        f.setPointSize(8)
        f.setBold(True)
        p.setFont(f)
        fm = p.fontMetrics()
        baseline_y = (float(self.height()) + fm.ascent() - fm.descent()) * 0.5
        path = QPainterPath()
        path.addText(1.5, baseline_y, f, self._msg)
        outline = QColor(0, 0, 0, 140) if self._is_dark else QColor(0, 0, 0, 120)
        pen = QPen(outline, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        p.strokePath(path, pen)
        fill = QColor("#86efac") if self._is_dark else QColor("#6ee787")
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fill)
        p.drawPath(path)
        p.end()


class OklchReadoutWidget(QWidget):
    """Compact live OKLCH readout; click to copy OKLCH, Ctrl+Click to copy HEX."""

    copied = pyqtSignal(str)

    def __init__(self, parent=None):
        super(OklchReadoutWidget, self).__init__(parent)
        self._L = 0.68
        self._C = 0.14
        self._H_deg = 26.0
        self._alpha = 1.0
        self._hex = "#d17a66"
        self._is_dark = True
        self._horizontal = False
        self._copied_oklch_lbl = "✓ Copied OKLCH"
        self._copied_hex_lbl = "✓ Copied HEX"
        self._wheel_target = None
        self._forwarding_wheel = False
        self._copy_tip = "Click to copy standard OKLCH\nCtrl+Click to copy HEX color"
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip(self._copy_tip)
        self.setFixedSize(64, 40)

    def set_texts(self, copy_tip, copied_oklch, copied_hex):
        self._copy_tip = copy_tip
        self.setToolTip(copy_tip)
        self._copied_oklch_lbl = copied_oklch
        self._copied_hex_lbl = copied_hex

    def set_wheel_target(self, wheel_widget):
        self._wheel_target = wheel_widget

    def _in_copy_zone(self, pos):
        if self._horizontal:
            return True
        w = self._wheel_target
        if w is not None and w.isVisible():
            pt_local = pos.toPoint() if hasattr(pos, "toPoint") else pos
            pt_w = QPointF(self.mapTo(w, pt_local))
            if w.is_on_ring_or_marker(pt_w):
                return False
        return True

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def _update_size(self):
        has_alpha = round(self._alpha * 100.0, 2) < 99.995
        if self._horizontal:
            self.setFixedSize(268 if has_alpha else 202, 20)
        else:
            self.setFixedSize(64, 53 if has_alpha else 40)

    def set_horizontal(self, horiz):
        horiz = bool(horiz)
        if horiz != self._horizontal:
            self._horizontal = horiz
            self._update_size()
            self.update()

    def formatted_oklch(self):
        h_val = self._H_deg % 360.0
        pct = round(self._alpha * 100.0, 2)
        if pct >= 99.995:
            return f"oklch({self._L:.4f} {self._C:.4f} {h_val:.1f})"
        pct_str = f"{pct:.2f}".rstrip("0").rstrip(".")
        return f"oklch({self._L:.4f} {self._C:.4f} {h_val:.1f} / {pct_str}%)"

    def set_oklch(self, L, C, h_rad, max_c=None, alpha=None):
        self._L = max(0.0, min(1.0, float(L)))
        self._C = max(0.0, float(C))
        if h_rad is not None:
            self._H_deg = (math.degrees(h_rad) % 360.0)
        if alpha is not None:
            self._alpha = max(0.0, min(1.0, float(alpha)))
        hr = math.radians(self._H_deg)
        lr, lg, lb = oklab_to_linear_rgb(self._L, self._C * math.cos(hr), self._C * math.sin(hr))
        r8 = max(0, min(255, int(_linear_to_srgb(lr) * 255.0 + 0.5)))
        g8 = max(0, min(255, int(_linear_to_srgb(lg) * 255.0 + 0.5)))
        b8 = max(0, min(255, int(_linear_to_srgb(lb) * 255.0 + 0.5)))
        a8 = max(0, min(255, int(self._alpha * 255.0 + 0.5)))
        self._hex = f"#{r8:02x}{g8:02x}{b8:02x}" if a8 >= 255 else f"#{r8:02x}{g8:02x}{b8:02x}{a8:02x}"
        self._update_size()
        self.update()

    def _mapped_wheel_pos(self, pos):
        w = self._wheel_target
        if w is None or not w.isVisible():
            return None, None
        pt_local = pos.toPoint() if hasattr(pos, "toPoint") else pos
        return w, QPointF(self.mapTo(w, pt_local))

    def mouseMoveEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        if self._forwarding_wheel:
            w, pt_w = self._mapped_wheel_pos(pos)
            if w is not None:
                w.move_at(pt_w)
                event.accept()
                return
        if self._in_copy_zone(pos):
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setToolTip(self._copy_tip)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.setToolTip("")
        super(OklchReadoutWidget, self).mouseMoveEvent(event)

    def _forward_wheel_press(self, event, pos):
        w, pt_w = self._mapped_wheel_pos(pos)
        if w is not None and event.button() == Qt.MouseButton.LeftButton:
            if w.press_at(pt_w):
                self._forwarding_wheel = True
                event.accept()
                return
        event.ignore()

    def mousePressEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        if not self._in_copy_zone(pos):
            self._forward_wheel_press(event, pos)
            return
        if event.button() == Qt.MouseButton.LeftButton:
            mods = event.modifiers()
            app = QApplication.instance()
            cb = app.clipboard() if app is not None else None
            if mods & Qt.KeyboardModifier.ControlModifier:
                val = self._hex
                msg = f"{self._copied_hex_lbl} ({val})"
            else:
                val = self.formatted_oklch()
                msg = self._copied_oklch_lbl
            if cb is not None:
                cb.setText(val)
            self.copied.emit(msg)
            event.accept()
            return
        super(OklchReadoutWidget, self).mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
        if not self._in_copy_zone(pos):
            self._forward_wheel_press(event, pos)
            return
        self.mousePressEvent(event)

    def wheelEvent(self, event):
        w = self._wheel_target
        if w is not None and w.isVisible() and not self._horizontal:
            w.wheelEvent(event)
            if event.isAccepted():
                return
        super(OklchReadoutWidget, self).wheelEvent(event)

    def mouseReleaseEvent(self, event):
        if self._forwarding_wheel:
            self._forwarding_wheel = False
            w = self._wheel_target
            if w is not None:
                w.release_at()
                event.accept()
                return
        super(OklchReadoutWidget, self).mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        f_lbl = QFont(self.font())
        f_lbl.setPointSize(8)
        f_lbl.setBold(True)
        f_val = QFont(self.font())
        f_val.setPointSize(8)
        f_val.setBold(True)

        if self._is_dark:
            fg_lbl = QColor(210, 210, 210, 165)
            fg_val = QColor(238, 238, 238, 230)
        else:
            fg_lbl = QColor(72, 72, 72, 175)
            fg_val = QColor(28, 28, 28, 235)

        fm_lbl = QFontMetrics(f_lbl)
        fm_val = QFontMetrics(f_val)
        h_val = self._H_deg % 360.0
        pairs = [
            ("L", f"{self._L:.4f}"),
            ("C", f"{self._C:.4f}"),
            ("H", f"{h_val:.1f}°"),
        ]
        pct = round(self._alpha * 100.0, 2)
        if pct < 99.995:
            pct_str = f"{pct:.2f}".rstrip("0").rstrip(".")
            pairs.append(("A", f"{pct_str}%"))

        gap = 2.0
        if self._horizontal:
            x = 0.0
            hh = float(self.height())
            for idx, (lbl, val) in enumerate(pairs):
                p.setFont(f_lbl)
                p.setPen(fg_lbl)
                lw = float(fm_lbl.horizontalAdvance(lbl))
                p.drawText(QRectF(x, 0.0, lw + 2.0, hh), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, lbl)
                x += lw + gap
                p.setFont(f_val)
                p.setPen(fg_val)
                vw = float(fm_val.horizontalAdvance(val))
                p.drawText(QRectF(x, 0.0, vw + 2.0, hh), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, val)
                x += vw + (9.0 if idx < len(pairs) - 1 else 0.0)
        else:
            lh = 13.0
            for i, (lbl, val) in enumerate(pairs):
                y = i * lh
                p.setFont(f_lbl)
                p.setPen(fg_lbl)
                lw = float(fm_lbl.horizontalAdvance(lbl))
                p.drawText(QRectF(0.0, y, lw + 2.0, lh), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, lbl)
                p.setFont(f_val)
                p.setPen(fg_val)
                x_val = lw + gap
                p.drawText(QRectF(x_val, y, float(self.width()) - x_val, lh), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, val)
        p.end()


class _PctLineEdit(QLineEdit):
    """QLineEdit supporting mouse wheel +/- percentage adjustment."""

    wheelStepped = pyqtSignal(float)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            step = 1.0 if delta > 0 else -1.0
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                step *= 0.1
            self.wheelStepped.emit(step)
            event.accept()
            return
        super(_PctLineEdit, self).wheelEvent(event)


class _PctPopupDialog(QDialog):
    """Simplified OklchInputDialog-style popup with synced editable % and raw L/C inputs."""

    valueChanged = pyqtSignal(float)

    def __init__(self, mode, cur_pct, max_pct, color_fn=None, raw_val_num_fn=None, raw_to_pct_fn=None, max_raw=1.0, raw_step=0.01, is_dark=True, parent=None):
        super(_PctPopupDialog, self).__init__(parent)
        self._mode = mode
        self._max_pct = max(0.0, min(100.0, float(max_pct)))
        self._cur_pct = max(0.0, min(self._max_pct, float(cur_pct)))
        self._color_fn = color_fn
        self._raw_val_num_fn = raw_val_num_fn
        self._raw_to_pct_fn = raw_to_pct_fn
        self._max_raw = max(0.0, float(max_raw))
        self._raw_step = float(raw_step)
        self._is_dark = bool(is_dark)
        self.setWindowTitle(_tr("pct_title_L" if mode == "L" else "pct_title_C"))
        self.setModal(True)
        self.setMinimumSize(320, 136)
        self.setMaximumSize(480, 260)
        self.resize(348, 148)

        if self._is_dark:
            bg, fg, sub, raw_c, inp_bg, bd, btn_bg, ok_bg = "#2b2b2b", "#ebebeb", "#a6a6a6", "#9a9aa0", "#1e1e1e", "#454545", "#3c3c3c", "#3b7dd8"
        else:
            bg, fg, sub, raw_c, inp_bg, bd, btn_bg, ok_bg = "#f4f4f4", "#1f1f1f", "#5e5e5e", "#6e6e74", "#ffffff", "#c8c8c8", "#e2e2e2", "#2d6ec8"
        self.setStyleSheet(
            f"QDialog {{ background: {bg}; color: {fg}; }}"
            f"QLabel {{ color: {fg}; font-size: 11px; font-weight: bold; }}"
            f"QLabel#PctHint {{ color: {sub}; font-size: 10px; font-weight: normal; }}"
            f"QLabel#SwCap {{ color: {sub}; font-size: 9px; font-weight: normal; }}"
            f"QLabel#RawLbl {{ color: {raw_c}; font-size: 11px; font-weight: bold; padding-left: 4px; }}"
            f"QLineEdit {{ background: {inp_bg}; color: {fg}; border: 1px solid {bd}; border-radius: 6px; padding: 4px 5px; font-size: 11px; font-weight: bold; }}"
            f"QLineEdit:focus {{ border: 1px solid {ok_bg}; }}"
            f"QPushButton {{ background: {btn_bg}; color: {fg}; border: none; border-radius: 6px; padding: 5px 12px; font-size: 11px; }}"
            f"QPushButton#OkBtn {{ background: {ok_bg}; color: #ffffff; font-weight: bold; }}"
        )

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(8)

        top_grp = QVBoxLayout()
        top_grp.setContentsMargins(0, 0, 0, 0)
        top_grp.setSpacing(2)

        cap_row = QHBoxLayout()
        cap_row.setContentsMargins(0, 0, 0, 0)
        cap_row.setSpacing(2)
        self.prev_preview = PreviewSwatchWidget(self)
        self.prev_preview.set_dark(self._is_dark)
        if self._color_fn is not None:
            orig_col = self._color_fn(self._cur_pct)
            if orig_col is not None and orig_col.isValid():
                self.prev_preview.set_color(orig_col)
        self.preview = PreviewSwatchWidget(self)
        self.preview.set_dark(self._is_dark)

        sw_w = max(24, self.prev_preview.width())
        old_cap = QLabel(_tr("pct_old"), self)
        old_cap.setObjectName("SwCap")
        old_cap.setFixedWidth(sw_w)
        old_cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        new_cap = QLabel(_tr("pct_new"), self)
        new_cap.setObjectName("SwCap")
        new_cap.setFixedWidth(sw_w)
        new_cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cap_row.addWidget(old_cap)
        cap_row.addWidget(new_cap)
        cap_row.addStretch(1)
        top_grp.addLayout(cap_row)

        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        sw_row = QHBoxLayout()
        sw_row.setContentsMargins(0, 0, 0, 0)
        sw_row.setSpacing(2)
        sw_row.addWidget(self.prev_preview, 0, Qt.AlignmentFlag.AlignVCenter)
        sw_row.addWidget(self.preview, 0, Qt.AlignmentFlag.AlignVCenter)
        row.addLayout(sw_row)

        self.lbl = QLabel("Lightness" if mode == "L" else "Chroma", self)
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        row.addWidget(self.lbl, 0, Qt.AlignmentFlag.AlignVCenter)

        self.edit = _PctLineEdit(self)
        self.edit.setFixedWidth(52)
        self.edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.edit.setText(self._fmt(self._cur_pct))
        self.edit.wheelStepped.connect(self._on_wheel_step)
        self.edit.textEdited.connect(self._on_text_edited)
        self.edit.returnPressed.connect(self.accept)
        row.addWidget(self.edit, 0, Qt.AlignmentFlag.AlignVCenter)

        self.unit = QLabel("%", self)
        self.unit.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        row.addWidget(self.unit, 0, Qt.AlignmentFlag.AlignVCenter)

        self.raw_lbl = QLabel(mode, self)
        self.raw_lbl.setObjectName("RawLbl")
        self.raw_lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        row.addWidget(self.raw_lbl, 0, Qt.AlignmentFlag.AlignVCenter)

        self.raw_edit = _PctLineEdit(self)
        self.raw_edit.setFixedWidth(60)
        self.raw_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.raw_edit.wheelStepped.connect(self._on_raw_wheel_step)
        self.raw_edit.textEdited.connect(self._on_raw_text_edited)
        self.raw_edit.returnPressed.connect(self.accept)
        row.addWidget(self.raw_edit, 0, Qt.AlignmentFlag.AlignVCenter)
        row.addStretch(1)

        top_grp.addLayout(row)
        lay.addLayout(top_grp)

        self.hint = QLabel(_tr("pct_hint_L" if mode == "L" else "pct_hint_C"), self)
        self.hint.setObjectName("PctHint")
        self.hint.setWordWrap(True)
        lay.addWidget(self.hint)
        lay.addStretch(1)

        btns = QHBoxLayout()
        btns.setSpacing(6)
        btns.addStretch(1)
        self.btn_cancel = QPushButton(_tr("oklch_cancel"), self)
        self.btn_cancel.setAutoDefault(False)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_ok = QPushButton(_tr("oklch_ok"), self)
        self.btn_ok.setObjectName("OkBtn")
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self.accept)
        btns.addWidget(self.btn_cancel)
        btns.addWidget(self.btn_ok)
        lay.addLayout(btns)

        self._sync_raw_from_pct()
        self._update_preview()
        self.edit.selectAll()
        self.edit.setFocus()

    def _sync_raw_from_pct(self):
        if self._raw_val_num_fn is not None:
            rv = self._raw_val_num_fn(self._cur_pct)
            self.raw_edit.blockSignals(True)
            self.raw_edit.setText(f"{rv:.4f}")
            self.raw_edit.blockSignals(False)

    def _sync_pct_from_raw(self, raw_v):
        rv = max(0.0, min(self._max_raw, raw_v))
        if self._raw_to_pct_fn is not None:
            npct = max(0.0, min(self._max_pct, self._raw_to_pct_fn(rv)))
            self._cur_pct = npct
            self.edit.blockSignals(True)
            self.edit.setText(self._fmt(npct))
            self.edit.blockSignals(False)
            self._update_preview()
            self.valueChanged.emit(npct)

    def _update_preview(self):
        if self._color_fn is not None:
            col = self._color_fn(self._cur_pct)
            if col is not None and col.isValid():
                self.preview.set_color(col)

    @staticmethod
    def _fmt(val):
        return "100" if val >= 99.95 else f"{val:.1f}"

    def _on_wheel_step(self, step):
        nv = max(0.0, min(self._max_pct, self._cur_pct + step))
        if abs(nv - self._cur_pct) > 1e-6:
            self._cur_pct = nv
            self.edit.blockSignals(True)
            self.edit.setText(self._fmt(nv))
            self.edit.selectAll()
            self.edit.blockSignals(False)
            self._sync_raw_from_pct()
            self._update_preview()
            self.valueChanged.emit(nv)

    def _on_raw_wheel_step(self, step):
        if self._raw_val_num_fn is None:
            return
        cur_r = self._raw_val_num_fn(self._cur_pct)
        delta = (step / 1.0) * self._raw_step
        nr = max(0.0, min(self._max_raw, cur_r + delta))
        if abs(nr - cur_r) > 1e-7:
            self.raw_edit.blockSignals(True)
            self.raw_edit.setText(f"{nr:.4f}")
            self.raw_edit.selectAll()
            self.raw_edit.blockSignals(False)
            self._sync_pct_from_raw(nr)

    def _on_text_edited(self, text):
        s = text.strip().rstrip("%")
        if not s:
            return
        try:
            v = float(s)
        except ValueError:
            return
        nv = max(0.0, min(self._max_pct, v))
        self._cur_pct = nv
        self._sync_raw_from_pct()
        self._update_preview()
        self.valueChanged.emit(nv)

    def _on_raw_text_edited(self, text):
        s = text.strip()
        if not s:
            return
        try:
            v = float(s)
        except ValueError:
            return
        self._sync_pct_from_raw(v)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            step = 1.0 if delta > 0 else -1.0
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                step *= 0.1
            self._on_wheel_step(step)
            event.accept()
            return
        super(_PctPopupDialog, self).wheelEvent(event)


class OklabGradientSlider(QWidget):
    """Compact horizontal OKLAB Lightness (L) or Chroma (C) gradient slider bar with sRGB gamut cutoff."""

    GLOBAL_MAX_CHROMA = 0.3214

    valueChanged = pyqtSignal(float)
    valueCommitted = pyqtSignal(float)

    def __init__(self, mode="L", parent=None):
        super(OklabGradientSlider, self).__init__(parent)
        self._mode = mode  # "L", "C", or "A"
        self._val = 1.0 if mode == "A" else (0.68 if mode == "L" else 0.14)
        self._scale_max = 1.0 if mode in ("L", "A") else self.GLOBAL_MAX_CHROMA
        self._gamut_max = 1.0 if mode in ("L", "A") else 0.14
        self._L = 0.68
        self._C = 0.14
        self._hue = 0.45
        self._alpha = 1.0
        self._is_dark = True
        self._dragging = False
        self._target_val = self._val
        self._smooth_last_t = time.monotonic()
        self._smooth_timer = QTimer(self)
        self._smooth_timer.setTimerType(getattr(Qt, "TimerType", Qt).PreciseTimer)
        self._smooth_timer.setInterval(8)
        self._smooth_timer.timeout.connect(self._on_smooth_tick)
        self._commit_timer = QTimer(self)
        self._commit_timer.setSingleShot(True)
        self._commit_timer.setInterval(350)
        self._commit_timer.timeout.connect(lambda: self.valueCommitted.emit(self._out_val()))
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(18)

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_state(self, L, C, hue_rad, max_c=None, alpha=None):
        self._L = max(0.0, min(1.0, float(L)))
        self._C = max(0.0, float(C))
        if hue_rad is not None:
            self._hue = float(hue_rad)
        if alpha is not None:
            self._alpha = max(0.0, min(1.0, float(alpha)))
        if self._mode == "A":
            self._val = self._alpha
            self._scale_max = 1.0
            self._gamut_max = 1.0
        elif self._mode == "L":
            self._val = _L_to_srgb_v(self._L)
            self._scale_max = 1.0
            self._gamut_max = 1.0
        else:
            self._scale_max = self.GLOBAL_MAX_CHROMA
            self._gamut_max = max(0.0, min(self._scale_max, float(max_c))) if max_c is not None else self._scale_max
            self._val = min(self._gamut_max, self._C)
        self.update()

    def _label_metrics(self):
        f_lbl = QFont(self.font())
        f_lbl.setPointSize(8)
        f_lbl.setBold(True)
        f_pct = QFont(self.font())
        f_pct.setPointSize(8)
        f_pct.setBold(True)
        fm_lbl = QFontMetrics(f_lbl)
        fm_pct = QFontMetrics(f_pct)
        lbl_w = float(max(fm_lbl.horizontalAdvance("L"), fm_lbl.horizontalAdvance("C")))
        pct_w = float(max(fm_pct.horizontalAdvance("100%"), fm_pct.horizontalAdvance("99.9%")))
        return f_lbl, f_pct, lbl_w, pct_w

    def _track_rect(self):
        if self._mode in ("L", "C"):
            _, _, lbl_w, pct_w = self._label_metrics()
            tx = 2.0 + lbl_w + 2.0 + pct_w + 6.0
            return QRectF(tx, 3.0, max(30.0, float(self.width()) - tx - 6.0), 12.0)
        return QRectF(18.0, 3.0, max(30.0, float(self.width()) - 24.0), 12.0)

    def _pct_text(self):
        if self._mode == "L":
            pct = max(0.0, min(100.0, self._val * 100.0))
        elif self._mode == "C":
            pct = max(0.0, min(100.0, (self._val / self._scale_max) * 100.0)) if self._scale_max > 1e-5 else 0.0
        else:
            return ""
        return "100%" if pct >= 99.95 else f"{pct:.1f}%" 

    def _out_val(self):
        if self._mode == "L":
            return _srgb_v_to_L(self._val)
        return self._val

    def _update_from_x(self, x):
        tr = self._track_rect()
        frac = max(0.0, min(1.0, (x - tr.left()) / max(1.0, tr.width())))
        self._val = min(self._gamut_max, frac * self._scale_max)
        self.update()
        self.valueChanged.emit(self._out_val())

    def _on_smooth_tick(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self._smooth_last_t))
        self._smooth_last_t = now
        alpha = 1.0 - math.exp(-16.0 * dt)
        dv = self._target_val - self._val
        if abs(dv) > 0.0001:
            self._val += dv * alpha
        else:
            self._val = self._target_val
            self._smooth_timer.stop()
        self.update()
        self.valueChanged.emit(self._out_val())

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta != 0:
            if not self._smooth_timer.isActive():
                self._target_val = self._val
            steps = delta / 120.0
            is_shift = bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
            if is_shift:
                step = 0.001 if self._mode == "L" else 0.0005
            else:
                step = 0.01 if self._mode == "A" else (0.004 if self._mode == "L" else 0.001)
            self._target_val = max(0.0, min(self._gamut_max, self._target_val + step * steps))
            if not self._smooth_timer.isActive():
                self._smooth_last_t = time.monotonic()
                self._smooth_timer.start()
            self._commit_timer.start()
            event.accept()

    def _open_pct_popup(self):
        orig_val = self._val
        if self._mode == "L":
            cur_pct = max(0.0, min(100.0, self._val * 100.0))
            max_pct = 100.0
        elif self._mode == "C":
            cur_pct = max(0.0, min(100.0, (self._val / self._scale_max) * 100.0)) if self._scale_max > 1e-5 else 0.0
            max_pct = max(0.0, min(100.0, (self._gamut_max / self._scale_max) * 100.0)) if self._scale_max > 1e-5 else 100.0
        else:
            return

        def _preview_color(pct):
            if self._mode == "L":
                L_t = _srgb_v_to_L(max(0.0, min(1.0, pct / 100.0)))
                c_t = min(self._C, max_chroma_at_L(L_t, math.cos(self._hue), math.sin(self._hue)))
                col = oklch_to_qcolor(L_t, c_t, self._hue)
            else:
                c_t = max(0.0, min(self._gamut_max, (pct / 100.0) * self._scale_max))
                col = oklch_to_qcolor(self._L, c_t, self._hue)
            col.setAlphaF(self._alpha)
            return col

        def _raw_num(pct):
            if self._mode == "L":
                return _srgb_v_to_L(max(0.0, min(1.0, pct / 100.0)))
            return max(0.0, min(self._gamut_max, (pct / 100.0) * self._scale_max))

        def _raw_to_pct(val):
            if self._mode == "L":
                return max(0.0, min(100.0, _L_to_srgb_v(val) * 100.0))
            return max(0.0, min(100.0, (val / self._scale_max) * 100.0)) if self._scale_max > 1e-5 else 0.0

        max_raw = 1.0 if self._mode == "L" else self._gamut_max
        dlg = _PctPopupDialog(
            self._mode,
            cur_pct,
            max_pct,
            color_fn=_preview_color,
            raw_val_num_fn=_raw_num,
            raw_to_pct_fn=_raw_to_pct,
            max_raw=max_raw,
            raw_step=0.01 if self._mode == "L" else 0.005,
            is_dark=self._is_dark,
            parent=self,
        )

        def _apply_pct(pct):
            if self._mode == "L":
                self._val = max(0.0, min(1.0, pct / 100.0))
            else:
                self._val = max(0.0, min(self._gamut_max, (pct / 100.0) * self._scale_max))
            self.update()
            self.valueChanged.emit(self._out_val())

        dlg.valueChanged.connect(_apply_pct)
        dlg.adjustSize()
        main_win = QApplication.activeWindow()
        if main_win is not None:
            fg = main_win.frameGeometry()
            dlg.move(fg.center().x() - dlg.width() // 2, fg.center().y() - dlg.height() // 2)
        res = dlg.exec()
        if res:
            self.valueCommitted.emit(self._out_val())
        else:
            self._val = orig_val
            self.update()
            self.valueChanged.emit(self._out_val())

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            if self._mode in ("L", "C") and pos.x() < self._track_rect().left():
                self._open_pct_popup()
                event.accept()
                return
            self._dragging = True
            self._update_from_x(pos.x())
            event.accept()
            return
        super(OklabGradientSlider, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._dragging:
            pos = event.position() if hasattr(event, "position") else QPointF(event.pos())
            self._update_from_x(pos.x())
            event.accept()
            return
        super(OklabGradientSlider, self).mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._dragging:
            self._dragging = False
            self.valueCommitted.emit(self._out_val())
            event.accept()
            return
        super(OklabGradientSlider, self).mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        f_lbl, f_pct, lbl_w, pct_w = self._label_metrics()
        if self._is_dark:
            fg_lbl = QColor(210, 210, 210, 165)
            fg_pct = QColor(238, 238, 238, 230)
            sh_col = QColor(0, 0, 0, 110)
        else:
            fg_lbl = QColor(72, 72, 72, 175)
            fg_pct = QColor(28, 28, 28, 235)
            sh_col = QColor(255, 255, 255, 110)
        if self._mode in ("L", "C"):
            hh = float(self.height())
            r_lbl = QRectF(2.0, 0.0, lbl_w + 1.0, hh)
            r_pct = QRectF(2.0 + lbl_w + 2.0, 0.0, pct_w + 1.0, hh)
            pct_s = self._pct_text()
            p.setFont(f_lbl)
            p.setPen(sh_col)
            p.drawText(r_lbl.translated(0.0, 1.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._mode)
            p.setPen(fg_lbl)
            p.drawText(r_lbl, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self._mode)
            p.setFont(f_pct)
            p.setPen(sh_col)
            p.drawText(r_pct.translated(0.0, 1.0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, pct_s)
            p.setPen(fg_pct)
            p.drawText(r_pct, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, pct_s)
        else:
            p.setFont(f_pct)
            p.setPen(fg_pct)
            p.drawText(QRectF(2.0, 0.0, 14.0, float(self.height())), Qt.AlignmentFlag.AlignCenter, self._mode)

        tr = self._track_rect()
        clip = QPainterPath()
        clip.addRoundedRect(tr, 5.0, 5.0)
        p.save()
        p.setClipPath(clip)

        if self._mode == "A":
            cs = 5.0
            c1 = QColor(175, 175, 175) if self._is_dark else QColor(218, 218, 218)
            c2 = QColor(110, 110, 110) if self._is_dark else QColor(178, 178, 178)
            y0 = tr.top()
            row = 0
            while y0 < tr.bottom():
                x0 = tr.left()
                col_i = 0
                while x0 < tr.right():
                    p.fillRect(QRectF(x0, y0, cs, cs), c1 if (row + col_i) % 2 == 0 else c2)
                    x0 += cs
                    col_i += 1
                y0 += cs
                row += 1
            base_c = oklch_to_qcolor(self._L, min(self._C, max_chroma_at_L(self._L, math.cos(self._hue), math.sin(self._hue))), self._hue)
            c_left = QColor(base_c)
            c_left.setAlpha(0)
            c_right = QColor(base_c)
            c_right.setAlpha(255)
            grad = QLinearGradient(tr.left(), 0.0, tr.right(), 0.0)
            grad.setColorAt(0.0, c_left)
            grad.setColorAt(1.0, c_right)
            p.fillRect(tr, grad)
        elif self._mode == "L":
            grad = QLinearGradient(tr.left(), 0.0, tr.right(), 0.0)
            for i in range(9):
                t = i / 8.0
                L_t = _srgb_v_to_L(t)
                col = oklch_to_qcolor(L_t, min(self._C, max_chroma_at_L(L_t, math.cos(self._hue), math.sin(self._hue))), self._hue)
                grad.setColorAt(t, col)
            p.fillRect(tr, grad)
        else:
            # Dark/muted out-of-gamut cutoff background for the full bar
            cutoff_bg = QColor(38, 38, 38, 210) if self._is_dark else QColor(202, 202, 202, 210)
            p.fillRect(tr, cutoff_bg)
            cut_frac = max(0.0, min(1.0, self._gamut_max / self._scale_max))
            in_w = tr.width() * cut_frac
            if in_w > 1.0:
                in_r = QRectF(tr.left(), tr.top(), in_w, tr.height())
                grad = QLinearGradient(in_r.left(), 0.0, in_r.right(), 0.0)
                for i in range(7):
                    t = i / 6.0
                    grad.setColorAt(t, oklch_to_qcolor(self._L, t * self._gamut_max, self._hue))
                p.fillRect(in_r, grad)
            if 0.01 < cut_frac < 0.99:
                cut_x = tr.left() + in_w
                p.setPen(QPen(QColor(255, 255, 255, 160) if self._is_dark else QColor(0, 0, 0, 150), 1.4))
                p.drawLine(QPointF(cut_x, tr.top()), QPointF(cut_x, tr.bottom()))

        p.restore()

        p.setPen(QPen(QColor(255, 255, 255, 45) if self._is_dark else QColor(0, 0, 0, 45), 1.0))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(tr, 5.0, 5.0)

        frac = max(0.0, min(1.0, self._val / max(1e-6, self._scale_max)))
        hx = tr.left() + tr.width() * frac
        hy = tr.center().y()
        p.setBrush(QColor("#ffffff"))
        p.setPen(QPen(QColor(0, 0, 0, 170), 1.5))
        p.drawEllipse(QPointF(hx, hy), 5.5, 5.5)

        p.end()



def parse_oklch_string(text):
    """Parse CSS-style OKLCH string, e.g. 'oklch(0.57 0.1768 336.2)' or 'oklch(0.57 0.1768 336.2 / 86.85%)'."""
    if not text:
        return None
    s = text.strip()
    m = re.match(r"^oklch\s*\((.*)\)$", s, re.IGNORECASE)
    if m:
        s = m.group(1).strip()
    if not s:
        return None

    alpha = 1.0
    if "/" in s:
        parts = s.split("/", 1)
        main_part = parts[0].strip()
        alpha_part = parts[1].strip()
        if not alpha_part:
            return None
        if alpha_part.endswith("%"):
            try:
                alpha = float(alpha_part[:-1].strip()) / 100.0
            except ValueError:
                return None
        else:
            try:
                alpha = float(alpha_part)
            except ValueError:
                return None
        alpha = max(0.0, min(1.0, alpha))
    else:
        main_part = s

    tokens = [t for t in re.split(r"[\s,]+", main_part) if t]
    if len(tokens) != 3:
        return None

    l_tok, c_tok, h_tok = tokens
    try:
        if l_tok.endswith("%"):
            L = float(l_tok[:-1].strip()) / 100.0
        else:
            L = float(l_tok)
        if c_tok.endswith("%"):
            C = (float(c_tok[:-1].strip()) / 100.0) * 0.4
        else:
            C = float(c_tok)

        hl = h_tok.lower()
        if hl.endswith("deg"):
            h_deg = float(hl[:-3].strip())
        elif hl.endswith("rad"):
            h_deg = math.degrees(float(hl[:-3].strip()))
        elif hl.endswith("turn"):
            h_deg = float(hl[:-4].strip()) * 360.0
        elif hl.endswith("grad"):
            h_deg = float(hl[:-4].strip()) * 0.9
        else:
            h_deg = float(h_tok)
    except ValueError:
        return None

    L = max(0.0, min(1.0, L))
    C = max(0.0, C)
    h_deg = h_deg % 360.0
    return L, C, h_deg, alpha


def parse_hex_rgb(text):
    """Parse #RRGGBB, RRGGBB, #RGB, or RGB into QColor (opaque, ignoring alpha)."""
    if not text:
        return None
    s = text.strip()
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3 and re.fullmatch(r"[0-9a-fA-F]{3}", s):
        s = "".join(ch * 2 for ch in s)
    elif len(s) == 8 and re.fullmatch(r"[0-9a-fA-F]{8}", s):
        s = s[:6]
    elif not (len(s) == 6 and re.fullmatch(r"[0-9a-fA-F]{6}", s)):
        return None
    return QColor(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


class PreviewSwatchWidget(QWidget):
    """Antialiased rounded color preview swatch with checkerboard alpha background."""

    def __init__(self, parent=None):
        super(PreviewSwatchWidget, self).__init__(parent)
        self._color = QColor("#ff5533")
        self._valid = True
        self._is_dark = True
        self.setFixedSize(28, 28)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def set_color(self, col, valid=True):
        self._valid = bool(valid)
        if col is not None and QColor(col).isValid():
            self._color = QColor(col)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        r = QRectF(1.0, 1.0, float(self.width()) - 2.0, float(self.height()) - 2.0)
        clip = QPainterPath()
        clip.addRoundedRect(r, 7.0, 7.0)

        if self._valid:
            p.save()
            p.setClipPath(clip)
            if self._color.alpha() < 255:
                cs = 5.0
                c1 = QColor(175, 175, 175) if self._is_dark else QColor(218, 218, 218)
                c2 = QColor(110, 110, 110) if self._is_dark else QColor(178, 178, 178)
                y0 = r.top()
                row = 0
                while y0 < r.bottom():
                    x0 = r.left()
                    col_i = 0
                    while x0 < r.right():
                        p.fillRect(QRectF(x0, y0, cs, cs), c1 if (row + col_i) % 2 == 0 else c2)
                        x0 += cs
                        col_i += 1
                    y0 += cs
                    row += 1
            p.fillRect(r, self._color)
            p.restore()
            bd = QColor(255, 255, 255, 78) if self._is_dark else QColor(0, 0, 0, 68)
        else:
            bd = QColor(255, 100, 100, 190)

        p.setPen(QPen(bd, 1.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r, 7.0, 7.0)
        p.end()


class _CopyIconButton(QPushButton):
    """Anti-aliased copy icon button with animated green fill and progressive checkmark stroke."""

    def __init__(self, parent=None, is_dark=True):
        super(_CopyIconButton, self).__init__(parent)
        self._is_dark = bool(is_dark)
        self._hovered = False
        self._pressed = False
        self._state_t = 0.0   # 0 = idle copy icon, 1 = copied green checkmark
        self._check_t = 0.0   # 0..1 progressive checkmark stroke draw
        self._phase = "idle"  # "idle", "in", "hold", "out"
        self._hold_ms = 0
        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(16)
        self._anim_timer.timeout.connect(self._on_anim_tick)
        self._label_txt = _tr("hex_copy")
        f_lbl = QFont(self.font())
        f_lbl.setPointSize(8)
        f_lbl.setBold(False)
        self._font = f_lbl
        fm = QFontMetrics(f_lbl)
        txt_w = fm.horizontalAdvance(self._label_txt)
        self.setFixedSize(max(56, int(txt_w + 28)), 26)
        self.setAutoDefault(False)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFlat(True)
        self.setStyleSheet("QPushButton { background: transparent; border: none; padding: 0px; }")
        self.setToolTip(_tr("hex_copy"))

    def set_dark(self, is_dark):
        self._is_dark = bool(is_dark)
        self.update()

    def trigger_copied(self):
        self._phase = "in"
        self._hold_ms = 0
        self._check_t = 0.0
        self.setToolTip(_tr("hex_copied"))
        if not self._anim_timer.isActive():
            self._anim_timer.start()
        self.update()

    def _on_anim_tick(self):
        # Simple 150ms cross-fade animation (timer interval = 16ms -> ~0.107 per tick)
        step = 16.0 / 150.0
        if self._phase == "in":
            self._state_t = min(1.0, self._state_t + step)
            if self._state_t >= 1.0:
                self._phase = "hold"
                self._hold_ms = 0
        elif self._phase == "hold":
            self._hold_ms += 16
            if self._hold_ms >= 450:
                self._phase = "out"
        elif self._phase == "out":
            self._state_t = max(0.0, self._state_t - step)
            if self._state_t <= 0.0:
                self._phase = "idle"
                self.setToolTip(_tr("hex_copy"))
                self._anim_timer.stop()
        self.update()

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super(_CopyIconButton, self).enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super(_CopyIconButton, self).leaveEvent(event)

    def mousePressEvent(self, event):
        self._pressed = True
        self.update()
        super(_CopyIconButton, self).mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self._pressed = False
        self.update()
        super(_CopyIconButton, self).mouseReleaseEvent(event)

    @staticmethod
    def _lerp_col(c0, c1, t):
        t = max(0.0, min(1.0, t))
        return QColor(
            int(round(c0.red() + (c1.red() - c0.red()) * t)),
            int(round(c0.green() + (c1.green() - c0.green()) * t)),
            int(round(c0.blue() + (c1.blue() - c0.blue()) * t)),
            int(round(c0.alpha() + (c1.alpha() - c0.alpha()) * t)),
        )

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        if not self.isEnabled():
            p.setOpacity(0.45)

        inset = 1.6 if self._pressed else 0.8
        rect = QRectF(inset, inset, float(self.width()) - inset * 2.0, float(self.height()) - inset * 2.0)

        if self._is_dark:
            idle_bg = QColor("#4d4d52") if self._hovered else QColor("#3c3c40")
            idle_bd = QColor("#68686e") if self._hovered else QColor("#4e4e54")
            idle_fg = QColor("#f0f0f0")
            ok_bg = QColor("#2e7d52")
            ok_bd = QColor("#4e9e70")
        else:
            idle_bg = QColor("#d6d6da") if self._hovered else QColor("#e4e4e8")
            idle_bd = QColor("#a8a8ae") if self._hovered else QColor("#c6c6cc")
            idle_fg = QColor("#262626")
            ok_bg = QColor("#2a6f49")
            ok_bd = QColor("#3f8d62")

        bg = self._lerp_col(idle_bg, ok_bg, self._state_t)
        bd = self._lerp_col(idle_bd, ok_bd, self._state_t)
        p.setBrush(bg)
        p.setPen(QPen(bd, 1.0))
        p.drawRoundedRect(rect, 6.0, 6.0)

        # Draw copy label text on the left side
        txt_col = self._lerp_col(idle_fg, QColor("#ffffff"), self._state_t)
        p.setFont(self._font)
        p.setPen(txt_col)
        fm = QFontMetrics(self._font)
        txt_w = float(fm.horizontalAdvance(self._label_txt))
        icon_w = 13.0
        gap = 4.0
        total_w = txt_w + gap + icon_w
        start_x = rect.center().x() - total_w * 0.5
        p.drawText(
            QRectF(start_x, rect.top(), txt_w + 1.0, rect.height()),
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            self._label_txt,
        )
        cx = start_x + txt_w + gap + icon_w * 0.5
        cy = rect.center().y()

        # Draw crisp overlapping-sheets copy icon fading out as state_t -> 1
        if self._state_t < 0.99:
            p.save()
            p.setOpacity(p.opacity() * (1.0 - self._state_t))
            pen = QPen(idle_fg, 1.35)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            # Back sheet (top-left L-shape)
            back = QPainterPath()
            back.moveTo(cx - 1.2, cy - 3.6)
            back.lineTo(cx - 1.2, cy - 4.7)
            back.quadTo(cx - 1.2, cy - 5.6, cx - 0.3, cy - 5.6)
            back.lineTo(cx + 4.3, cy - 5.6)
            back.quadTo(cx + 5.2, cy - 5.6, cx + 5.2, cy - 4.7)
            back.lineTo(cx + 5.2, cy + 1.0)
            back.quadTo(cx + 5.2, cy + 1.9, cx + 4.3, cy + 1.9)
            back.lineTo(cx + 3.0, cy + 1.9)
            p.drawPath(back)
            # Front sheet (rounded rect)
            p.drawRoundedRect(QRectF(cx - 4.9, cy - 2.3, 6.9, 7.9), 1.3, 1.3)
            p.restore()

        # Draw animated checkmark fading/drawing in when copied
        if self._state_t > 0.01:
            p.save()
            p.setOpacity(p.opacity() * self._state_t)
            pen = QPen(QColor("#ffffff"), 2.0)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p0 = QPointF(cx - 4.4, cy + 0.3)
            p1 = QPointF(cx - 1.1, cy + 3.5)
            p2 = QPointF(cx + 4.8, cy - 3.2)
            p.drawPolyline([p0, p1, p2])
            p.restore()

        p.end()


class OklchInputDialog(QDialog):
    """Compact dialog for entering exact OKLCH, synced HEX, and Alpha values."""

    colorApplied = pyqtSignal(tuple)

    def __init__(self, initial_text="", is_dark=True, parent=None):
        super(OklchInputDialog, self).__init__(parent)
        self._is_dark = bool(is_dark)
        self._parsed = None
        self._alpha = 1.0
        self._L = 0.68
        self._C = 0.14
        self._h_rad = 0.45
        self._syncing = False
        self.setWindowTitle(_tr("oklch_input_title"))
        self.setModal(False)
        self.setFixedWidth(340)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)

        row = QHBoxLayout()
        row.setSpacing(8)

        self.preview = PreviewSwatchWidget(self)
        self.preview.set_dark(self._is_dark)
        row.addWidget(self.preview)

        self.edit = QLineEdit(self)
        self.edit.setText(initial_text)
        self.edit.setPlaceholderText("oklch(0.57 0.1768 336.2 / 86.85%)")
        self.edit.textChanged.connect(self._on_text_changed)
        row.addWidget(self.edit, 1)

        self.btn_copy_oklch = _CopyIconButton(self, is_dark=self._is_dark)
        self.btn_copy_oklch.clicked.connect(self._on_copy_oklch)
        row.addWidget(self.btn_copy_oklch)
        lay.addLayout(row)

        hex_row = QHBoxLayout()
        hex_row.setSpacing(8)

        self.hex_lbl = QLabel("HEX", self)
        self.hex_lbl.setFixedWidth(28)
        self.hex_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f_hl = QFont(self.hex_lbl.font())
        f_hl.setPointSize(8)
        f_hl.setBold(True)
        self.hex_lbl.setFont(f_hl)
        hex_row.addWidget(self.hex_lbl)

        self.hex_edit = QLineEdit(self)
        self.hex_edit.setPlaceholderText("#912b64")
        self.hex_edit.textChanged.connect(self._on_hex_changed)
        hex_row.addWidget(self.hex_edit, 1)

        self.btn_copy_hex = _CopyIconButton(self, is_dark=self._is_dark)
        self.btn_copy_hex.clicked.connect(self._on_copy_hex)
        hex_row.addWidget(self.btn_copy_hex)
        lay.addLayout(hex_row)

        self.slider_A = OklabGradientSlider("A", self)
        self.slider_A.setToolTip(_tr("alpha_tip"))
        self.slider_A.valueChanged.connect(self._on_alpha_slider_changed)
        lay.addWidget(self.slider_A)

        self.hint = QLabel(_tr("oklch_input_hint"), self)
        self.hint.setWordWrap(True)
        f_hint = QFont(self.hint.font())
        f_hint.setPointSize(8)
        self.hint.setFont(f_hint)
        lay.addWidget(self.hint)

        btns = QHBoxLayout()
        btns.setSpacing(8)
        btns.addStretch(1)
        self.btn_cancel = QPushButton(_tr("oklch_cancel"), self)
        self.btn_cancel.setAutoDefault(False)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_ok = QPushButton(_tr("oklch_ok"), self)
        self.btn_ok.setDefault(True)
        self.btn_ok.clicked.connect(self._on_accept)
        btns.addWidget(self.btn_cancel)
        btns.addWidget(self.btn_ok)
        lay.addLayout(btns)

        self._apply_style()
        self._on_text_changed(initial_text)
        self.edit.selectAll()
        self.edit.setFocus()

    def _apply_style(self):
        if self._is_dark:
            bg = "#2b2b2b"
            fg = "#ebebeb"
            sub = "#a6a6a6"
            inp_bg = "#1e1e1e"
            bd = "#454545"
            btn_bg = "#3c3c3c"
            ok_bg = "#3b7dd8"
        else:
            bg = "#f5f5f5"
            fg = "#1f1f1f"
            sub = "#666666"
            inp_bg = "#ffffff"
            bd = "#cccccc"
            btn_bg = "#e4e4e4"
            ok_bg = "#2f74d0"
        self.setStyleSheet(
            f"QDialog {{ background: {bg}; color: {fg}; }}"
            f"QLabel {{ color: {sub}; background: transparent; }}"
            f"QLineEdit {{ background: {inp_bg}; color: {fg}; border: 1px solid {bd}; "
            f"border-radius: 7px; padding: 5px 8px; font-size: 12px; }}"
            f"QLineEdit:focus {{ border: 1px solid {ok_bg}; }}"
            f"QPushButton {{ background: {btn_bg}; color: {fg}; border: none; "
            f"border-radius: 7px; padding: 5px 12px; font-size: 12px; }}"
            f"QPushButton:hover {{ opacity: 0.9; }}"
        )
        self.btn_ok.setStyleSheet(
            f"QPushButton {{ background: {ok_bg}; color: #ffffff; border: none; "
            f"border-radius: 7px; padding: 5px 14px; font-weight: bold; font-size: 12px; }}"
        )

    def _format_oklch(self, L, C, h_deg, alpha):
        pct = round(alpha * 100.0, 2)
        if pct >= 99.995:
            return f"oklch({L:.3f} {C:.4f} {h_deg:.1f})"
        pct_str = f"{pct:.2f}".rstrip("0").rstrip(".")
        return f"oklch({L:.3f} {C:.4f} {h_deg:.1f} / {pct_str}%)"

    def _on_text_changed(self, text):
        if self._syncing:
            return
        res = parse_oklch_string(text)
        self._parsed = res
        if res is not None:
            L, C, h_deg, alpha = res
            self._L = L
            self._C = C
            self._h_rad = math.radians(h_deg)
            self._alpha = alpha
            mc = max_chroma_at_L(L, math.cos(self._h_rad), math.sin(self._h_rad))
            col = oklch_to_qcolor(L, min(C, mc), self._h_rad)
            hex_str = f"#{col.red():02x}{col.green():02x}{col.blue():02x}"
            col.setAlphaF(alpha)
            self.preview.set_color(col, valid=True)
            self._syncing = True
            self.hex_edit.setText(hex_str)
            self.slider_A.set_state(L, min(C, mc), self._h_rad, max_c=mc, alpha=alpha)
            self._syncing = False
            self.hint.setText(_tr("oklch_input_hint"))
            self.btn_ok.setEnabled(True)
            self.btn_copy_oklch.setEnabled(True)
            self.btn_copy_hex.setEnabled(True)
        else:
            self.preview.set_color(None, valid=False)
            self.hint.setText(_tr("oklch_input_invalid"))
            self.btn_ok.setEnabled(False)
            self.btn_copy_oklch.setEnabled(False)
            self.btn_copy_hex.setEnabled(False)

    def _on_hex_changed(self, text):
        if self._syncing:
            return
        col = parse_hex_rgb(text)
        if col is not None and col.isValid():
            L, C, h_rad = qcolor_to_oklch(col)
            h_deg = (math.degrees(h_rad) % 360.0) if h_rad is not None else 0.0
            alpha = self._alpha
            self._L = L
            self._C = C
            self._h_rad = math.radians(h_deg)
            self._parsed = (L, C, h_deg, alpha)
            col_a = QColor(col)
            col_a.setAlphaF(alpha)
            self.preview.set_color(col_a, valid=True)
            oklch_str = self._format_oklch(L, C, h_deg, alpha)
            self._syncing = True
            self.edit.setText(oklch_str)
            self.slider_A.set_state(L, C, self._h_rad, alpha=alpha)
            self._syncing = False
            self.hint.setText(_tr("oklch_input_hint"))
            self.btn_ok.setEnabled(True)
            self.btn_copy_oklch.setEnabled(True)
            self.btn_copy_hex.setEnabled(True)
        else:
            self._parsed = None
            self.preview.set_color(None, valid=False)
            self.hint.setText(_tr("hex_input_invalid"))
            self.btn_ok.setEnabled(False)
            self.btn_copy_oklch.setEnabled(False)
            self.btn_copy_hex.setEnabled(False)

    def _on_alpha_slider_changed(self, new_A):
        if self._syncing:
            return
        self._alpha = max(0.0, min(1.0, float(new_A)))
        h_deg = math.degrees(self._h_rad) % 360.0
        self._parsed = (self._L, self._C, h_deg, self._alpha)
        mc = max_chroma_at_L(self._L, math.cos(self._h_rad), math.sin(self._h_rad))
        col = oklch_to_qcolor(self._L, min(self._C, mc), self._h_rad)
        col.setAlphaF(self._alpha)
        self.preview.set_color(col, valid=True)
        self._syncing = True
        self.edit.setText(self._format_oklch(self._L, self._C, h_deg, self._alpha))
        self._syncing = False
        self.hint.setText(_tr("oklch_input_hint"))
        self.btn_ok.setEnabled(True)
        self.btn_copy_oklch.setEnabled(True)
        self.btn_copy_hex.setEnabled(True)

    def _on_copy_oklch(self):
        txt = self.edit.text().strip()
        if not txt:
            return
        app = QApplication.instance()
        cb = app.clipboard() if app is not None else None
        if cb is not None:
            cb.setText(txt)
        self.btn_copy_oklch.trigger_copied()

    def _on_copy_hex(self):
        txt = self.hex_edit.text().strip()
        if not txt:
            return
        app = QApplication.instance()
        cb = app.clipboard() if app is not None else None
        if cb is not None:
            cb.setText(txt)
        self.btn_copy_hex.trigger_copied()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._parsed is not None:
            self.colorApplied.emit(self._parsed)
        super(OklchInputDialog, self).mousePressEvent(event)

    def _on_accept(self):
        if self._parsed is not None:
            self.colorApplied.emit(self._parsed)
            self.accept()

    def result_oklch(self):
        return self._parsed


# ---------------------------------------------------------------------------
# Main Docker Widget
# ---------------------------------------------------------------------------

class OklabColorPickerDocker(DockWidget):

    def __init__(self):
        super(OklabColorPickerDocker, self).__init__()
        self.setObjectName("oklab_color_picker")
        self.setWindowTitle(_tr("title"))

        self._active_target = "fg"
        self._fg_color = QColor("#ff5533")
        self._bg_color = QColor("#ffffff")
        self._prev_color = None
        self._is_dark = True
        self._last_pushed_fg = ""
        self._last_pushed_bg = ""
        self._input_dlg = None

        self._setup_ui()

        self._sync_timer = QTimer(self)
        self._sync_timer.setInterval(250)
        self._sync_timer.timeout.connect(self._poll_krita_colors)
        QTimer.singleShot(0, self._deferred_init)

    def _deferred_init(self):
        self._load_settings()
        self._sync_timer.start()
        for act_name in ("toggle_fg_bg", "reset_fg_bg"):
            try:
                act = Application.action(act_name)
                if act is not None:
                    act.triggered.connect(lambda _c=False: QTimer.singleShot(0, self._poll_krita_colors))
            except Exception:
                pass
        app_inst = QApplication.instance()
        if app_inst is not None:
            app_inst.installEventFilter(self)

    def _setup_ui(self):
        self.root = QWidget(self)
        self.root.setObjectName("OklabPickerRoot")
        vbox = QVBoxLayout(self.root)
        vbox.setContentsMargins(6, 6, 6, 6)
        vbox.setSpacing(1)

        self.canvas_box = QWidget(self.root)
        self.canvas_box.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        box_lay = QVBoxLayout(self.canvas_box)
        box_lay.setContentsMargins(0, 0, 0, 0)
        box_lay.setSpacing(0)

        self.wheel = OklabWheelWidget(self.canvas_box)
        self.wheel.colorChanged.connect(self._on_wheel_color_changed)
        self.wheel.colorCommitted.connect(self._on_wheel_color_committed)
        box_lay.addWidget(self.wheel)

        self.palette_view = OklabPaletteWidget(self.canvas_box)
        self.palette_view.colorChanged.connect(self._on_wheel_color_changed)
        self.palette_view.colorCommitted.connect(self._on_wheel_color_committed)
        self.palette_view.hide()
        box_lay.addWidget(self.palette_view)

        # Top-left shape switcher & Top-right FG/BG rounded-rect swatches
        self.shape_pill = ShapeSwitcherPill(self.canvas_box)
        self.shape_pill.shapeChanged.connect(self._on_shape_changed)
        self.harmony_pill = HarmonySwitcherPill(self.canvas_box)
        self.harmony_pill.harmonyChanged.connect(self._on_harmony_changed)
        self.fg_bg = FgBgControl(self.canvas_box)
        self.fg_bg.targetChanged.connect(self._on_target_changed)
        self.fg_bg.swapRequested.connect(self._on_swap_fg_bg)
        self.fg_bg.prevClicked.connect(self._on_prev_color_clicked)
        self.fg_bg.oklchInputRequested.connect(self._on_oklch_input_requested)
        self.harmony_swatches = HarmonySwatchesWidget(self.canvas_box)
        self.harmony_swatches.swatchClicked.connect(self._on_harmony_swatch_clicked)
        self.harmony_swatches.swatchApplied.connect(self._on_harmony_swatch_applied)

        self.oklch_readout = OklchReadoutWidget(self.canvas_box)
        self.oklch_readout.set_wheel_target(self.wheel)
        self.oklch_toast = OklchCopyToastWidget(self.canvas_box)
        self.oklch_readout.copied.connect(self.oklch_toast.show_message)
        lang_dict = TRANSLATIONS.get(_detect_lang(), TRANSLATIONS["en"])
        self.oklch_readout.set_texts(
            lang_dict.get("copy_tip", TRANSLATIONS["en"]["copy_tip"]),
            lang_dict.get("copied_oklch", TRANSLATIONS["en"]["copied_oklch"]),
            lang_dict.get("copied_hex", TRANSLATIONS["en"]["copied_hex"]),
        )

        vbox.addWidget(self.canvas_box, 1)

        self.slider_L = OklabGradientSlider("L", self.root)
        self.slider_L.valueChanged.connect(self._on_L_slider_changed)
        self.slider_L.valueCommitted.connect(self._on_slider_committed)
        vbox.addWidget(self.slider_L, 0)

        self.slider_C = OklabGradientSlider("C", self.root)
        self.slider_C.valueChanged.connect(self._on_C_slider_changed)
        self.slider_C.valueCommitted.connect(self._on_slider_committed)
        vbox.addWidget(self.slider_C, 0)

        self.history_bar = ColorHistoryBar(self.root)
        self.history_bar.colorSelected.connect(self._on_history_selected)
        self.history_bar.historyCleared.connect(self._save_settings)
        vbox.addWidget(self.history_bar, 0)

        self.setWidget(self.root)
        self._apply_theme()
        QTimer.singleShot(0, self._position_overlays)

    def _detect_dark(self):
        app = QApplication.instance()
        pal = app.palette() if app is not None else self.palette()
        return pal.color(QPalette.ColorRole.Window).lightness() < 128

    def changeEvent(self, event):
        super(OklabColorPickerDocker, self).changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.ApplicationPaletteChange):
            self._apply_theme()

    def _apply_theme(self):
        self._is_dark = self._detect_dark()
        self.wheel.set_dark(self._is_dark)
        self.palette_view.set_dark(self._is_dark)
        self.shape_pill.set_dark(self._is_dark)
        self.harmony_pill.set_dark(self._is_dark)
        self.fg_bg.set_dark(self._is_dark)
        self.harmony_swatches.set_dark(self._is_dark)
        self.history_bar.set_dark(self._is_dark)
        self.oklch_readout.set_dark(self._is_dark)
        if hasattr(self, "oklch_toast"):
            self.oklch_toast.set_dark(self._is_dark)
        self.slider_L.set_dark(self._is_dark)
        self.slider_C.set_dark(self._is_dark)
        if self._is_dark:
            tt_bg, tt_fg, tt_bd = "#2b2b2e", "#f0f0f0", "#4a4a50"
        else:
            tt_bg, tt_fg, tt_bd = "#f8f8fa", "#1e1e1e", "#c6c6cc"
        self.root.setStyleSheet(
            f"QToolTip {{ background-color: {tt_bg}; color: {tt_fg}; border: 1px solid {tt_bd}; padding: 3px 6px; border-radius: 4px; }}"
        )

    def _position_overlays(self):
        if hasattr(self, "shape_pill") and hasattr(self, "canvas_box"):
            self.shape_pill.adjustSize()
            self.shape_pill.move(0, 2)
            self.shape_pill.raise_()
        if hasattr(self, "harmony_pill") and hasattr(self, "shape_pill") and hasattr(self, "canvas_box"):
            is_pal = self.palette_view.isVisible()
            self.harmony_pill.setVisible(not is_pal)
            if not is_pal:
                self.harmony_pill.adjustSize()
                self.harmony_pill.move(0, self.shape_pill.y() + self.shape_pill.height() + 4)
                self.harmony_pill.raise_()
        if hasattr(self, "fg_bg") and hasattr(self, "canvas_box"):
            self.fg_bg.move(max(4, self.canvas_box.width() - self.fg_bg.width() - 4), 4)
            self.fg_bg.raise_()
        if hasattr(self, "harmony_swatches") and hasattr(self, "fg_bg") and hasattr(self, "canvas_box"):
            is_pal = self.palette_view.isVisible()
            show_sw = (not is_pal) and (self.wheel._harmony in ("comp", "analogous"))
            self.harmony_swatches.setVisible(show_sw)
            if show_sw:
                self.harmony_swatches.move(
                    max(4, self.canvas_box.width() - self.harmony_swatches.width() - 6),
                    self.fg_bg.y() + self.fg_bg.height() + 3,
                )
                self.harmony_swatches.raise_()
        if hasattr(self, "oklch_readout") and hasattr(self, "canvas_box"):
            is_pal = self.palette_view.isVisible()
            self.oklch_readout.set_horizontal(is_pal)
            if is_pal:
                self.oklch_readout.move(0, self.shape_pill.y() + self.shape_pill.height() + 2)
                if hasattr(self, "oklch_toast"):
                    self.oklch_toast.move(
                        min(self.canvas_box.width() - 120, self.oklch_readout.x() + self.oklch_readout.width() + 4),
                        self.oklch_readout.y() + 1,
                    )
                    self.oklch_toast.raise_()
            else:
                self.oklch_readout.move(2, max(4, self.canvas_box.height() - self.oklch_readout.height() - 4))
                if hasattr(self, "oklch_toast"):
                    self.oklch_toast.move(
                        self.oklch_readout.x(),
                        max(2, self.oklch_readout.y() - self.oklch_toast.height() - 2),
                    )
                    self.oklch_toast.raise_()
            self.oklch_readout.raise_()

    def resizeEvent(self, event):
        super(OklabColorPickerDocker, self).resizeEvent(event)
        self._position_overlays()

    def showEvent(self, event):
        super(OklabColorPickerDocker, self).showEvent(event)
        self._apply_theme()
        self._position_overlays()

    def canvasChanged(self, canvas):
        self._apply_theme()
        self._poll_krita_colors()

    def _load_settings(self):
        shape = Application.readSetting("", "oklabPickerShape", "triangle")
        if shape not in ("triangle", "square", "circle", "palette"):
            shape = "triangle"
        self.shape_pill.set_shape(shape)
        self._apply_shape_mode(shape)
        harmony = Application.readSetting("", "oklabPickerHarmony", "mono")
        if harmony not in ("mono", "comp", "analogous"):
            harmony = "mono"
        self.harmony_pill.set_harmony(harmony)
        self.wheel.set_harmony(harmony)
        self._update_harmony_swatches()

        raw_hist = Application.readSetting("", "oklabPickerHistory", "")
        if raw_hist:
            try:
                lst = json.loads(raw_hist)
                if isinstance(lst, list):
                    self.history_bar.set_history(lst)
            except Exception:
                pass

    def _save_settings(self):
        cur_shape = "palette" if self.palette_view.isVisible() else self.wheel._shape
        Application.writeSetting("", "oklabPickerShape", cur_shape)
        Application.writeSetting("", "oklabPickerHarmony", self.wheel._harmony)
        try:
            Application.writeSetting("", "oklabPickerHistory", json.dumps(self.history_bar.get_history_hex()))
        except Exception:
            pass

    def _active_view(self):
        win = Application.activeWindow()
        if win is not None:
            return win.activeView()
        return None

    def _qcolor_to_managed(self, col, view):
        canvas = view.canvas() if view else None
        if canvas is not None:
            mc = ManagedColor.fromQColor(col, canvas)
            if mc is not None:
                return mc
        return ManagedColor.fromQColor(col)

    def _managed_to_qcolor(self, mc, view):
        if mc is None:
            return None
        canvas = view.canvas() if view else None
        if canvas is not None:
            c = mc.colorForCanvas(canvas)
            if c.isValid():
                return c
        return None

    def _apply_to_krita(self, col, target):
        view = self._active_view()
        if view is None:
            return
        mc = self._qcolor_to_managed(col, view)
        if mc is None:
            return
        if target == "bg":
            self._last_pushed_bg = col.name().lower()
            view.setBackGroundColor(mc)
        else:
            self._last_pushed_fg = col.name().lower()
            view.setForeGroundColor(mc)
            if hasattr(view, "setPaintingOpacity"):
                try:
                    view.setPaintingOpacity(max(0.0, min(1.0, float(col.alphaF()))))
                except Exception:
                    pass

    def _poll_krita_colors(self):
        if not self.isVisible():
            return
        if self._detect_dark() != self._is_dark:
            self._apply_theme()
        if (
            self.wheel._drag_mode is not None
            or self.wheel._hue_timer.isActive()
            or self.slider_L._dragging
            or self.slider_C._dragging
            or self.slider_L._smooth_timer.isActive()
            or self.slider_C._smooth_timer.isActive()
            or self.slider_L._commit_timer.isActive()
            or self.slider_C._commit_timer.isActive()
        ):
            return
        view = self._active_view()
        if view is None:
            return
        fg = self._managed_to_qcolor(view.foregroundColor(), view)
        bg = self._managed_to_qcolor(view.backgroundColor(), view)
        changed = False
        if fg is not None and fg.name().lower() != self._fg_color.name().lower():
            prev_a = self._fg_color.alphaF()
            self._fg_color = QColor(fg)
            self._fg_color.setAlphaF(prev_a)
            if self._active_target == "fg":
                self.wheel.set_qcolor(self._fg_color)
                self._sync_readout_from_qcolor(self._fg_color)
            changed = True
        if hasattr(view, "paintingOpacity"):
            try:
                op = max(0.0, min(1.0, float(view.paintingOpacity())))
                if abs(op - self._fg_color.alphaF()) > 0.005:
                    self._fg_color.setAlphaF(op)
                    if self._active_target == "fg":
                        self.wheel._alpha = op
                        self._sync_readout_from_qcolor(self._fg_color)
                    changed = True
            except Exception:
                pass
        if bg is not None and bg.name().lower() != self._bg_color.name().lower():
            prev_ba = self._bg_color.alphaF()
            self._bg_color = QColor(bg)
            self._bg_color.setAlphaF(prev_ba)
            if self._active_target == "bg":
                self.wheel.set_qcolor(self._bg_color)
                self._sync_readout_from_qcolor(self._bg_color)
            changed = True
        if changed:
            self.fg_bg.set_colors(self._fg_color, self._bg_color)

    def _apply_shape_mode(self, shape_id):
        cur_sz = self.size()
        is_pal = shape_id == "palette"
        self.wheel.setVisible(not is_pal)
        self.palette_view.setVisible(is_pal)
        self.slider_L.setVisible(not is_pal)
        self.slider_C.setVisible(not is_pal)
        if not is_pal:
            cur_col = self._bg_color if self._active_target == "bg" else self._fg_color
            if cur_col is not None and cur_col.isValid():
                self.wheel.set_qcolor(cur_col)
            self.wheel.set_shape(shape_id)
            if hasattr(self, "slider_C"):
                self._sync_readout_and_sliders(self.wheel._L, self.wheel._C, self.wheel._hue, alpha=self.wheel._alpha)
        self._position_overlays()
        if self.isFloating() and self.size() != cur_sz:
            self.resize(cur_sz)

    def _update_harmony_swatches(self):
        if not hasattr(self, "harmony_swatches"):
            return
        angs = self.wheel.secondary_hues()
        cols = []
        for ang in angs:
            mc = max_chroma_at_L(self.wheel._L, math.cos(ang), math.sin(ang))
            c = min(self.wheel._C, mc)
            qc = oklch_to_qcolor(self.wheel._L, c, ang)
            qc.setAlphaF(self.wheel._alpha)
            cols.append(qc)
        self.harmony_swatches.set_colors(cols)
        self._position_overlays()

    def _on_harmony_swatch_applied(self, _idx, col):
        qc = QColor(col)
        self.wheel.set_qcolor(qc)
        self._on_wheel_color_changed(qc)
        self._on_wheel_color_committed(qc)

    def _on_harmony_swatch_clicked(self, idx, col):
        self._capture_prev_color_if_needed()
        prev_cur = QColor(self._bg_color if self._active_target == "bg" else self._fg_color)
        qc = QColor(col)
        if self._active_target == "bg":
            self._bg_color = qc
        else:
            self._fg_color = qc
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        cols = list(self.harmony_swatches._colors)
        if 0 <= idx < len(cols):
            cols[idx] = prev_cur
            self.harmony_swatches.set_colors(cols)
        self.harmony_swatches.set_active_idx(-1)
        self._apply_to_krita(qc, self._active_target)

    def _on_harmony_changed(self, harmony_id):
        self.wheel.set_harmony(harmony_id)
        self.harmony_swatches.set_active_idx(-1)
        self._update_harmony_swatches()
        self._save_settings()

    def _on_shape_changed(self, shape_id):
        self._apply_shape_mode(shape_id)
        self._save_settings()

    def _sync_readout_and_sliders(self, L, C, h_rad, alpha=None):
        if alpha is None:
            alpha = self.wheel._alpha
        mc = self.wheel.max_chroma_for_shape(L)
        self.oklch_readout.set_oklch(L, C, h_rad, max_c=mc, alpha=alpha)
        self.slider_L.set_state(L, C, h_rad, alpha=alpha)
        self.slider_C.set_state(L, C, h_rad, max_c=mc, alpha=alpha)
        if hasattr(self, "harmony_swatches"):
            self.harmony_swatches.set_active_idx(-1)
            self._update_harmony_swatches()
        else:
            self._position_overlays()

    def _sync_readout_from_qcolor(self, col):
        L, C, h = qcolor_to_oklch(col)
        h_eff = h if h is not None else self.wheel._hue
        qc = QColor(col)
        alpha = qc.alphaF() if qc.isValid() else self.wheel._alpha
        self._sync_readout_and_sliders(L, C, h_eff, alpha=alpha)

    def _on_L_slider_changed(self, new_L):
        self._capture_prev_color_if_needed()
        h = self.wheel._hue
        mc = self.wheel.max_chroma_for_shape(new_L)
        self.wheel._L = max(0.0, min(1.0, float(new_L)))
        self.wheel._C = min(self.wheel._C, mc)
        self.wheel.update()
        col = self.wheel.current_qcolor()
        if self._active_target == "bg":
            self._bg_color = QColor(col)
        else:
            self._fg_color = QColor(col)
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        self.oklch_readout.set_oklch(self.wheel._L, self.wheel._C, h, max_c=mc, alpha=self.wheel._alpha)
        self.slider_C.set_state(self.wheel._L, self.wheel._C, h, max_c=mc, alpha=self.wheel._alpha)
        self.harmony_swatches.set_active_idx(-1)
        self._update_harmony_swatches()
        self._apply_to_krita(col, self._active_target)

    def _on_C_slider_changed(self, new_C):
        self._capture_prev_color_if_needed()
        h = self.wheel._hue
        mc = self.wheel.max_chroma_for_shape(self.wheel._L)
        self.wheel._C = max(0.0, min(mc, float(new_C)))
        self.wheel.update()
        col = self.wheel.current_qcolor()
        if self._active_target == "bg":
            self._bg_color = QColor(col)
        else:
            self._fg_color = QColor(col)
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        self.oklch_readout.set_oklch(self.wheel._L, self.wheel._C, h, max_c=mc, alpha=self.wheel._alpha)
        self.slider_L.set_state(self.wheel._L, self.wheel._C, h, alpha=self.wheel._alpha)
        self.harmony_swatches.set_active_idx(-1)
        self._update_harmony_swatches()
        self._apply_to_krita(col, self._active_target)

    def _apply_oklch_result(self, res):
        if res is None:
            return
        L, C, h_deg, alpha = res
        self._capture_prev_color_if_needed()
        h_rad = math.radians(h_deg)
        mc = max_chroma_at_L(L, math.cos(h_rad), math.sin(h_rad))
        C_clamped = min(C, mc)
        self.wheel._L = L
        self.wheel._C = C_clamped
        self.wheel._hue = h_rad
        self.wheel._alpha = alpha
        self.wheel._ensure_cusp()
        self.wheel.update()
        col = self.wheel.current_qcolor()
        if self._active_target == "bg":
            self._bg_color = QColor(col)
        else:
            self._fg_color = QColor(col)
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        self._sync_readout_and_sliders(L, C_clamped, h_rad, alpha=alpha)
        self._apply_to_krita(col, self._active_target)
        self.history_bar.push_color(col)
        self._save_settings()

    def _on_oklch_input_requested(self):
        if self._input_dlg is not None:
            try:
                self._input_dlg.close()
                self._input_dlg.deleteLater()
            except Exception:
                pass
            self._input_dlg = None
        init_txt = self.oklch_readout.formatted_oklch()
        dlg = OklchInputDialog(initial_text=init_txt, is_dark=self._is_dark, parent=self)
        dlg.colorApplied.connect(self._apply_oklch_result)
        self._input_dlg = dlg
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def _on_slider_committed(self, _val):
        col = self._bg_color if self._active_target == "bg" else self._fg_color
        self.history_bar.push_color(col)
        self._save_settings()

    def _on_target_changed(self, target):
        self._clear_prev_color()
        self._active_target = target
        col = self._bg_color if target == "bg" else self._fg_color
        self.wheel.set_qcolor(col)
        self._sync_readout_from_qcolor(col)

    def _on_swap_fg_bg(self):
        self._fg_color, self._bg_color = QColor(self._bg_color), QColor(self._fg_color)
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        self._apply_to_krita(self._fg_color, "fg")
        self._apply_to_krita(self._bg_color, "bg")
        cur_c = self._bg_color if self._active_target == "bg" else self._fg_color
        self.wheel.set_qcolor(cur_c)
        self._sync_readout_from_qcolor(cur_c)

    def _capture_prev_color_if_needed(self):
        if self._prev_color is None:
            cur = self._bg_color if self._active_target == "bg" else self._fg_color
            self._prev_color = QColor(cur)
            self.fg_bg.set_prev_color(self._prev_color)

    def _clear_prev_color(self):
        if self._prev_color is not None:
            self._prev_color = None
            self.fg_bg.set_prev_color(None)

    def _on_prev_color_clicked(self, col):
        self.wheel.set_qcolor(col)
        self._on_wheel_color_changed(col)

    def eventFilter(self, obj, event):
        if self._input_dlg is not None and self._input_dlg.isVisible():
            if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                in_dlg = (obj == self._input_dlg) or (isinstance(obj, QWidget) and self._input_dlg.isAncestorOf(obj))
                in_docker = (obj == self) or (isinstance(obj, QWidget) and self.isAncestorOf(obj))
                if in_docker and not in_dlg:
                    res = self._input_dlg.result_oklch()
                    if res is not None:
                        self._apply_oklch_result(res)
                    self._input_dlg.accept()
        if self._prev_color is not None:
            et = event.type()
            if et in (QEvent.Type.MouseButtonPress, QEvent.Type.TabletPress):
                is_stroke = True
                if et == QEvent.Type.MouseButtonPress and event.button() != Qt.MouseButton.LeftButton:
                    is_stroke = False
                if is_stroke and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
                    try:
                        cls_name = obj.metaObject().className()
                        if ("Canvas" in cls_name or "KisOpenGL" in cls_name or "KisQPainter" in cls_name) and not self.isAncestorOf(obj):
                            self._clear_prev_color()
                    except Exception:
                        pass
        et_k = event.type()
        if et_k in (QEvent.Type.KeyPress, QEvent.Type.ShortcutOverride) and not event.isAutoRepeat():
            if event.key() in (Qt.Key.Key_X, Qt.Key.Key_D):
                QTimer.singleShot(0, self._poll_krita_colors)
        return super(OklabColorPickerDocker, self).eventFilter(obj, event)

    def _on_wheel_color_changed(self, col):
        self._capture_prev_color_if_needed()
        if self._active_target == "bg":
            self._bg_color = QColor(col)
        else:
            self._fg_color = QColor(col)
        self.fg_bg.set_colors(self._fg_color, self._bg_color)
        if self.palette_view.isVisible():
            self._sync_readout_from_qcolor(col)
        else:
            self._sync_readout_and_sliders(self.wheel._L, self.wheel._C, self.wheel._hue)
        self._apply_to_krita(col, self._active_target)

    def _on_wheel_color_committed(self, col):
        self.history_bar.push_color(col)
        self._save_settings()

    def _on_history_selected(self, col):
        self.wheel.set_qcolor(col)
        self._on_wheel_color_changed(col)
