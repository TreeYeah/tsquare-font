# 词方 Tsquare

> 把任意英文单词自动折成方块字的开源 OpenType 字体系统
> An open-source OpenType typeface system that automatically folds English words into square blocks.

![词方 Tsquare Cover](./assets/cover.png)

## 简介 / Overview

**词方 Tsquare** 是一个做来好玩的开源英文字族。无需任何插件、输入法或脚本，装上字体后在 Word、PPT、WPS、设计软件或网页里正常输入英文，就能把每个单词实时折成类似汉字结构的方块字。

A playful open-source OpenType typeface that folds standard English words into square blocks as you type in Word, macOS, browsers, and design tools.

- **一键下载字体**：前往本仓库 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 下载最新 **`Tsquare-v7.2.zip`**（完整包含 4 字族 8 款桌面 `.ttf` 与网页 `.woff`）。
- **在线试打体验**：直接在浏览器访问 [在线试打页 (GitHub Pages)](https://treeyeah.github.io/tsquare-font/)（本地也可直接双击根目录 `index.html` 打开）。

---

## 四大字族与字重 / Families & Weights

`v7.2` 全系列包含 **4 套**风格截然不同、独立参数化绘制的字族，各含 `Regular (400)` 与 `Bold (700)` 两个字重（共 8 款字体）：

| 字族名称 | 英文名 | 风格特征 | 推荐搭配中文字体 |
| :--- | :--- | :--- | :--- |
| **词方刻本** | `Tsquare Press` | 雕版书卷感，有机笔锋对比与温润起收笔 | 思源宋体 `Noto Serif SC` / 霞鹜文楷 |
| **词方尺规** | `Tsquare Metric` | 现代无衬线，标志性 18° / 14° 尺规斜切终端 | 思源黑体 `Noto Sans SC` / 苹方 / 微软雅黑 |
| **词方圆衬** | `Tsquare Slab` | 温润圆角木刻粗衬线，圆融饱满、自带手作温度 | 幼圆 / 思源柔黑 / 苹方 |
| **词方刊本** | `Tsquare Roman` | 极高反差现代 Didone 衬线，发丝横笔与优雅水滴终端 | 思源宋体 `Noto Serif SC` / 宋体 |

![词方 Tsquare 四字族对比](./assets/specimen_4families.png)

---

## 核心特性 / Features

- **24,690 参数化独立字形，绝非生硬拉伸**：每个字母在不同长宽比槽位（窄长、正方、宽扁、全包围 `O`、三面包围 `U`、半包围 `C/F/G/L/H/M/P`、双层嵌套包围 `F+L[XX]` / `C+L[XX]`、`F/C/L` 内窄 `I` 单排比例槽，以及「左 + 中叠 + 右」三栏双联槽 `X | D/D | Y`）均通过参数引擎实时重算笔画粗细与结构比例；`FLAT / FLOW / CLAP / CLUE` 自动触发「厂/匚 + 𠃊」双层兜底结构，`FIND / FILM / LIFE / CITY` 自动触发窄 `I` 引导的横向单排布局，`KEEP / FEEL / TREE / SEED / PASS` 自动触发左中右双联叠字（自动避让 `OO` 防误读为数字 `8`），`FROM` 采用专属 `F[RO/M]` 匀称构形，`P`（2–4 字母）采用「尸 / 户」式半包围，`U`（2–3 字母）采用「凶 / 函」式三面包围。
- **默认词内等粗 + 四大实用风格集（`ss01` / `ss02` / `ss03` / `ss04`）**：默认采用清爽均衡的词内均等字重、适中词距与全大写加粗语义区分；提供 `ss01`（首重尾轻渐进字重引导）、`ss02`（极小词距中文密排）、`ss03`（取消全大写单词加粗，统一大小写字重）与 `ss04`（取消 `O` 外框全包围与 `U` 底部包围，改用左右结构），四种风格集支持任意叠加组合。
- **词根词缀 + 英语正字法音节双层分字**：支持**大写驼峰自动分字**（`OpenType`、`HeliFoli`、`GitHub`）、440+ 条强词根词缀、公制单位与重音辅音后缀归并规则（`kilogram -> KILO+GRAM`、`innovation -> INNO+VATION`、`imagination -> IMAGI+NATION`、`negative -> NEGA+TIVE`、`education -> EDU+CATION`、`possibility -> POSSI+BILITY`），未命中词表时自动进入**正字法音节切分层**（`VC | CV`、`V | CV`、`GH / TCH / CK` 韵尾与三辅音起首保护），将长词自然拆为顺口音节块（如 `imagine -> IMA+GINE`、`daughter -> DAUGH+TER`、`spaghetti -> SPA+GHETTI`、`chocolate -> CHOCO+LATE`）。
- **高反差大小写与缩略词语义**：以黑体级字重反差清晰区分普通词与全大写缩写（如 `us / US`、`it / IT`、`ai / AI`、`api / API`），自然适配 `I'm`、`don't`、`you're`、`'cause` 等常见缩略形式，以及数字与常用标点。
- **开箱即用**：核心折叠逻辑同时注册在 `ccmp / rclt / liga / calt` 特性中，Word 与现代浏览器无需手动开启高级排版开关即可自动生效。

---

## 安装与使用 / Installation & Usage

### 1. 桌面端安装（Windows / macOS）
1. 下载 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 中的 `Tsquare-v7.2.zip`，或进入 `fonts/ttf/` 目录获取 8 个 `.ttf` 文件。
2. **Windows**：全选 8 个 `.ttf` 文件 → 右键 → 选择「为所有用户安装」（或「安装」）。安装后重启 Word / WPS / 设计软件即可在字体列表中找到 `Tsquare Press`、`Tsquare Metric`、`Tsquare Slab` 与 `Tsquare Roman`。
3. **macOS**：双击 `.ttf` 文件，在「字体册」中点击安装即可。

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

@font-face {
  font-family: "Tsquare Slab";
  src: url("./fonts/webfonts/TsquareSlab-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Roman";
  src: url("./fonts/webfonts/TsquareRoman-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

.tsquare-press  { font-family: "Tsquare Press",  "Noto Serif SC", serif; }
.tsquare-metric { font-family: "Tsquare Metric", "Noto Sans SC",  sans-serif; }
.tsquare-slab   { font-family: "Tsquare Slab",   "Noto Sans SC",  sans-serif; }
.tsquare-roman  { font-family: "Tsquare Roman",  "Noto Serif SC", serif; }
```

### 3. 可选 OpenType 风格集（Stylistic Sets）
- **默认**：词内均等字重、多字长词块间紧致连贯、全大写缩写加粗区分、适中词距，搭配英文实心句点（`.`）与中式直角引号（`「」`）
- **`ss01`**：开启词内字重递减引导（Progressive Intra-Word Weight Decay），首字重、尾字轻强化读序引导
- **`ss02`**：开启极小词距中文密排（Chinese-Grid Tight Spacing），将词间空格压缩至与汉字字距等齐，呈现纯粹连续的中文方块字阵列感
- **`ss03`**：开启大小写等粗（Uniform Case Weight），关闭全大写单词的自动加粗，使全大写与普通词保持一致字重（可与 `ss01` / `ss02` / `ss04` 自由叠加）
- **`ss04`**：开启 O/U 不包围（Non-Enclosed O & U），取消 `O` 的外框全包围（`ONE / OVER / OTHER / ORANGE`）与 `U` 的底部三面包围（`UP / US / USE / URL`），统一改为清爽的左右结构

```css
/* 示例：按需组合开启字重递减（ss01）、中文极密排（ss02）、大写等粗（ss03）或 O/U 不包围（ss04） */
.tsquare-decay   { font-feature-settings: "ss01" 1; }
.tsquare-tight   { font-feature-settings: "ss02" 1; }
.tsquare-nocaps  { font-feature-settings: "ss03" 1; }
.tsquare-no-ou   { font-feature-settings: "ss04" 1; }
```

> 在 Microsoft Word 中可通过「字体 → 高级 → 样式集」选择样式集 1（字重递减）、样式集 2（极密排）、样式集 3（大写等粗）或样式集 4（O/U 不包围）；在 Figma / Illustrator / Photoshop 中可在 OpenType 面板勾选对应 Stylistic Set。

---

## 仓库目录结构 / Repository Structure

```text
.
├── assets/             # 封面与四字族对比海报
├── fonts/
│   ├── ttf/            # 8 款桌面端字体（Word / WPS / PPT / 设计软件）
│   └── webfonts/       # 8 款网页端字体（.woff）
├── src/                # 4 套字形参数引擎与 OpenType 编译源码（Python）
├── index.html          # 零依赖四字族交互试打网页（支持 GitHub Pages）
├── OFL.txt             # SIL Open Font License 1.1 协议全文
└── README.md
```

---

## 从源码编译 / Build from Source

本项目字体完全由 Python 参数化几何引擎生成，欢迎修改笔画参数、调整分字词根表或二次创作：

```bash
pip install -r src/requirements.txt
python src/build_fangkuai_font.py --families all
```

也可以通过 `--families press,metric,slab,roman` 仅编译指定字族。编译完成后，`.ttf` 与 `.woff` 文件将自动输出至 `fonts/ttf/` 与 `fonts/webfonts/`。

---

## 开源协议 / License

本项目采用 **[SIL Open Font License 1.1](./OFL.txt)** 开源许可发布：
- 允许免费用于个人及商业项目、嵌入网页或应用、修改源码并衍生二次创作。
- 不可单独将字体文件本身打包售卖；任何修改衍生版本须继续以 SIL OFL 1.1 协议发布。

---

## 致谢 / Credits

由 **HeliFoli** 发起创意与审美指导，联合 **Gemini Neon** 共同完成参数化字形引擎、OpenType 分词规则及发布宣传片制作。
