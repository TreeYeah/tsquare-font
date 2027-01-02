# 词方 Tsquare

> 把任意英文单词自动折成方块字的开源 OpenType 字体系统
> An open-source OpenType typeface system that automatically folds English words into square blocks.

![词方 Tsquare Cover](./assets/cover.png)

## 简介 / Overview

**词方 Tsquare** 是一个做来好玩的开源英文字族。无需任何插件、输入法或脚本，装上字体后在 Word、PPT、WPS、设计软件或网页里正常输入英文，就能把每个单词实时折成类似汉字结构的方块字。

A playful open-source OpenType typeface that folds standard English words into square blocks as you type in Word, macOS, browsers, and design tools.

- **一键下载字体**：前往本仓库 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 下载最新 **`Tsquare-v8.2.1.zip`**（完整包含 5 字族 9 款桌面 `.ttf` 与网页 `.woff2` / `.woff`）。
- **在线试打与印章工坊**：直接在浏览器访问 [在线试打页 (GitHub Pages)](https://treeyeah.github.io/tsquare-font/)，支持横排与右起竖排切换、全部 OpenType 风格集实时组合，以及**篆印印章工坊**（红底白字 / 白底红字 / 方印 / 横印 / 竖印 / 自由拖拉 / 有无印痕切换 / 透明 PNG 导出）。

---

## 五大字族与字重 / Families & Weights

`v8.2.1` 全系列包含 **5 套**风格截然不同、独立参数化绘制且拥有独立中宫与空间性格的字族（共 9 款字体）：

| 字族名称 | 英文名 | 字重 | 风格特征 | 推荐搭配中文字体 |
| :--- | :--- | :--- | :--- | :--- |
| **词方尺规** | `Tsquare Metric` | Regular / Bold | 现代瑞士大中宫无衬线，标志性 18° / 14° 斜切终端 | 思源黑体 `Noto Sans SC` / 苹方 / 微软雅黑 |
| **词方刊本** | `Tsquare Roman` | Regular / Bold | 极高反差现代 Didone 衬线，收中宫留白与优雅水滴终端 | 思源宋体 `Noto Serif SC` / 宋体 |
| **词方圆衬** | `Tsquare Slab` | Regular / Bold | 温润圆角木刻粗衬线，宽厚扎实、自带手作温度 | 幼圆 / 思源柔黑 / 苹方 |
| **词方刻本** | `Tsquare Press` | Regular / Bold | 雕版书卷感，有机笔锋对比与从容木版中宫 | 思源宋体 `Noto Serif SC` / 霞鹜文楷 |
| **词方篆印** | `Tsquare Seal` | Regular | 建筑玉箸小篆，横平竖直圆转、三列竖排线条美学与印章盘曲数字 | 方正小篆体 / 峄山碑篆体 / 汉仪篆书 |

![词方 Tsquare 五字族对比](./assets/specimen_5families.png)

---

## 核心特性 / Features

- **26,500+ 参数化独立字形 + 44 个高频常用词大师定制构形**：每个字母在不同长宽比槽位（窄长、正方、宽扁、全包围 `O`、三面包围 `U`、半包围 `C/F/G/L/H/M/P`、双层嵌套包围 `F+L[XX]` / `C+L[XX]`、`F/C/L` 内窄 `I` 单排比例槽、`G/H/M/O` 内两栏含 `I` 槽、双 `O` 叠璧三栏槽 `X | O/O | Y`、`GOOD` 专属两栏笑脸围合、`MOOD / COOL` 趣味表情围合、`LOOK` 左右舒展结构，以及 `Tsquare Seal` 专属的 `C/F/L` 三列修长竖排）均通过参数引擎实时重算笔画粗细与结构比例，并采用中文字体经典的 `1.15x–1.30x` 里外温和收敛粗细配比以统一段落灰度；内置 **44 个精选高频词专属建筑合字**（大檐 `THE`、共顶连梁 `LET / GET / YET`、`HE / HI / SHE / ME`、平行折线 `MY`、双 `L` 并排 `WILL / WELL / TILL / TELL / TALL / WALL`、全库等粗三栏 `ALL`、宽松承托 `UPON / UNTO / USED / USER / UNIT / ELSE`、亼盖 `AT / AS / AN`、对称三栏 `DID / EYE`、单人旁 `IN / IS / IT / IF / ITS / INTO / HIM / HIS`，以及 `Seal` 专属的上下等距门框 `WHO / WHY / WHOM` 与穹殿 `DO`）。
- **原生横排与右起竖排（`vhea / vmtx / vert / vrt2`）**：内置完整垂直排版度量与竖排标点替换（`﹁﹂︵︶│⋮`），在 CSS `writing-mode: vertical-rl; text-orientation: upright` 及支持竖排的软件中即可获得真正由上至下、右起左行的方块字列排效果。
- **六大实用风格集（`ss01`–`ss06`）**：默认采用清爽均衡的词内均等字重、适中词距与全大写加粗区分；支持按需自由叠加 `ss01`（词内字重递减）、`ss02`（极小词距中文密排）、`ss03`（大小写等粗）、`ss04`（O/U 不包围）、`ss05`（2/3/4 位数字及年份如 `2027` 自动折成 1:1 方印）与 **`ss06`（仅两面包围：取消全部 O/U/C/G/H/M 三面及全包围结构，仅保留 P/F/L 两面包围，并统一采用 O1/G1 舒展三栏）**。
- **词根词缀 + 英语正字法音节双层分字 + 拉丁重音无损折叠**：支持**大写驼峰自动分字**（`OpenType`、`GitHub`、`iPhone`）、440+ 条词根词缀与重音辅音归并规则、`VC | CV` / `V | CV` 正字法音节切分、拉丁重音字母（`café`、`naïve`、`résumé`、`über`）自动折叠、自动省略号（`...`）与智能引号（`「」`）。
- **更轻量的 TrueType 曲线拟合 + `.woff2` 网页字体**：通过二次贝塞尔拟合与复合字形去重显著压缩字库体积，全系列同时提供桌面 `.ttf` 与轻量化 `.woff2` / `.woff`。
- **开箱即用**：核心折叠逻辑同时注册在 `ccmp / rclt / liga / calt` 特性中，Word 与现代浏览器无需手动开启高级排版开关即可自动生效。

---

## 安装与使用 / Installation & Usage

### 1. 桌面端安装（Windows / macOS）
1. 下载 [Releases](https://github.com/TreeYeah/tsquare-font/releases) 中的 `Tsquare-v8.2.1.zip`，或进入 `fonts/ttf/` 目录获取 9 个 `.ttf` 文件。
2. **Windows**：全选 9 个 `.ttf` 文件 → 右键 → 选择「为所有用户安装」（或「安装」）。安装后重启 Word / WPS / 设计软件即可在字体列表中找到 `Tsquare Press`、`Tsquare Metric`、`Tsquare Slab`、`Tsquare Roman` 与 `Tsquare Seal`。
3. **macOS**：双击 `.ttf` 文件，在「字体册」中点击安装即可。

### 2. 网页嵌入（CSS `@font-face`）
优先引入体积更小的 `fonts/webfonts/*.woff2`，并以 `.woff` 兜底：

```css
@font-face {
  font-family: "Tsquare Press";
  src: url("./fonts/webfonts/TsquarePress-Regular.woff2") format("woff2"),
       url("./fonts/webfonts/TsquarePress-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Metric";
  src: url("./fonts/webfonts/TsquareMetric-Regular.woff2") format("woff2"),
       url("./fonts/webfonts/TsquareMetric-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Slab";
  src: url("./fonts/webfonts/TsquareSlab-Regular.woff2") format("woff2"),
       url("./fonts/webfonts/TsquareSlab-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Roman";
  src: url("./fonts/webfonts/TsquareRoman-Regular.woff2") format("woff2"),
       url("./fonts/webfonts/TsquareRoman-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}

@font-face {
  font-family: "Tsquare Seal";
  src: url("./fonts/webfonts/TsquareSeal-Regular.woff2") format("woff2"),
       url("./fonts/webfonts/TsquareSeal-Regular.woff") format("woff");
  font-weight: 400;
  font-display: swap;
}
```

### 3. 可选 OpenType 风格集（Stylistic Sets）
- **`ss01`**：词内字重递减（Progressive Intra-Word Weight Decay）
- **`ss02`**：极小词距中文密排（Chinese-Grid Tight Spacing）
- **`ss03`**：大小写等粗（Uniform Case Weight，取消全大写单词加粗）
- **`ss04`**：O/U 不包围（Non-Enclosed O & U，改为左右结构）
- **`ss05`**：数字成方（Squared Numerals，将独立 2/3/4 位数字及年份如 `2027` 折成方印，自动避让小数 `3.14` 与时间 `12:30`）
- **`ss06`**：仅两面包围（Two-Sided Enclosures Only，取消所有三面及以上包围 `O/U/C/G/H/M`，仅保留两面包围 `P/F/L`，双 `O` 与含 `I` 词族自动统一为 O1 / G1 舒展架构）

```css
.tsquare-decay   { font-feature-settings: "ss01" 1; }
.tsquare-tight   { font-feature-settings: "ss02" 1; }
.tsquare-nocaps  { font-feature-settings: "ss03" 1; }
.tsquare-no-ou   { font-feature-settings: "ss04" 1; }
.tsquare-sqnum   { font-feature-settings: "ss05" 1; }
.tsquare-twoside { font-feature-settings: "ss06" 1; }
```

> 在 Microsoft Word 中可通过「字体 → 高级 → 样式集」开启样式集 1–6；在 Figma / Illustrator / Photoshop 中可在 OpenType 面板勾选对应 Stylistic Set。

---

## 仓库目录结构 / Repository Structure

```text
.
├── assets/             # 封面与五字族对比海报
├── fonts/
│   ├── ttf/            # 9 款桌面端字体（Word / WPS / PPT / 设计软件）
│   └── webfonts/       # 9 款网页端字体（.woff2 与 .woff）
├── src/                # 5 套字形参数引擎、曲线拟合与 OpenType 编译源码（Python）
├── index.html          # 零依赖五字族交互试打页与篆印印章工坊（支持 GitHub Pages）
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

也可以通过 `--families press,metric,slab,roman,seal` 仅编译指定字族。编译完成后，`.ttf` 与 `.woff2 / .woff` 文件将自动输出至 `fonts/ttf/` 与 `fonts/webfonts/`。

---

## 开源协议 / License

本项目采用 **[SIL Open Font License 1.1](./OFL.txt)** 开源许可发布：
- 允许免费用于个人及商业项目、嵌入网页或应用、修改源码并衍生二次创作。
- 不可单独将字体文件本身打包售卖；任何修改衍生版本须继续以 SIL OFL 1.1 协议发布。

---

## 致谢 / Credits

由 **HeliFoli** 发起创意与审美指导，联合 **Gemini 4 Neon** 共同完成参数化字形引擎、OpenType 分词规则、线上试打与篆印印章工坊。
