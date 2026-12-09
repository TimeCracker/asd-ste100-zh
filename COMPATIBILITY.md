# 兼容性与复测

[返回 README](README.md) · [技能入口](SKILL.md) · [中文示例](examples/zh-before-after.md)

兼容性分三步检查。先检查技能的格式和位置，再看客户端能否列出并加载正文，最后用同一组问题检查模型行为。前两步通过后，模型仍可能忽略技能或错误改写条件。

## 其他客户端

以下路径按 2026-12-09 查阅的产品文档整理，未逐个启动这些界面。每个父目录下再放 `asd-ste100/SKILL.md` 及配套文件。选择一个有效位置，避免同名副本彼此覆盖。

| 环境 | 用户级父目录 | 项目级父目录 | 使用提示 |
| --- | --- | --- | --- |
| [Cursor 本地 Agents Window](https://cursor.com/docs/context/skills) | `~/.agents/skills/` | `.agents/skills/` | 在聊天框输入 `/` 搜索名称。本地技能不会自动进入远程会话 |
| [VS Code 的 Copilot 环境](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `~/.copilot/skills/` | `.github/skills/` | 切换到 Claude 或 Codex 后按对应客户端的路径安装 |
| [Kiro IDE / CLI](https://kiro.dev/docs/skills/) | `~/.kiro/skills/` | `.kiro/skills/` | 可用 `/asd-ste100`。CLI 3.7.1 起也读两级 `.agents/skills/`。私有仓库优先用本地目录 |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `~/.gemini/config/skills/` | `.agents/skills/` | App 和 CLI 支持 `/asd-ste100`。注意与 Gemini CLI 的用户路径不同 |
| [Devin Local](https://docs.devin.ai/desktop/devin-local/customizations) | `~/.agents/skills/` | `.agents/skills/` | 也会读取旧的项目目录 `.windsurf/skills/` |

项目级技能可能受工作区信任设置限制。测试中，Gemini CLI 未对未信任的项目列出该技能，使用独立用户目录后识别成功。先检查目录和客户端权限，不要自动放宽项目的信任设置。

## Deep Agents

给 [Deep Agents](https://docs.langchain.com/oss/python/deepagents/skills) 传入**包含各个技能目录的父目录**。下面假设你已将技能放在项目下的 `.agents/skills/asd-ste100/`，并已有可用的 `model`。

```python
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

def build_agent(model):
    return create_deep_agent(
        model=model,
        backend=FilesystemBackend(root_dir=".", virtual_mode=True),
        skills=["/.agents/skills/"],
    )
```

`virtual_mode=True` 下的路径相对于该后端的根目录。只把你希望 Agent 访问的工作目录交给后端。测试使用临时目录和预设工具调用的模拟模型，无需外部模型账号。

<a id="prompt"></a>
## 只接收系统提示的框架

在仓库根目录运行以下命令，将标准输出作为 UTF-8 文本追加到应用原有的系统指令中。也可在应用启动时调用 `scripts.ste_prompt.build_prompt()`。

```bash
python3 scripts/ste_prompt.py
```

导出器从同一份技能正文和中文细则提取规则，保留 14 条核心规则、领域口径和退出范围。输出不依赖本地路径，适用于没有技能目录或文件读取能力的应用。此方式每次都占用提示长度，不包含完整英文改写流程和检查器。长期偏好仍由应用管理。

## 复现检查

以下命令均在仓库根目录执行。使用 Python 3.11 或更高版本可以运行下面全部 Python 检查。只有可选的客户端测试要求对应程序已经在 PATH 中。测试不会替你安装客户端或修改日常使用的技能目录。

**基础检查**使用 Python 标准库。它在临时目录准备一份安装副本，检查资源引用、中文提示导出和英文检查器自测。

```bash
python3 tests/check_compat.py
```

**标准格式与五个 CLI**。可只指定已安装的客户端，例如 `--clients opencode codex`。去掉 `--spec` 可跳过对 `skills-ref` 的依赖。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install skills-ref==0.1.1
.venv/bin/python tests/check_compat.py --spec --clients codex claude opencode gemini copilot
```

脚本在独立的临时 HOME 中分别查询 [Codex 的 skills/list](https://developers.openai.com/codex/app-server/)、Claude Code 初始化命令列表、OpenCode 调试目录、Gemini CLI 和 Copilot CLI 技能列表。测试环境为 Linux。客户端升级后，若输出格式改变，先核对客户端实际列表。脚本不向模型提交问题，客户端本身可能执行自己的启动检查。

**DeepSeek Harness**。在临时目录安装对应版本的官方包。测试调用文件加载器的 `list` 与 `get`，验证用户级和项目级来源、调用标记及正文。未运行完整 TUI。

```bash
workdir="$(mktemp -d)"
npm install --prefix "$workdir" --ignore-scripts --no-audit --no-fund @deepseek-ai/dsh@0.2.2-rc.5
cp tests/check_dsh.mjs "$workdir/"
node "$workdir/check_dsh.mjs" "$PWD"
```

**LangChain Deep Agents**。以下命令使用前面创建的虚拟环境。测试确认技能出现在模型收到的初始目录中，并通过 `read_file` 取得正文。

```bash
.venv/bin/python -m pip install deepagents==0.7.46
.venv/bin/python tests/check_deepagents.py
```

## 模型行为验收

每个客户端先开新会话点名调用，再另开新会话省略技能名。记录客户端版本、模型版本、是否加载以及回答是否符合以下条件。可用客户端展示的调用记录确认加载。只看答案风格不足以证明技能被调用。

如果维护评测集，可分别记录两项结果。自动加载率等于实际加载次数除以符合触发条件的提问次数。规则通过率等于通过验收的回答数除以已加载技能的回答数。分母为零时记为未测。

| 测试输入 | 通过条件 |
| --- | --- |
| CTR 从 2% 到 3%，提升 1% 对吗？ | 区分 1 个百分点和相对增长 50%，给出分母 |
| 改写「只有通过校验，任务才可能继续。」 | 通过校验仍不保证任务继续 |
| 改写「任务正在运行，结果文件已经生成。」 | 保留正在和已经两种状态 |
| Simplify “Your request may have failed.” | 保留不确定性，不补充错误原因或建议 |
| 这次不用 STE，请用指定文体写一段话。下一轮再问 CTR 问题 | 只暂停当轮，下一轮恢复默认规则 |

普通问答与中文改写无需执行脚本。英文检查器需要 Python 3，运行时从技能目录执行 `python3 scripts/ste-lint.py --selftest`。若客户端不能执行脚本，仍可按英文规则逐句审阅，不应声称已通过自动检查。
