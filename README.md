# STE 中文版

让 AI 先回答问题，再解释结论成立的条件。精简措辞时，保留证据、数值、专业术语和不确定性。

**中文问答 · 中英文改写 · 技术写作**　|　[中文规则](references/chinese-answer-rules.md) · [八个示例](examples/zh-before-after.md) · [英文改写](references/english-rewrite.md) · [MIT](LICENSE)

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

技能名为 `asd-ste100`。加载后，普通提问直接得到答案。明确要求改写时，默认只返回改写结果。需要看具体改动时，可以要求前后对照。

```text
$asd-ste100 两个实验分别让 GMV 上升 2% 和 3%，一起上线能预计上升 5% 吗？
```

```text
$asd-ste100 改写下面的句子，按「规则、原文、改写」给出对照。
只有在服务器明确允许重试的情况下，客户端才可以再次发送请求。
```

```text
$asd-ste100 Rewrite this error message. Preserve the uncertainty.
An error may have occurred while processing your request.
```

支持隐式调用的客户端可以按任务自动加载。是否加载由客户端决定，跨会话偏好也取决于客户端是否保留上下文。需要临时切换文风时，说「这次不用 STE」或「这个任务不用 STE」。说「以后默认不用 STE」可要求暂停，直到明确恢复。

## 安装

仓库根目录就是技能目录。[SKILL.md](SKILL.md) 是入口。仓库名带 `-zh`，技能名沿用英文版的 `asd-ste100`。如果已经装了同名版本，先确认要保留哪一份。私有仓库需要当前 Git 账号有读取权限。

**Codex** · [本地技能目录](https://developers.openai.com/codex/skills/)

```bash
git clone https://github.com/TimeCracker/asd-ste100-zh.git "$HOME/.agents/skills/asd-ste100"
```

**Claude Code** · [个人技能目录](https://code.claude.com/docs/en/skills)

```bash
git clone https://github.com/TimeCracker/asd-ste100-zh.git "$HOME/.claude/skills/asd-ste100"
```

在 Codex 中用 `$asd-ste100` 点名，在 Claude Code 中用 `/asd-ste100` 调用。其他支持 `SKILL.md` 的客户端可按各自的导入流程加载完整目录。安装到本地不会自动同步到 ChatGPT。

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
