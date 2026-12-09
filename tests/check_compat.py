"""Check a staged copy and optionally query real local client catalogs, without a model call."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "asd-ste100"
CLIENTS = ("codex", "claude", "opencode", "gemini", "copilot")


def require(value, message):
    if not value:
        raise RuntimeError(message)


def stage(home, parent):
    dest = home / parent / "skills" / NAME
    dest.mkdir(parents=True)
    for rel in ("SKILL.md", "LICENSE"):
        shutil.copyfile(ROOT / rel, dest / rel)
    for rel in ("references", "examples", "scripts", "agents", "assets"):
        shutil.copytree(ROOT / rel, dest / rel, ignore=shutil.ignore_patterns("__pycache__"))
    return dest


def check_import_copy(staged):
    """The subdirectory must work when an importer discards the repository root."""
    package = ROOT / "skills" / NAME

    def files(folder):
        paths = {}
        for path in folder.rglob("*"):
            if "__pycache__" in path.parts or path.name == ".DS_Store":
                continue
            require(not path.is_symlink(), f"unexpected symlink: {path}")
            if path.is_file():
                paths[path.relative_to(folder)] = path.read_bytes()
        return paths

    source, copy = files(staged), files(package)
    changed = sorted(str(p) for p in source.keys() | copy.keys() if source.get(p) != copy.get(p))
    require(not changed, f"skills/{NAME} differs from the root package: {changed}")
    print(f"PASS  skills/{NAME} matches all {len(source)} package files")


def check_files(skill, spec):
    body = (skill / "SKILL.md").read_text(encoding="utf-8")
    header = body.split("---\n", 2)
    require(len(header) == 3 and not header[0], "missing YAML frontmatter")
    require("name: " + skill.name in header[1].splitlines(), "wrong installed skill name")
    # This project keeps its description on one line. Use --spec for the reference parser.
    description = re.search(r"^description: (.+)$", header[1], re.M)
    require(description and 0 < len(description[1].strip(' "')) <= 1024, "bad description")
    for path in re.findall(r"`((?:references|scripts|examples|assets)/[^`]+)`", body):
        require((skill / path).is_file(), "missing resource " + path)
    require((skill / "assets/icon.svg").is_file(), "missing icon")
    if spec:
        from skills_ref import validate
        errors = validate(skill)
        require(not errors, str(errors))
        print("PASS  skills-ref")
    subprocess.run([sys.executable, str(skill / "scripts/ste-lint.py"), "--selftest"],
                   check=True, cwd=skill.parent, timeout=45)
    out = subprocess.check_output([sys.executable, str(skill / "scripts/ste_prompt.py")],
                                  cwd=skill.parent, timeout=10).decode("utf-8")
    require("## 中文核心规则" in out and "必要条件" in out and "领域信息保护" in out
            and "references/" not in out and "scripts/" not in out, "prompt export incomplete")
    print("PASS  staged files, English linter and standalone Chinese prompt")


def probe(client, path, work, env):
    exe = shutil.which(client, path=env["PATH"])
    require(exe, f"{client} not found on PATH")

    def run(args, messages=None):
        data = "".join(json.dumps(msg) + "\n" for msg in (messages or []))
        p = subprocess.run([exe, *args], cwd=work, env=env, input=data, text=True,
                           capture_output=True, encoding="utf-8", timeout=35)
        require(p.returncode == 0, f"{client} exited {p.returncode}: {p.stderr[-400:]}")
        return p.stdout

    entry = path / "SKILL.md"
    if client == "codex":
        # Keep stdio open until the reply arrives. Sending EOF early can cancel skills/list.
        proc = subprocess.Popen([exe, "app-server", "--listen", "stdio://"], cwd=work,
                                env=env, text=True, encoding="utf-8", stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        from threading import Timer
        timer = Timer(35, proc.kill)
        timer.start()
        try:
            def request(method, params, rid=None):
                msg = {"method": method, "params": params}
                if rid is not None:
                    msg["id"] = rid
                print(json.dumps(msg), file=proc.stdin, flush=True)
                if rid is None:
                    return
                for line in proc.stdout:
                    reply = json.loads(line)
                    if reply.get("id") == rid:
                        require("result" in reply, f"{method} failed: {reply.get('error')}")
                        return reply["result"]
                raise RuntimeError("Codex closed stdio before " + method)
            request("initialize", {"clientInfo": {"name": "ste_probe", "version": "1.0"}}, 1)
            request("initialized", {})
            data = request("skills/list", {"cwds": [str(work)], "forceReload": True}, 2)
            ok = any(s["name"] == NAME and s["enabled"] and s.get("path") == str(entry)
                     for row in data["data"] for s in row["skills"])
        finally:
            timer.cancel()
            proc.kill()
            proc.wait()
    elif client == "claude":
        raw = run(["-p", "--input-format", "stream-json", "--output-format", "stream-json",
                   "--verbose", "--no-session-persistence", "--strict-mcp-config"],
                  [{"type": "control_request", "request_id": "ste",
                    "request": {"subtype": "initialize"}}])
        ok = any(cmd["name"] == NAME for line in raw.splitlines() if line.strip()
                 for cmd in json.loads(line).get("response", {}).get("response", {}).get("commands", []))
    elif client == "opencode":
        ok = any(s.get("name") == NAME and s.get("location") == str(entry)
                 and "中文核心规则" in s.get("content", "") for s in json.loads(run(["debug", "skill"])))
    elif client == "gemini":
        raw = run(["skills", "list", "--all"])
        ok = NAME + " [Enabled]" in raw and str(entry) in raw
    elif client == "copilot":
        ok = any(s.get("name") == NAME and s.get("enabled") and s.get("path") == str(path)
                 for s in json.loads(run(["skill", "list", "--json"])))
    require(ok, f"{client}: expected skill missing or response format changed")
    print("PASS ", client, run(["--version"]).strip().splitlines()[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", action="store_true", help="require the skills-ref package")
    parser.add_argument("--clients", nargs="+", choices=CLIENTS, default=[])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="ste-") as tmp:
        root = Path(tmp).resolve()
        work = root / "empty"
        work.mkdir()
        staged = stage(root / "package", ".agents")
        check_import_copy(staged)
        check_files(staged, args.spec)
        for client in args.clients:
            home = root / client
            skill = stage(home, ".claude" if client == "claude" else ".agents")
            (home / ".codex").mkdir()
            env = dict(PATH=os.environ["PATH"], HOME=str(home), CODEX_HOME=str(home / ".codex"),
                       XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
                       XDG_CACHE_HOME=str(home / ".cache"), XDG_STATE_HOME=str(home / ".local/state"),
                       DO_NOT_TRACK="1", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                       OPENCODE_DISABLE_AUTOUPDATE="1", OPENCODE_DISABLE_MODELS_FETCH="1",
                       LANG="C.UTF-8", NO_COLOR="1")
            probe(client, skill, work, env)


if __name__ == "__main__":
    main()
