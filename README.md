# ![STE 中文版 · 先给结论，保留关键条件。](docs/banner.webp)

让 AI 先回答问题，再解释结论成立的条件。精简措辞时，保留证据、数值、专业术语和不确定性。

[安装](#安装) · [客户端兼容性](#客户端兼容性) · [复测](COMPATIBILITY.md) · [中文规则](references/chinese-answer-rules.md) · [八个示例](examples/zh-before-after.md) · [英文改写](references/english-rewrite.md) · [MIT](LICENSE)

## 先看效果

> **问**　CTR 从 2% 升到 3%，是提高了 1% 吗？
>
> **答**　CTR 提高了 **1 个百分点**，相对提高了 **50%**。
>
> 两个比率相差 3% − 2% = 1 个百分点。以原来的 2% 为基数，相对变化为 (3% − 2%) ÷ 2% = 50%。

改写时，同一句话可以更短，也要保留原来的判断。

| 原文 | 改写 | 保留了什么 |
| --- | --- | --- |
| 我们将对日志进行分析，以便对失败原因进行定位。 | 我们将分析日志，以定位失败原因。 | 主体、时间和目的 |
| 只有通过校验，任务才可能继续。 | 任务要继续，必须先通过校验。通过校验后，任务仍不一定继续。 | 必要条件和不确定性 |
| 目前尚未发现能证明 A 导致 B 的证据。 | 目前没有证据表明 A 导致 B。 | 证据不足，因果关系仍未确定 |

## 怎么用

技能名是 `asd-ste100`。你可以直接提问，也可以指定「改写」或「给出前后对照」。下列示例可作为普通消息发送，手动调用的前缀见下表。

```text
请用 asd-ste100 回答。两个实验分别让 GMV 上升 2% 和 3%，一起上线能预计上升 5% 吗？
```

```text
请用 asd-ste100 改写下面的句子，按「规则、原文、改写」给出对照。
只有在服务器明确允许重试的情况下，客户端才可以再次发送请求。
```

```text
Use asd-ste100 to rewrite this message. Preserve the uncertainty.
An error may have occurred while processing your request.
```

## 安装

选择一种安装方式即可。私有仓库需要当前 Git 账号有读取权限。英文原版和这个版本使用同一技能名，安装前先检查是否已有同名目录。

**从外部仓库导入**　如果平台要求填写「Skill 子目录路径」，请使用以下配置。该目录包含完整的技能文件，可以单独导入。

| 字段 | 填写内容 |
| --- | --- |
| 仓库地址 | `https://github.com/TimeCracker/asd-ste100-zh` |
| 分支 | `main` |
| Skill 子目录路径 | [`skills/asd-ste100`](skills/asd-ste100) |

路径从仓库根目录算起，直接填写 `skills/asd-ste100`，无需添加前导斜杠或末尾的 `SKILL.md`。

**多客户端共用一份**　适合 Codex、OpenCode、Gemini CLI、GitHub Copilot CLI 和 DeepSeek Harness。以下命令适用于 macOS 和 Linux。

```bash
git clone https://github.com/TimeCracker/asd-ste100-zh.git "$HOME/.agents/skills/asd-ste100"
```

**同时使用 Claude Code**　可以让 Claude Code 指向上面的同一份文件。以下命令会保留已有目录或链接。若已有同名技能，请核对其来源。

```bash
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/asd-ste100"
if [ ! -e "$dest" ] && [ ! -L "$dest" ] && [ -f "$HOME/.agents/skills/asd-ste100/SKILL.md" ]; then
  ln -s "$HOME/.agents/skills/asd-ste100" "$dest"
fi
```

**也可以用 [Skills CLI](https://github.com/vercel-labs/skills)**　已把本仓库克隆到开发目录时，在仓库根目录执行以下命令，按需删减客户端。此方法与上面的手动安装二选一。下列版本需要 Node.js 22.20.0 或更高版本。

```bash
DO_NOT_TRACK=1 npx skills@1.10.1 add ./skills/asd-ste100 --skill asd-ste100 -g -a codex claude-code opencode gemini-cli github-copilot cursor
```

[Agent Skills 规范](https://agentskills.io/specification)要求安装目录名与 `SKILL.md` 中的 `name` 一致。仓库名是 `asd-ste100-zh`，安装后的路径应以 **`asd-ste100/SKILL.md`** 结尾。保留整个目录，以便按需读取参考文件。安装到本机不会自动同步到其他机器或云端会话。

使用 Git 克隆安装时，可运行 `git -C "$HOME/.agents/skills/asd-ste100" pull --ff-only` 更新。使用本地 Skills CLI 安装时，先更新源仓库，再重新执行安装命令。

## 客户端兼容性

下表记录在隔离环境中的检查结果，核查日期为 2026-12-09。**发现**表示真实客户端列出了技能。**读取**表示还检查了正文。没有测试各模型在自然提问时的自动触发率。

| 客户端或框架 | 安装目录或接入方式 | 如何确认 | 已验证范围 |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `/skills` 或 `$asd-ste100` | CLI 0.172.0-alpha.2 发现并启用 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `/asd-ste100` | 2.1.337 在命令列表发现 |
| [OpenCode](https://opencode.ai/docs/skills) | `~/.agents/skills/` | `opencode debug skill`，V2 可用 `@asd-ste100` | 1.19.6 发现并读取 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.agents/skills/` | `gemini skills list --all`，在消息中点名 | 0.73.0 发现并启用 |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `~/.agents/skills/` | `copilot skill list` 或 `/asd-ste100` | 1.0.123 发现并启用 |
| [DeepSeek Harness](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/skills) | `~/.agents/skills/` 或项目 `.agents/skills/` | 让 Agent 加载 `asd-ste100` | 文件加载器 0.2.2-rc.5 在两处发现并读取 |
| [LangChain Deep Agents](https://docs.langchain.com/oss/python/deepagents/skills) | 在 `skills` 中指定技能父目录 | [接入示例](COMPATIBILITY.md#deep-agents) | 0.7.46 离线验证目录注入与正文读取 |

[更多客户端和复测步骤](COMPATIBILITY.md)覆盖 Cursor、VS Code、Kiro、Antigravity、Devin Local 和只接收系统提示的框架。

### 如何默认使用

客户端通常先读取名称与描述，再按需加载正文。即使技能出现在列表中，也可能没有参与本次回答。要让风格更稳定，可以把下面一段加入目标客户端**每次会话都会读取**的项目指令或用户规则。按需合并，保留已有指令。

> 回答问题和改写文本时默认使用 asd-ste100。若用户明确暂停，按指定范围暂停。若无法加载技能，仍先给结论和关键条件，保留数字、术语、不确定性与必要推导。改写不得给原文增加事实或义务。

说「这次不用 STE」可暂停一轮。跨会话关闭时，也请更新你添加的常驻指令。只支持系统提示的应用可用[中文规则导出器](COMPATIBILITY.md#prompt)。

## 中文适配了哪些规则

- **一句一个主要意思。** 普通说明每段只谈一个主题，最多六句。同步动作保留「同时」，避免拆成有先后关系的步骤。
- **按中文语义断句。** 英文操作句和描述句的 20、25 词上限不换算成汉字数。保留「正在」「已经」「仍然」等状态词。
- **同一概念用同一名称。** 保留 CTR、CVR、GMV、KV cache 等技术术语。区分线上与离线、单季与累计、相关与因果。
- **按任务控制信息增量。** 问答可以补充有依据的解释。改写不得添加事实、义务或建议。公式、代码和精确引文保持原有含义与形式。

完整说明见 [STE 概览图与中文规则的对应关系](references/ste-overview-map.md)。仓库保留文字映射，未附第三方原图。

## 验证

中文问答无需运行脚本。可用[中文示例](examples/zh-before-after.md)检查回答是否保留了条件、语气和指标口径。

英文改写保留上游的 Strict 和 STE-flavored 两种模式。若要检查英文结构，在仓库根目录运行以下命令。检查器只使用 Python 3 标准库。

```bash
python3 scripts/ste-lint.py --selftest
printf '%s\n' 'Your request may have failed.' | python3 scripts/ste-lint.py --json
```

第一条命令应输出 `selftest OK`。第二条命令应返回 `hard_count` 为 0。英文检查器无法验证中文语法，也无法证明改写保留了原意。

## 来源和许可

基于 Dustin Yuchen Teng 的 [danyuchn/asd-ste100-skill v0.4.0](https://github.com/danyuchn/asd-ste100-skill/tree/fd86652be0d5d3485c69e1529dfd1fa3c9a7a640)，保留上游[英文规则摘要](references/writing-rules.md)、[示例](examples/before-after.md)、[检查器](scripts/ste-lint.py)和 [MIT 许可](LICENSE)。

中文适配用于日常问答与技术写作，不代表官方中文 ASD-STE100 标准，也不提供合规认证。正式英文规范请查阅 [ASD-STE100](https://www.asd-ste100.org/)。
