# 专利翻译可复用工作流

基于 SP25722155WO 专利文献（中文→英文，187 个非空段落）的实际翻译经验总结。

---

## 1. 概述

本文档描述一套完整的专利文献翻译工作流，使用 `scripts/docx_helper.py` 工具完成 DOCX 文件的提取和回写，配合术语表和分批翻译策略，确保专利翻译的术语一致性、格式完整性和法律准确性。

工作流分为五个步骤：提取源文 → 构建术语表 → 分批翻译 → 回写 DOCX → 验证。

---

## 2. Step 1：提取源文段落

### 命令

```bash
cd /home/ubuntu/alice
python3 scripts/docx_helper.py extract "docs/yzh-test/SP25722155WO 申请文件.docx" > docs/yzh-test/paragraphs_raw.json
```

### 输出格式

`paragraphs_raw.json` 是一个 JSON 数组，每个元素包含 `index`（段落序号，从 0 开始）和 `text`（段落纯文本）：

```json
[
  {"index": 0, "text": "1、一种降雨群发滑坡危险性评估方法，其特征在于，所述方法包括："},
  {"index": 1, "text": "获取历史强降雨事件的历史降雨群发滑坡数据，构建滑坡样本数据；"},
  {"index": 27, "text": ""},
  {"index": 28, "text": "降雨群发滑坡危险性评估方法、装置、计算机设备"}
]
```

### 统计段落

提取后立即统计总段落数和非空段落数：

```bash
# 总段落数
python3 -c "import json; d=json.load(open('docs/yzh-test/paragraphs_raw.json')); print(f'总段落数: {len(d)}')"

# 非空段落数
python3 -c "import json; d=json.load(open('docs/yzh-test/paragraphs_raw.json')); print(f'非空段落数: {sum(1 for p in d if p[\"text\"].strip())}')"
```

SP25722155WO 示例：总段落数 202，非空段落数 187。

### 空段落处理

- 源文中的空段落（`text` 为空字符串或纯空白）**不需要翻译**
- `translations.json` 中**不要包含空段落**的条目——`docx_helper.py replace` 只替换 JSON 中存在的索引，缺失的索引原样保留
- 如果误将空段落翻译为空字符串 `""` 写入 JSON，可能导致格式异常

---

## 3. Step 2：构建术语表

### 为什么这一步至关重要

专利翻译要求**全文术语绝对一致**：权利要求书、说明书、摘要中同一中文术语必须始终使用同一英文译法。任何不一致都可能影响专利保护范围的解释。术语表在翻译前一次性构建，确保后续所有批次共用同一份术语。

### 术语表分类

术语表包含三大类：

**（1）专利/法律固定译法**

参考 `专利翻译要求.md`，常见固定译法：

| 中文 | 英文 | 说明 |
|------|------|------|
| 所述 | the said | 指代前文特征 |
| 其特征在于 | characterized in that | 权利要求过渡 |
| 包括/包含 | comprising | 开放式过渡词 |
| 其中 | wherein | 条件限定 |
| 由此 | whereby | 因果关系 |
| 多个 | a plurality of | 数量限定 |
| 被配置为 | configured to | 功能限定 |
| 根据权利要求 | according to claim | 从属引用 |
| 权利要求 | claim | 法律用语 |
| 说明书 | description | 文档结构 |
| 摘要 | abstract | 文档结构 |
| 技术领域 | technical field | 文档结构 |
| 背景技术 | background art | 文档结构 |
| 发明内容 | summary of the invention | 文档结构 |
| 附图说明 | brief description of drawings | 文档结构 |
| 具体实施方式 | detailed description of embodiments | 文档结构 |
| 附图标记 | drawing reference numeral | 图面标注 |
| 计算机设备 | computer device | 标准术语 |
| 计算机可读存储介质 | computer-readable storage medium | 标准术语 |
| 计算机程序产品 | computer program product | 标准术语 |
| 在其中一个实施例中 | in one of the embodiments | 实施例引述 |
| 在一个示例性的实施例中 | in an exemplary embodiment | 实施例引述 |

**（2）领域核心术语**

扫描源文，提取技术领域的核心概念、方法名称、参数名称、模型名称等。以 SP25722155WO（地质灾害/滑坡危险性评估）为例：

| 中文 | 英文 |
|------|------|
| 滑坡 | landslide |
| 危险性评估 | susceptibility assessment |
| 滑坡样本数据 | landslide sample data |
| 等效摩擦系数 | equivalent friction coefficient |
| 自动机器学习框架 | automated machine learning framework |
| 皮尔逊相关系数 | Pearson correlation coefficient |
| 随机森林 | random forest |
| 梯度提升树 | gradient boosting tree |

**（3）模块名称和部件名称**

装置权利要求中的模块名称必须与具体实施方式中的描述完全一致：

| 中文 | 英文 |
|------|------|
| 滑坡样本数据构建模块 | landslide sample data construction module |
| 滑坡发育特征获得模块 | landslide development characteristic acquisition module |
| 滑坡评价体系建立模块 | landslide evaluation system establishment module |
| 滑坡危险性评估模型得到模块 | landslide susceptibility assessment model acquisition module |

提示：模块名称通常出现在权利要求和具体实施方式多个位置，翻译时直接从术语表复制。

### 术语表 JSON 格式

保存为 `terminology.json`，格式为 `{"中文": "English"}`：

```json
{
  "所述": "the said",
  "包括": "comprising",
  "滑坡": "landslide",
  "危险性评估": "susceptibility assessment",
  "滑坡样本数据构建模块": "landslide sample data construction module"
}
```

SP25722155WO 实际术语表包含 215 条术语。

---

## 4. Step 3：分批翻译

### 批次策略：按文档结构分批，而非按固定数量

专利文档有明确的结构分区（权利要求、说明书各章节），按结构分批可以：
- 让同一批次内的段落语义连贯
- 权利要求单独翻译，保证法律用语精确
- 重复出现的方法步骤可以从前一批次复制

### 推荐批次划分（以 SP25722155WO 为例）

| 批次 | 内容 | 段落索引范围 | 非空段落数 |
|------|------|-------------|-----------|
| Batch 1 | 权利要求 1-8 | 0-26 | 27 |
| Batch 2 | 标题+技术领域+背景技术+发明内容 | 28-83 | 55 |
| Batch 3 | 附图说明+具体实施方式（前半） | 84-130 | 47 |
| Batch 4 | 具体实施方式（后半）+装置+计算机 | 131-182 | 52 |
| Batch 5 | 摘要+附图标注 | 183-201 | 6 |

### 各批次翻译要点

**Batch 1：权利要求**
- 独立权利要求（Claim 1 方法、Claim 5 装置）是翻译核心，直接决定保护范围
- 过渡词 `包括/包含` 必须统一翻译为 `comprising`，绝不混用 `consisting of`
- `其特征在于` 统一翻译为 `characterized in that`
- 从属权利要求的引用格式：`根据权利要求 X 所述的方法` → `The method according to claim X, characterized in that`
- 装置权利要求中的模块名称必须与术语表完全一致
- 计算机/存储介质/程序产品权利要求中的方法步骤必须与 Claim 1 的步骤**逐字对应**

**Batch 2：标题+发明内容**
- 发明内容部分会重复权利要求中的方法步骤（第一方面），以及装置步骤（第二至第五方面）
- 第二方面（装置）的模块名称必须与 Claim 5 一致
- 第三至第五方面（计算机/存储介质/程序产品）的方法步骤**必须与第一方面逐字一致**——直接从前面已翻译的文本复制

**Batch 3：附图说明+具体实施方式前半**
- 附图说明中的 `图 X` 翻译为 `FIG. X`
- 具体实施方式中的方法步骤描述会再次出现，必须与权利要求中的对应步骤**逐字一致**
- 实施例引述语使用术语表中的固定译法

**Batch 4：具体实施方式后半+装置实施例**
- 装置实施例中的模块名称和子模块名称必须与术语表完全一致
- 子模块（如 `数据提取子模块`、`数据处理子模块`）也须纳入术语表
- 计算机/存储介质/程序产品实施例的方法步骤再次重复——直接从 Batch 2 已翻译文本复制

**Batch 5：摘要+附图标注**
- 摘要是对发明的简要概括，通常只有 1-2 段
- 附图标注段落（如 `图 1`）单独成段，翻译为 `FIG. 1`
- 这些段落简短但数量多，适合单独作为最后一批

### 重复方法步骤的处理

专利文献中，同一组方法步骤会在以下位置重复出现：
1. 独立权利要求（Claim 1）
2. 发明内容第一方面
3. 具体实施方式方法描述
4. 发明内容第三方面（计算机设备步骤）
5. 发明内容第四方面（存储介质步骤）
6. 发明内容第五方面（程序产品步骤）
7. 计算机设备实施例
8. 存储介质实施例
9. 程序产品实施例

**处理方法**：在翻译第一个出现位置后，后续所有重复位置直接复制已翻译文本，不做任何修改。

### translations.json 格式

```json
{
  "0": "1. A rainfall-induced co-seismic landslide susceptibility assessment method, characterized in that, the said method comprising:",
  "1": "obtaining historical rainfall-induced co-seismic landslide data of historical heavy rainfall events, and constructing landslide sample data;",
  "28": "Rainfall-Induced Co-Seismic Landslide Susceptibility Assessment Method, Apparatus, and Computer Device"
}
```

- 键为段落索引的**字符串形式**（`"0"`、`"1"`、`"42"`）
- 值为翻译后的英文文本
- 空段落**不包含在内**

### 追加到已有 translations.json

后续批次翻译完成后，将新翻译合并到已有的 `translations.json` 中：

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json', 'r', encoding='utf-8') as f:
    existing = json.load(f)
with open('docs/yzh-test/batch_new.json', 'r', encoding='utf-8') as f:
    new_batch = json.load(f)
existing.update(new_batch)
with open('docs/yzh-test/translations.json', 'w', encoding='utf-8') as f:
    json.dump(existing, f, ensure_ascii=False, indent=2)
print(f'合并完成，总计 {len(existing)} 条翻译')
"
```

---

## 5. Step 4：回写 DOCX

### 命令

```bash
cd /home/ubuntu/alice
python3 scripts/docx_helper.py replace \
  "docs/yzh-test/SP25722155WO 申请文件.docx" \
  "docs/yzh-test/SP25722155WO 申请文件_EN.docx" \
  docs/yzh-test/translations.json
```

### 注意事项

- `translations.json` 只需要包含**非空段落**的翻译。`docx_helper.py replace` 仅替换 JSON 中存在的索引，缺失索引的段落原样保留
- 输出文件是一个全新的 DOCX 文件，源文件不会被修改
- 工具保留源文件的字体、字号、加粗、斜体、颜色、段落样式、表格布局等格式
- 多 run 段落（同一段落内有多种格式片段）翻译后仅保留第一个 run 的格式属性

---

## 6. Step 5：验证

翻译完成后，务必进行以下自动验证。

### 验证清单

#### 6.1 段落覆盖率

```bash
python3 -c "
import json
raw = json.load(open('docs/yzh-test/paragraphs_raw.json'))
trans = json.load(open('docs/yzh-test/translations.json'))
non_empty = [p['index'] for p in raw if p['text'].strip()]
translated_indices = [int(k) for k in trans.keys()]
missing = set(non_empty) - set(translated_indices)
extra = set(translated_indices) - set(non_empty)
print(f'非空段落: {len(non_empty)}')
print(f'已翻译: {len(translated_indices)}')
print(f'遗漏: {sorted(missing) if missing else \"无\"}')
print(f'多余: {sorted(extra) if extra else \"无\"}')
coverage = len(translated_indices) / len(non_empty) * 100 if non_empty else 0
print(f'覆盖率: {coverage:.1f}%')
"
```

期望结果：覆盖率 100%，遗漏为"无"。

#### 6.2 权利要求关键词

```bash
python3 -c "
import json
trans = json.load(open('docs/yzh-test/translations.json'))
keywords = ['characterized in that', 'comprising', 'according to claim', 'the said']
for kw in keywords:
    count = sum(1 for v in trans.values() if kw in v)
    print(f'{kw}: 出现 {count} 次')
# 检查是否混用过渡词
for v in trans.values():
    if 'consisting of' in v.lower():
        print(f'警告: 发现 \"consisting of\"，请确认是否应为 \"comprising\"')
"
```

期望结果：`characterized in that`、`comprising`、`according to claim` 均有出现，`consisting of` 无警告。

#### 6.3 附图引用

```bash
python3 -c "
import json, re
trans = json.load(open('docs/yzh-test/translations.json'))
all_text = ' '.join(trans.values())
figs = re.findall(r'FIG\.\s*\d+', all_text)
print(f'FIG. 引用次数: {len(figs)}')
print(f'FIG. 引用: {sorted(set(figs))}')
# 检查附图标注段落
label_indices = [186, 188, 191, 193, 197]  # 根据实际文档调整
for idx in label_indices:
    k = str(idx)
    if k in trans:
        print(f'段落 {idx}: {trans[k]}')
"
```

期望结果：FIG. 1-5 全部出现，附图标注段落格式为 `FIG. X`。

#### 6.4 术语一致性

```bash
python3 -c "
import json
trans = json.load(open('docs/yzh-test/translations.json'))
terms = json.load(open('docs/yzh-test/terminology.json'))
# 抽查高频术语
high_freq = {'所述': 'the said', '包括': 'comprising', '危险性评估': 'susceptibility assessment'}
for zh, expected_en in high_freq.items():
    count = sum(1 for v in trans.values() if expected_en in v)
    print(f'{zh} → {expected_en}: 出现 {count} 次')
"
```

### 验证失败时的处理

- **遗漏段落**：补充翻译后更新 `translations.json`，重新执行 Step 4
- **术语不一致**：定位不一致的段落，手动修正为术语表中的标准译法
- **附图引用缺失**：检查是否遗漏了附图说明段落或附图标注段落
- **权利要求格式错误**：对照 `专利翻译要求.md` 重新校验

---

## 7. 常见陷阱与解决方案

### 陷阱 1：空段落处理错误

**问题**：将空段落翻译为空字符串 `""` 写入 `translations.json`，可能导致格式异常。

**解决方案**：`translations.json` 中**完全不包含**空段落。`docx_helper.py replace` 只替换 JSON 中存在的索引，缺失索引的段落自动原样保留。

```python
# 正确做法：跳过空段落
translations = {}
for p in paragraphs:
    if p["text"].strip():
        translations[str(p["index"])] = translate(p["text"])
```

### 陷阱 2：重复方法步骤不一致

**问题**：同一组方法步骤在权利要求、发明内容、具体实施方式、计算机实施例、存储介质实施例、程序产品实施例中重复 4 次以上。如果每次独立翻译，措辞必然不一致，构成翻译缺陷。

**解决方案**：翻译第一个出现位置后，后续所有重复位置**直接复制**已翻译文本，不做任何修改。

### 陷阱 3：附图标注是独立段落

**问题**：附图标注（如 `图 1`）是独立的段落，不是嵌入在正文中的内联文本。如果将其当作正文的一部分处理，会导致段落索引错位。

**解决方案**：附图标注段落（`图 X`）作为独立段落翻译为 `FIG. X`，在 `translations.json` 中单独建立条目。

### 陷阱 4：过渡词混用

**问题**：专利权利要求中 `包括/包含`（comprising，开放式）与 `由……组成`（consisting of，封闭式）有本质法律区别。混用会直接影响专利保护范围。

**解决方案**：`包括/包含` 统一翻译为 `comprising`，绝不使用 `consisting of`、`composed of` 等替代译法。在术语表中明确标注，翻译时严格执行。

### 陷阱 5：装置模块名称不一致

**问题**：装置权利要求和具体实施方式中的模块名称（包括子模块名称）如果翻译不一致，会导致描述无法对应，影响专利清晰度。

**解决方案**：在术语表中预先收录所有模块名称和子模块名称（如 `滑坡样本数据构建模块` → `landslide sample data construction module`），翻译时直接从术语表复制。

### 陷阱 6：大文档质量下降

**问题**：超过 150 个段落的专利文献，如果一次性翻译，翻译质量会因上下文窗口限制而下降。

**解决方案**：按文档结构分批翻译（每批 30-55 个段落），既保持批次内语义连贯，又避免单批过大。每批翻译时提供完整术语表和前文关键翻译作为参考。

### 陷阱 7：仅依赖人工审查

**问题**：人工审查容易遗漏术语不一致、附图引用缺失等问题。

**解决方案**：翻译完成后必须运行第 6 节中的自动验证脚本，覆盖段落覆盖率、权利要求关键词、附图引用、术语一致性等维度。自动验证通过后再进行人工终审。

---

## 8. 术语表模板

以下是一个最小化的术语表 JSON 模板，包含通用专利术语和示例领域术语。实际使用时需根据具体专利文档扩充。

```json
{
  "专利/法律固定译法": "（此行仅为说明，实际使用时删除）",

  "所述": "the said",
  "其特征在于": "characterized in that",
  "包括": "comprising",
  "包含": "comprising",
  "其中": "wherein",
  "由此": "whereby",
  "多个": "a plurality of",
  "被配置为": "configured to",
  "适于": "adapted to",
  "根据权利要求": "according to claim",
  "权利要求": "claim",
  "说明书": "description",
  "摘要": "abstract",
  "技术领域": "technical field",
  "背景技术": "background art",
  "发明内容": "summary of the invention",
  "附图说明": "brief description of drawings",
  "具体实施方式": "detailed description of embodiments",
  "附图标记": "drawing reference numeral",
  "计算机设备": "computer device",
  "计算机可读存储介质": "computer-readable storage medium",
  "计算机程序产品": "computer program product",
  "实施例": "embodiment",
  "第一方面": "first aspect",
  "第二方面": "second aspect",
  "第三方面": "third aspect",
  "第四方面": "fourth aspect",
  "第五方面": "fifth aspect",
  "在其中一个实施例中": "in one of the embodiments",
  "在一个示例性的实施例中": "in an exemplary embodiment",
  "应当理解": "it should be understood",
  "可以理解": "it can be understood",
  "需要说明的是": "it should be noted that",

  "通用动词": "（此行仅为说明，实际使用时删除）",

  "获取": "obtain",
  "确定": "determine",
  "得到": "obtain",
  "构建": "construct",
  "建立": "establish",
  "分析": "analyze",
  "筛选": "screen",
  "选取": "select",
  "展示": "display",
  "检测": "detect",
  "结合": "combine",
  "采用": "employ",
  "利用": "utilize",
  "执行": "execute",
  "实现": "implement",
  "基于": "based on",
  "根据": "according to",
  "通过": "through",
  "进行": "perform",

  "领域术语示例": "（此行仅为说明，实际使用时删除，替换为实际领域术语）",

  "处理器": "processor",
  "存储器": "memory",
  "终端": "terminal",
  "服务器": "server",
  "模块": "module",
  "子模块": "submodule",
  "方法": "method",
  "装置": "apparatus",
  "步骤": "step"
}
```

---

## 附录：SP25722155WO 翻译项目文件清单

| 文件 | 路径 | 说明 |
|------|------|------|
| 源文档 | `docs/yzh-test/SP25722155WO 申请文件.docx` | 原始中文专利 DOCX |
| 译文文档 | `docs/yzh-test/SP25722155WO 申请文件_EN.docx` | 英文翻译 DOCX |
| 原始段落 | `docs/yzh-test/paragraphs_raw.json` | 提取的段落 JSON (202 段) |
| 术语表 | `docs/yzh-test/terminology.json` | 中英术语对照 (215 条) |
| 翻译映射 | `docs/yzh-test/translations.json` | 段落索引→英文翻译 (187 条) |
| 翻译工具 | `scripts/docx_helper.py` | DOCX 提取/回写工具 |
| 翻译规范 | `专利翻译要求.md` | 专利翻译总则 |
