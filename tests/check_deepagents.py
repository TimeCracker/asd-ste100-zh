"""Exercise Deep Agents discovery and read_file with a scripted model, offline."""
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend
from langchain_core.callbacks.base import BaseCallbackHandler
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage

from check_compat import stage, require


class Model(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


class Capture(BaseCallbackHandler):
    def __init__(self):
        self.prompts = []

    def on_chat_model_start(self, serialized, messages, **kwargs):
        self.prompts.append(messages[0][0].text)


def check():
    with TemporaryDirectory() as tmp:
        stage(Path(tmp), ".agents")
        entry = "/.agents/skills/asd-ste100/SKILL.md"
        capture = Capture()
        model = Model(responses=[
            AIMessage(content="", tool_calls=[
                {"name": "read_file", "args": {"file_path": entry}, "id": "read-ste"}
            ]),
            AIMessage(content="done"),
        ])
        agent = create_deep_agent(
            model=model, backend=FilesystemBackend(root_dir=tmp, virtual_mode=True),
            skills=["/.agents/skills/"],
        )
        result = agent.invoke({"messages": [{"role": "user", "content": "Check STE."}]},
                              config={"callbacks": [capture]})
        require(entry in capture.prompts[0], "missing catalog entry")
        require(any(m.type == "tool" and "中文核心规则" in m.text for m in result["messages"]),
                "read_file did not return STE instructions")
        print("PASS  deepagents", version("deepagents"), "catalog and read_file (scripted model)")


if __name__ == "__main__":
    check()
