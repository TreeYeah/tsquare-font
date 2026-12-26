# 词方 Tsquare

> 把任意英文单词自动折成方块字的开源 OpenType 字体系统
> An open-source OpenType typeface system that automatically folds English words into square blocks.

![词方 Tsquare Cover](./assets/cover.png)

## 简介 / Overview

**词方 Tsquare** 是一个做来好玩、但在字形工程上认真打磨的实验性开源字族。无需任何插件、输入法或脚本，装上字体后在 Word、PPT、WPS、设计软件或网页里正常输入英文，OpenType 引擎就会把每个单词实时折叠成类似汉字结构的方块字。

Built purely with OpenType GSUB lookups and parametric geometry, **Tsquare** folds standard Latin words into cohesive square word-blocks as you type in Microsoft Word, macOS, browsers, and design tools.

- **一键下载字体**：前往本仓库 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 下载最新 `Tsquare-v5.5.zip`（含桌面 `.ttf` 与网页 `.woff`）。
- **在线试打体验**：直接在浏览器访问 [在线试打页 (GitHub Pages)](https://treeyeah.github.io/tsquare-font/)（本地也可直接双击根目录 `index.html` 打开）。

---

## 字族与字重 / Families & Weights

全系列包含两套风格截然不同、独立参数化绘制的字族，各含 `Regular (400)` 与 `Bold (700)` 两个字重：

| 字族名称 | 英文名 | 风格特征 | 推荐搭配中文字体 |
| :--- | :--- | :--- | :--- |
| **词方刻本** | `Tsquare Press` | 雕版书卷感，有机笔锋对比与温润起收笔 | 思源宋体 `Noto Serif SC` / 霞鹜文楷 |
| **词方尺规** | `Tsquare Metric` | 现代无衬线，标志性 18° / 14° 尺规斜切终端 | 思源黑体 `Noto Sans SC` / 苹方 / 微软雅黑 |

---

## 核心特性 / Features

- **19,920 参数化独立字形，绝非生硬拉伸**：每个字母在不同长宽比槽位（窄长、正方、宽扁、全包围、半包围）均通过参数引擎实时重算笔画粗细与结构比例。
- **默认词内均等字重（可选字重递减引导）**：默认采用清爽均衡的词内等粗视觉结构，长文排版灰度统一耐看；同时提供 OpenType 风格集 **`ss04`**，一键切换为从重到轻的渐进阅读引导模式。
- **智能长词分字**：内置 400+ 条无冲突英语常见词根词缀与高频复合词规则，全面支持**大写驼峰自动分字**（如 `OpenType`、`HeliFoli`、`GitHub`），未命中词表时自动采用“前轻后重”通用算法切分。
- **保留大小写与缩略词语义**：区分普通词与全大写缩写（如 `us / US`、`it / IT`、`ai / AI`），自然适配 `I'm`、`don't`、`you're`、`'cause` 等常见缩略形式，以及数字与常用标点。
- **开箱即用**：核心折叠逻辑同时注册在 `ccmp / rclt / liga / calt` 特性中，Word 与现代浏览器无需手动开启高级排版开关即可自动生效。

---

## 安装与使用 / Installation & Usage

### 1. 桌面端安装（Windows / macOS）
1. 下载 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 压缩包，或进入 `fonts/ttf/` 目录获取 4 个 `.ttf` 文件。
2. **Windows**：全选 4 个 `.ttf` 文件 → 右键 → 选择「为所有用户安装」（或「安装」）。安装后重启 Word / WPS / 设计软件即可在字体列表中找到 `Tsquare Press` 与 `Tsquare Metric`。
3. **macOS**：双击 4 个 `.ttf` 文件，在「字体册」中点击安装即可。

### 2. 网页嵌入（CSS `@font-face`）
直接引入 `fonts/webfonts/` 下的 `.woff` 文件（所有现代浏览器默认开启 OpenType 自动折叠）：

```css
@font-face {
  font-family: "Tsquare Press";
  src: url("./fonts/webfonts/TsquarePress-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Metric";
  src: url("./fonts/webfonts/TsquareMetric-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

.tsquare-serif {
  font-family: "Tsquare Press", "Noto Serif SC", serif;
}

.tsquare-sans {
  font-family: "Tsquare Metric", "Noto Sans SC", sans-serif;
}
```

### 3. 可选 OpenType 风格集（Stylistic Sets）
- **默认**：词内均等字重（视觉干净均衡）、多字长词块间紧致连贯、中式方格标点风格
- `ss01`：开启长词块间行楷短挑引带（Calligraphic Flick）
- `ss02`：开启长词块间底部弧形连线（Under-Tie）
- `ss03`：切换为紧凑西文标点与词距风格
- **`ss04`：开启词内字重递减引导（Progressive Intra-Word Weight Decay），首字重、尾字轻强化读序引导，保留全大写加粗区分**

```css
/* 示例：在网页中开启可选的词内字重递减引导模式 */
.tsquare-decay {
  font-feature-settings: "ss04" 1;
}
```

> 在 Microsoft Word 中也可通过「字体 → 高级 → 样式集 → 选择样式集 4」开启字重递减引导模式；在 Figma / Illustrator / Photoshop 中可在 OpenType 面板勾选 Stylistic Set 4。

---

## 仓库目录结构 / Repository Structure

```text
.
├── assets/             # 项目展示封面图
├── fonts/
│   ├── ttf/            # 桌面端字体（Word / WPS / PPT / 设计软件）
│   └── webfonts/       # 网页端字体（.woff）
├── src/                # 字体参数化生成与 OpenType 编译源码（Python）
├── index.html          # 零依赖交互试打网页（支持 GitHub Pages）
├── OFL.txt             # SIL Open Font License 1.1 协议全文
└── README.md
```

---

## 从源码编译 / Build from Source

本项目字体完全由 Python 参数化几何引擎生成，欢迎修改笔画参数、调整分字词根表或二次创作：

```bash
pip install -r src/requirements.txt
python src/build_fangkuai_font.py
```

编译完成后，4 款 `.ttf` 与 `.woff` 文件将自动输出至 `fonts/ttf/` 与 `fonts/webfonts/`。

---

## 开源协议 / License

本项目采用 **[SIL Open Font License 1.1](./OFL.txt)** 开源许可发布：
- 允许免费用于个人及商业项目、嵌入网页或应用、修改源码并衍生二次创作。
- 不可单独将字体文件本身打包售卖；任何修改衍生版本须继续以 SIL OFL 1.1 协议发布。

---

## 致谢 / Credits

由 **HeliFoli** 发起创意与审美指导，联合 **Gemini Neon** 共同完成参数化字形引擎、OpenType 分词规则及发布宣传片制作。
