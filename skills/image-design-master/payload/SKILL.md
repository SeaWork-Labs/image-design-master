---
name: image-design-master
display_name: 图片设计生成大师
display_name_en: Image Design Master
version: 1.0.1
description: 图片设计与 AI 生图生成大师，把一句需求直接变成成品图。内置 13 大类别、22 套工业级设计模板、541 条带完整提示词的逆向案例与逐类避坑指南，覆盖海报设计、宣传图、信息图、科普图、知识卡片、时间线、UI 界面截图、仪表盘、商品主图、电商详情页、品牌 Logo 与 VI 视觉板、建筑与室内空间、城市地图、写实摄影、插画与艺术风格、角色设定表、场景分镜、古风历史题材、文档出版物与白皮书。当用户说"帮我设计/生成/做一张海报、信息图、主图、插画、角色设定""生图""出图""AI 画图""文生图""图片设计""做个宣传物料"，或提到 GPT-Image2 / gpt-image-2 / GPT Image 2.5 时使用。
description_zh: 图片设计与 AI 生图生成大师，把一句需求直接变成成品图。内置 13 大类别、22 套工业级设计模板、541 条带完整提示词的逆向案例与逐类避坑指南，覆盖海报设计、宣传图、信息图、科普图、知识卡片、时间线、UI 界面截图、仪表盘、商品主图、电商详情页、品牌 Logo 与 VI 视觉板、建筑与室内空间、城市地图、写实摄影、插画与艺术风格、角色设定表、场景分镜、古风历史题材、文档出版物与白皮书。适用于海报设计、图片生成、AI 生图、文生图、电商主图、品牌视觉、插画创作、角色设定与科普图制作等场景。
description_en: >-
  Image design and AI image-generation master that turns a single request into a finished image.
  Bundles 13 categories, 22 industrial-grade design templates, 541 reverse-engineered prompt cases
  with full prompts, and per-category pitfall guides. Covers poster design, promotional visuals,
  infographics, science explainers, knowledge cards, timelines, UI screenshots, dashboards,
  product hero shots, e-commerce detail pages, brand logos and VI boards, architecture and interiors,
  city maps, realistic photography, illustration and art styles, character design sheets, storyboards,
  classical Chinese historical themes, and document or publication layouts. Use for image generation,
  text-to-image, AI image design, poster and infographic creation, product and brand visuals.
tags:
  - 海报设计
  - 信息图
  - AI生图
  - 文生图
  - 电商主图
  - 品牌视觉
  - 插画
  - 角色设定
# 详情页「试试这样问我 / 去试试」的示例提问，取自 SKILL.md frontmatter。
# 平台按语言取用：中文端读 examples_zh，英文端读 examples_en，缺一则回退另一语言。
# **每种语言最多 3 条**（超出平台直接报错「最多 3 个示例」），每条约 15-40 字，
# 写成可直接点发的完整需求。
examples_zh:
  - 帮我做一张 2026 乌鲁木齐马拉松的宣传海报，紫色主视觉、大标题、极简留白
  - 生成一张雪豹科普信息图，适合社区科普展览，中文标签必须清晰可读
  - 设计一套咖啡品牌的 Logo 和 VI 视觉板，深棕配奶白，几何极简
examples_en:
  - Make a promotional poster for the 2026 Urumqi Marathon, violet key visual, bold headline, minimal whitespace
  - Create a snow leopard science infographic for a community exhibition with clean readable Chinese labels
  - Design a logo and VI board for a coffee brand, deep brown and cream, minimal geometry
agent_created: true
---

# 图片设计生成大师

把「我要一张 XX 图」变成一段结构完整、约束明确、可直接投喂给图像模型的提示词，再落地成图。
本技能内置风格库的完整离线副本，不依赖联网。参考库优先于记忆：
模板名、分类、标签、避坑条目一律以本地文件为准。

## 资产地图

| 文件 | 内容 | 何时读取 |
|------|------|---------|
| `references/style-library.md` | 22 套模板的**索引**：分类、风格、场景、标签、适用场景、坑位 | 选型阶段读，全文约 26KB |
| `references/templates.md` | 13 类模板的**正文**：常规模板 + JSON 进阶模板 + 专用模板 + 避坑指南 | 只读命中的那一节，不要整篇加载 |
| `references/style-library.json` | 结构化原数据（模板/分类/风格/场景/标签双语） | 需要精确字段时读 |
| `references/cases.json` | 541 条案例，全部带完整 prompt（平均 1256 字符） | 用脚本检索，**不要直接读入上下文** |
| `scripts/search_prompts.py` | 本地检索器：模板定位、正文抽取、案例搜索 | 每次任务的主要工具 |
| `assets/city-life-system-map.jpg` | 技能示例产出（城市生命系统图谱） | 参考最终质感时看 |

目录结构固定为「根目录 / 二级目录 / 文件」两级，平台安装时不允许更深嵌套。
新增资源一律平铺进 `references/`、`scripts/`、`assets/`，不要再建子目录。

案例原图未随技能打包（源仓库图集 159MB）。需要看图时按 `cases.json` 里的 `image`
字段（如 `/images/case532.jpg`）去源仓库取。

## 工作流

### 1. 对齐语言
用用户的语言作答。中文请求默认输出中文 prompt，英文请求默认输出英文 prompt，
用户明确要求切换时再切换。

### 2. 定位产物类型
`stats` 列出全部分类和标签，先确认用户要的是哪一类产物：

```bash
python3 scripts/search_prompts.py stats
```

按分类或标签收窄模板候选，中文标签可直接当参数（内部会映射到英文 value）：

```bash
python3 scripts/search_prompts.py templates --category 海报
python3 scripts/search_prompts.py templates --style 信息图 --scene 教育
```

匹配优先级：**分类 → 风格标签 → 场景标签 → 最近案例**。

### 3. 取模板正文
命中模板后取它的正文（常规/JSON/专用模板 + 避坑指南），参数支持 id、锚点或中文名：

```bash
python3 scripts/search_prompts.py template 信息图引擎
python3 scripts/search_prompts.py template ui-screenshot-system
```

模板正文是填空骨架，把用户的业务变量填进去，不要把骨架原样交回。

### 4. 找参照案例
搜同类案例读真实 prompt 的写法（结构、约束句式、否定项），而不是凭印象编：

```bash
python3 scripts/search_prompts.py search 城市 地图 --limit 5
python3 scripts/search_prompts.py search 咖啡 --category 商品与电商
python3 scripts/search_prompts.py case 532          # 取完整 prompt
```

多关键词是「全部命中」逻辑，词越多结果越窄；命中为空就去掉过滤条件或换更宽的词。

### 5. 组装最终 prompt
固定六段，缺哪段补哪段：

1. **主体与任务** — 画什么、给谁看、什么用途
2. **构图与版式** — 视角、分栏/栅格、信息层级、留白
3. **视觉风格与材质** — 风格词、配色、笔触/材质、光线
4. **文字与标签** — 必须出现的原文、字体感、可读性要求
5. **比例与输出格式** — 精确比例、分辨率取向
6. **约束与否定项** — 禁止的乱码、错字、多余元素、风格漂移

### 6. 交付
输出可复制 prompt 在前，说明在后，并标注所用模板名与参考案例 ID。

### 7. 落地成图
用户要的是成图而非 prompt 时，直接把组装好的 prompt 投喂给出图能力，不要停在文本上。
投喂前按下方「落地到出图工具」改写比例词，并在出图后逐字核对画面里的中文。

## 输出规范

- 先给可复制的 prompt 本体，再给一句选型依据。
- 约束要具体：写死文字内容、比例、标签可读性、层级关系、禁止项。
- 一个模板可复用多个概念：换主体、构图、配色、场景，模板骨架不动。
- 模板命中不唯一时，给 2-3 个方向并说明差异，让用户挑，再写最终 prompt。
- 中文任务特别注意**文字锁定**：明确要求"文字必须准确显示指定中文，禁止乱码和占位文本"。

## 通用避坑

- 不要只写风格不写构图；风格词单独出现会得到漂亮的空壳。
- 模块数量先定死再补视觉细节，超过 5 个模块画面必然失控。
- 需要成品图时不要触发"展示板/拼贴"联想，否则会得到 moodboard 而非一张成品。
- 写实类补手部、文字、结构类否定约束；参考图任务必须声明保留哪些特征。
- 历史题材需指定朝代与服饰体系，否则会混搭。

## 落地到出图工具

模板里的比例常写 9:16 或 1:1，但出图工具支持的尺寸往往只有固定几档
（如 1024x1024 / 1024x1536 / 1536x1024）。编写 prompt 时按实际尺寸改写比例词，
否则画面构图会和预期不符：9:16 竖版实际会落在 2:3，需要后期裁剪或改用 2:3 重新设计版式。

中文文字是最大风险点，实测结论：

- 短标题 + 短说明的排版可以做到零乱码，长句和密集正文必然糊。
- 每个说明控制在一行 12 字以内，断行位置才会自然。
- icon 类占位图形容易退化成同一种形状（四个栏目画成四个相似的爪印），
  需要为每个 icon 单独描述形态，或干脆改用文字标题加分隔线。
- 底部小字总结容易糊，必要时删掉，靠标题和栏目承担信息。

长标题必须显式指定断行方式：

- 只说「大字主标题：2026乌鲁木齐马拉松」时，模型会在词中间折行，出现
  「2026乌鲁 / 木齐马拉松」这种断法。正确做法是直接给出分行结构，
  例如「第一行：2026；第二行：乌鲁木齐马拉松」，或干脆写进禁止项。
- 主体衣物上的文字（号码布、球衣名、装备标识）几乎必然糊成伪文字。
  不需要时明确写「号码布为纯色，不要任何文字」，需要时只保留大号数字。

品牌色会漂移，别指望 prompt 里的 hex 被严格遵守：

- 实测：要求双色 #5B4BE8 / #8B7BFF，成图主色实测 #6154C3，明度与饱和度都偏。
- 品牌/标志/VI 这类对色值敏感的任务，prompt 里照常写死 hex，但成图后必须做一次
  品牌色锁定后处理：按图形内亮度重新映射到目标双色，保留原有明暗结构。
- 标志类输出还需去背景（返回的是白底不透明位图）与多尺寸导出，
  可用工作区的 `tools/make_logo_assets.py` 一次完成去背、锁色、多尺寸、
  favicon 与离线预览页。

## 数据来源与更新

风格库来自 https://github.com/freestylefly/awesome-gpt-image-2（MIT）。
上游更新后重新同步：取仓库 `data/style-library.json`、`data/cases.json`、
`docs/templates.md`、`agents/skills/gpt-image-2-style-library/references/style-library.md`，
覆盖本技能 `references/` 下对应文件即可，脚本无需改动。
