# 数学学习平台 Skill

把一次数学学习网站的搭建经验，整理成可重复使用、可检查的 AI 工作流程。

这个 Skill 帮助 AI 编程助手搭建或维护数学学习平台：核对教材版本，把不同教材映射到共同知识点，导入用户原题或由 AI 检索原题，支持逐题在线作答、提交后对答案，记录学习进度并管理错题与疑问。

**当前版本：0.2.0 · 免费试用 · 暂不添加开源许可证。**

它提供工作流程、参考规范和一个只读课程结构校验脚本。完整网站模板、完整课程数据、题库、出版社教材和真实学生记录均不在本仓库中。使用者仍需提供自己的需求、可核验的教材资料和运行环境。

## 适合谁

- 想为孩子或学生搭建长期使用的数学学习工具的家长、教师。
- 已有学习网站，需要复核教材范围、修正统计或改善学习记录的人。
- 希望用 AI 编程助手把教学需求落实成网站的开发者。

普通数学答题、只问某知识点在哪个年级学习，不需要调用整套搭建流程。

## 能帮助完成什么

| 工作 | 具体做法 |
| --- | --- |
| 教材核对 | 区分出版社、版次、学制和课程阶段，保留来源、日期与未核实部分 |
| 知识点映射 | 用稳定概念 ID 连接不同课程，区分教材主线、选学、复习与拓展 |
| 查找知识点 | 规划中英文关键词搜索、章节位置、方法和易错点 |
| 原题查找与导入 | 有原题就导入；没有原题，由 AI 先检索与教材和知识点匹配的真实原题，保留出处 |
| 在线作答与对答案 | 逐题填写、提交后显示反馈；已核验且可可靠判分的题自动判断，其余对照解答自查 |
| 可选原创练习 | 用户要求或同意后生成，区分三档学习目标，验证答案与条件，并标明原创 |
| 掌握进度 | 规划知识点与单元打勾、去重汇总及分课程统计 |
| 错题与疑问 | 汇总做错、答对但不确定、主动标记的题，支持自己解决和重新打开 |
| 持续维护 | 修改课程时保留历史作答，避免新旧题目含义混淆 |

默认进度示例是：自己完成并做对简单 3 道、中等 3 道、较难 2 道不同题，且没有待解决的题后，标记该知识点已掌握。**这是产品默认规则，可以按需求调整；题量达标不等于已证明学习效果。**

## 根据手头材料选择

| 材料情况 | Skill 的默认流程 |
| --- | --- |
| 有原题及答案 | 导入原题，核对题号、跨页内容、图形和答案对应关系 |
| 有原题但缺答案 | 查找对应参考解答；AI辅助推导的答案须标明来源与核验状态 |
| 没有原题 | AI先实际检索出版社、教育／考试机构或学校等公开来源，核验题目与课程是否匹配 |
| 原题仍不够 | 列出来源与覆盖缺口，再询问是否允许补充原创题，不默认用AI编题替代原题 |

原题和原创题可以并存，也可按用户要求只用指定来源。找到相同知识点的试题，不等于找到了指定教材的原题；来源和适配关系会分别记录。未找到题目或答案时如实列缺口，允许提供来源链接，不保证所有资料都能直接复制进平台。

在线作答保留历次答案与思路，错题、不确定和已提交待对答案的题可集中处理。原卷完成、自查做对与知识点掌握分别统计。具体方法见[原题来源与作答流程](math-learning-platform/references/original-questions.md)。

## 安装

推荐使用支持本地 Skill 的 Codex。其他 AI 助手需要按各自的技能机制适配，目前没有逐一实测。

### 方法一：让 Codex 安装

把下面这段话发给 Codex：

```text
$skill-installer 请从下面的 GitHub 地址安装 math-learning-platform：
https://github.com/miracles-ui/math-learning-platform-skill/tree/main/math-learning-platform
先阅读仓库 README，安装时不要覆盖我已有的同名 Skill。
```

这是请求助手执行安装的提示词，不是终端命令。网络访问、目录权限和安装器是否可用，取决于你的环境。

### 方法二：手动安装

先用 Git 下载仓库：

```sh
git clone https://github.com/miracles-ui/math-learning-platform-skill.git
cd math-learning-platform-skill
```

macOS / Linux：将仓库中的 **`math-learning-platform` 子文件夹**复制到个人技能目录。以下命令遇到已有同名目录会停止，避免覆盖：

```sh
mkdir -p "$HOME/.agents/skills"
if [ -e "$HOME/.agents/skills/math-learning-platform" ]; then
  echo "已有同名 Skill，请先检查版本。"
else
  cp -R math-learning-platform "$HOME/.agents/skills/"
fi
```

Windows PowerShell，在仓库目录中运行：

```powershell
$skillsDir = Join-Path $HOME '.agents/skills'
$target = Join-Path $skillsDir 'math-learning-platform'
if (Test-Path $target) {
  Write-Error '已有同名 Skill，请先检查版本。'
} else {
  New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
  Copy-Item -Recurse '.\math-learning-platform' $target
}
```

也可以点击 GitHub 页面的 **Code → Download ZIP**，解压后手动复制该子文件夹。安装完成后，Skill 文件应位于 `~/.agents/skills/math-learning-platform/SKILL.md`。项目专用安装可放在项目的 `.agents/skills/` 下；不要在多个位置重复安装同名版本。

Codex 应能发现新技能；如果没有显示，可重启后查看。安装位置和调用方式依据 [OpenAI Skills 文档](https://developers.openai.com/codex/skills/)，核对日期：2026-11-29。不同版本的应用界面可能有差异。

## 使用

在 Codex 中明确提到 `$math-learning-platform`，并说明你的目标。建议先完成一章或一个单元，再扩展范围。

### 从一个单元开始搭建

```text
请使用 $math-learning-platform，帮我搭建一个数学学习网站。
目标：七年级学生，先做整式的乘法与因式分解这一单元。
教材：我会提供出版社、版次、学制和可阅读的目录/学习目标。
题目：我有原题就导入；没有原题，请你先检索来源可追溯、与本单元匹配的真实原题。
功能：知识点搜索、逐题在线作答、提交后对答案、掌握后打勾、错题与疑问清单。
请先检查工作区和资料。教材依据不足的部分明确标记，不要编造章节归属。
先交付小范围可用版本，说明如何保存学习记录，再扩展课程。
```

### 没有原题，让 AI 先找

```text
请使用 $math-learning-platform，先为我提供的教材版本和学习目标检索原题。
我暂时没有题目文件。请实际打开来源正文，核对题目、图形和参考答案，记录出处、页码或题号。
先做一个单元，列出能覆盖的知识点、还缺的题型及答案核验状态。
不要把原创题当成原题，也不要把相同知识点的其他试题冒充指定教材原题。
找到合适题目后接入在线作答和提交后对答案；原题不足时先说明，再询问是否补充原创题。
```

### 导入已有原题

```text
请使用 $math-learning-platform，把我提供的题目与参考答案接入现有平台。
按原卷题号逐题作答，保留两栏题、跨页内容、公式和几何图，并提供完整题页入口。
已核验且可可靠判断的题在服务端判分；其他题提交后对照原解答自查。
保留原始作答、重做历史和错题疑问，替换题库时保留原有记录。
```

### 复核已有平台

```text
请使用 $math-learning-platform 复核现有项目。
先阅读项目代码和我提供的教材资料，列出已覆盖、缺失、重复及超出教材范围的内容。
每项更正保留来源和章节映射。修改时保留原有学习记录和访问范围。
没有依据的部分列为待核验，不要标记成已核验。
```

### 修正统计与待解决清单

```text
请使用 $math-learning-platform 检查知识点汇总。
全局总数按概念 ID 去重，各课程分别统计，并说明全局已掌握的计算规则。
课程要求英文练习时单独核算英文进度。
将做错、答对但不确定、主动标记的题汇总到待解决清单，允许学习者自己解决和重新打开。
```

### 准备哪些资料

1. 学生的大致阶段、学习目标、练习语言；用匿名描述即可。
2. 教材的出版社、名称、版次、学制，以及你有权使用的目录或相关页面。
3. 原题和参考答案（如果有）；没有原题可交给 AI 检索，不要求预先准备题库。
4. 如果是旧项目，提供代码工作区及已有的数据保存方式。
5. 希望使用的技术、托管环境和访问范围；不确定时让助手提出适合的小范围方案。

“人教版”“沪教版”“剑桥数学”都不足以唯一确定课程范围。剑桥还需要明确课程体系、阶段、书名和版次。目录核对、学习目标核对、题型覆盖是不同工作，不能互相替代。

## 运行课程结构校验示例

校验脚本只使用 Python 3 标准库，无需安装第三方包，不联网、不改写输入文件。它可以单独使用，无需安装 Skill。

在仓库根目录运行：

```sh
python3 math-learning-platform/scripts/audit_curriculum.py --curriculum examples/curriculum.json --sources examples/sources.json
```

Windows 如使用 Python Launcher，可将 `python3` 换成 `py -3`。

示例使用虚构的课程 A、课程 B，共两个概念，演示跨课程复用和双向章节映射。**示例不对应任何真实教材，也不能用于判断知识点属于哪个年级。**

成功时的主要字段：

```json
{
  "structure_only": true,
  "unique_topic_count": 2,
  "course_counts": {
    "course-a": {"textbook": 2},
    "course-b": {"textbook": 1}
  },
  "numbered_sections": {"course-a": 2, "course-b": 1},
  "errors": [],
  "warnings": []
}
```

实际输出还含有检查边界说明。退出码：`0` 表示结构检查通过，`1` 表示发现结构错误，`2` 表示无法读取或解析输入。

### 输入格式

- `curriculum.json`：`topics` 数组。每个概念包含 `id`、所属 `tracks`，以及按课程 ID 索引的 `mapping`。
- 每个课程映射包含 `scope`、`sections`、`sourceIds`。`scope` 可为 `textbook`、`optional`、`prerequisite`、`extension`、`cross-topic`。
- `sources.json`：`sources` 记录来源 ID；`sectionCoverage` 按课程保存章节与 `topicIds` 的对应关系。
- 概念中的章节映射与章节表中的概念映射应双向一致。完整最小示例见 [课程文件](examples/curriculum.json)和[来源文件](examples/sources.json)。

脚本检查重复 ID、缺失映射、未知来源、缺失章节和双向关系等结构问题。它不能判断来源是否真实可靠、教材归属是否正确、题目数学是否正确、课程是否完整或学生是否真正掌握；教材事实仍需阅读可靠资料核验。外部输入须符合示例中的字段类型，脚本不是通用 JSON Schema 验证器。

运行合成数据测试：

```sh
python3 -m unittest discover -s tests -v
```

## 文件说明

```text
math-learning-platform/
  SKILL.md                         核心指令
  agents/openai.yaml               Codex 显示信息
  references/curriculum-audit.md   教材核对方法
  references/learning-contract.md  数据与学习规则
  references/original-questions.md 原题检索、导入与在线作答
  references/portability.md        依赖和分享边界
  scripts/audit_curriculum.py      只读结构校验
examples/                         合成课程与来源数据
tests/                            校验脚本的合成数据测试
```

## 依赖、验证范围与限制

- 搭建网站需要具备代码执行能力的助手、工作区，以及所选前后端、存储和托管环境。使用 Sites 时，需另有实际可用的 Sites 技能、账号和工具。本仓库不会自动安装这些依赖。
- 阅读教材需要对应的文件阅读能力；没有原题时查找原题、核验网络来源，需要实际可用的检索或浏览工具。本仓库不附带题库、爬虫或付费资源访问能力。
- Skill 免费试用不代表模型调用、托管、数据库或其他第三方服务免费，具体使用由你选择。
- 已执行 Skill 结构校验、课程校验脚本的成功与失败样例测试。尚未完成第三方用户安装试用、所有平台兼容性测试或学习效果评估。
- AI 仍可能遗漏、误读教材或生成错误答案，需要保留来源并完成对应的数学和产品验证。

## 隐私与反馈

本仓库不包含真实学生信息、作答记录、家庭网站配置、数据库或密钥。分享问题时请使用合成数据，删除学生姓名、联系方式、密码、token 和真实答题记录。

欢迎通过 [Issues](https://github.com/miracles-ui/math-learning-platform-skill/issues) 反馈适用场景、失败步骤和改进建议。请说明助手环境、Skill 版本、预期结果和实际结果；不要直接上传受版权限制的教材全文。

## 免费试用与后续计划

当前版本继续免费分享供试用和反馈，暂不添加开源许可证，不把“公开可下载”表述成已授予 MIT 等开源授权。后续是否提供其他版本、模板或服务，以及相应授权，将另行说明。

目前没有付费安装、订阅或自动收费功能。
