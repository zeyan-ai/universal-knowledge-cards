# 安装指南

本指南用于安装“知识卡片：让任何知识变成手绘图”。安装完成后，可以通过 `$universal-knowledge-cards` 调用。

## 安装前检查

- 已安装 Codex，并能使用本地 Skill；
- 需要直接生成图片时，当前客户端应已启用图片生成能力；
- 需要把临摹风格保存到风格库时，需要 Python 3，并允许 Skill 目录写入固定文件 `references/style-library.json`；
- Skill 本身不要求额外的 SkillHub 依赖，`dependsOn` 为空。

## 方法一：让 Codex 自动安装

这是最省事的方式。把下面的内容发送给 Codex：

```text
请从 GitHub 安装这个 Skill：
https://github.com/zeyan-ai/universal-knowledge-cards

请安装到本机的 Codex skills 目录，技能目录名称使用 universal-knowledge-cards。
安装后验证 SKILL.md、references/style-library.json 和 scripts/style_library.py 均存在，
再告诉我调用方式。不要覆盖其他同名目录；如已安装，请先报告现有版本和更新方案。
```

如果 Codex 发现同名目录已经存在，它应先说明情况，不应直接覆盖你的本地修改。

## 方法二：使用 Git 安装

这种方式最方便后续更新。

### macOS 或 Linux

打开终端，执行：

```bash
mkdir -p "$HOME/.codex/skills"
git clone https://github.com/zeyan-ai/universal-knowledge-cards.git \
  "$HOME/.codex/skills/universal-knowledge-cards"
```

### Windows PowerShell

打开 PowerShell，执行：

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
git clone https://github.com/zeyan-ai/universal-knowledge-cards.git `
  "$env:USERPROFILE\.codex\skills\universal-knowledge-cards"
```

## 方法三：下载 ZIP 手动安装

1. 打开仓库首页：<https://github.com/zeyan-ai/universal-knowledge-cards>；
2. 点击绿色的 **Code** 按钮；
3. 选择 **Download ZIP**；
4. 解压下载的文件；
5. 将解压后的文件夹改名为 `universal-knowledge-cards`；
6. 把整个文件夹移动到 Codex skills 目录。

默认目录：

- macOS 或 Linux：`~/.codex/skills/universal-knowledge-cards`
- Windows：`%USERPROFILE%\.codex\skills\universal-knowledge-cards`

请检查最终结构，`SKILL.md` 必须直接位于技能目录中：

```text
~/.codex/skills/universal-knowledge-cards/
├── SKILL.md
├── README.md
├── manifest.json
├── agents/
├── assets/
├── references/
└── scripts/
```

错误示例是多套一层目录：

```text
~/.codex/skills/universal-knowledge-cards/universal-knowledge-cards-main/SKILL.md
```

如果出现这种情况，请把内层文件移动到 `universal-knowledge-cards` 根目录。

## 验证安装

重新打开 Codex 或开始一个新对话，然后输入：

```text
使用 $universal-knowledge-cards，列出3个适合制作学习笔记的内置风格。
```

能够识别技能并返回风格候选，即表示安装成功。

还可以验证风格库：

```bash
python3 "$HOME/.codex/skills/universal-knowledge-cards/scripts/style_library.py" validate
```

预期输出：

```text
校验通过：31 种风格，名称无重复，字段有效
```

## 第一次使用

```text
使用 $universal-knowledge-cards。

知识内容：
【粘贴完整知识内容】

风格：彩色卡通网格卡片风
图片数量：3张
画幅：3:4竖版
```

如果不知道应该生成几张，可以说：

```text
请根据内容的章节和信息密度建议图片数量，先展示分图方案，等我确认后再生成。
```

如果想临摹参考图，可以上传图片后说：

```text
使用 $universal-knowledge-cards 分析这张参考图，
提炼排版、配色、字体、组件和插画风格，保存为可复用风格。
```

## 更新

通过 Git 安装的用户，可以执行：

```bash
git -C "$HOME/.codex/skills/universal-knowledge-cards" pull --ff-only
```

如果本地修改过风格库或其他文件，Git 可能拒绝更新。请先备份自己的修改，再决定合并或重新安装，不要直接删除未备份的风格。

通过 ZIP 安装的用户，可以重新下载最新版。覆盖前请备份：

```text
references/style-library.json
```

该文件可能包含你通过临摹功能新增的个人风格。

## 常见问题

### Codex 找不到 Skill

检查最终路径中是否直接存在 `SKILL.md`。ZIP 解压后最常见的问题是多套了一层 `universal-knowledge-cards-main` 目录。

### 可以拆分内容，但没有生成图片

当前客户端可能没有启用图片生成能力，或者没有授权调用。Skill 会降级交付分图方案、最终文案和逐图提示词，你可以把提示词复制到其他图片生成工具。

### 无法保存临摹风格

确认已安装 Python 3，并且当前用户对下面这个固定文件有写入权限：

```text
references/style-library.json
```

为保证路径安全，脚本不接受自定义风格库路径，也不会写入 Skill 目录以外的位置。

### 图片中文字有错字或裁切

图片模型对密集中文、小字号和复杂英文的渲染仍可能出错。可以增加图片数量、降低单图文字密度，并只重新生成有问题的图片。

### 如何反馈问题

请在 GitHub 仓库提交 Issue，并附上：

- 使用的客户端和系统；
- 安装方式；
- 使用的风格和图片数量；
- 可以公开的报错信息；
- 可复现问题的最小示例。

不要在 Issue 中提交 API Key、Cookie、私人对话或无法公开的原始资料。

## 使用授权

个人学习和个人非商业用途可免费使用。商业用途请先通过 GitHub Issue 联系作者确认授权。
