"""Export the Chinese answer style for hosts with no skill or file loader."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def build_prompt():
    """Return trusted, standalone instructions. Append to the host's existing prompt."""
    body = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    details = (ROOT / "references/chinese-answer-rules.md").read_text(encoding="utf-8")
    first, last = "## 中文核心规则", "## 图中规则如何迁移"
    if body.count(first) != 1 or body.count(last) != 1 or body.index(first) >= body.index(last):
        raise ValueError("SKILL.md headings changed. Review the prompt exporter.")
    core = body[body.index(first):body.index(last)].strip()
    return "\n\n".join([
        "# STE 中文回答风格",
        "默认按以下规则回答中文问题或改写中文文本。保留用户指定的格式和文体。"
        "这份文本独立使用，不假定能访问文件、运行工具或跨会话记忆偏好。",
        core,
        details.strip(),
    ])


if __name__ == "__main__":
    sys.stdout.buffer.write((build_prompt() + "\n").encode("utf-8"))
