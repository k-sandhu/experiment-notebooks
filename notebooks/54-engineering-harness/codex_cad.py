"""Codex CLI adapter for the matched CAD benchmark."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from harness import DATA, parse, read_json, save_json, trace, tracing

CODEX_MODELS = {"terra": "gpt-6.1-terra", "luna": "gpt-6-luna"}

class CodexCollector:
    def __init__(self, live=False, model=CODEX_MODELS["terra"]):
        self.model = model
        self.live = live
        self.connection = tracing() if live else None

    def call(self, case, step, prompt, repeat=0, schema=None):
        request = {
            "case": case["id"], "step": step, "repeat": repeat, "prompt": prompt, "model": self.model,
            "json_schema": schema, "backend": "codex exec", "protocol": "small-cad-codex-v1",
            "effort": "low", "timeout_s": 150, "sandbox": "read-only",
            "tools": {"shell_tool": False, "web_search": "disabled"},
            "ignore_user_config": True, "ephemeral": True,
        }
        key = hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()
        cache = DATA / "cache" / f"{key}.json"
        if cache.exists():
            row = read_json(cache)
            if row["request"] != request:
                raise ValueError(f"Cache does not match request: {cache}")
            return row
        if not self.live:
            raise FileNotFoundError(f"No cached reply for {self.model} / {case['id']} / {step}")
        start = dt.datetime.now(dt.timezone.utc)
        clock = time.monotonic()
        error = None
        response = None
        env = {name: value for name, value in os.environ.items() if name not in
               {"OPENAI_API_KEY", "OPENAI_BASE_URL"}}
        try:
            with TemporaryDirectory(prefix="cad-codex-") as temp:
                folder = Path(temp)
                output = folder / "last.json"
                schema_path = folder / "schema.json"
                save_json(schema_path, schema)
                command = [
                    shutil.which("codex.exe") or shutil.which("codex") or "codex",
                    "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                    "--skip-git-repo-check", "--sandbox", "read-only", "--disable", "shell_tool",
                    "-c", 'web_search="disabled"', "-c", 'model_reasoning_effort="low"',
                    "--model", self.model, "--output-schema", str(schema_path),
                    "--output-last-message", str(output), "-",
                ]
                process = subprocess.run(command, input=prompt, text=True, encoding="utf-8",
                                         errors="replace", capture_output=True, cwd=folder, env=env,
                                         timeout=request["timeout_s"])
                raw = output.read_text(encoding="utf-8") if output.exists() else ""
            banner = re.search(r"(?m)^model:\s*(\S+)", process.stderr)
            resolved = banner.group(1) if banner else None
            response = {"stdout": process.stdout, "stderr": process.stderr,
                        "configured_model": resolved, "structured_output": parse(raw),
                        "last_message": raw, "returncode": process.returncode}
            if process.returncode:
                error = f"CLI exit {process.returncode}"
            elif resolved != self.model:
                error = "The Codex CLI did not confirm the requested model"
            if resolved:
                response["modelUsage"] = {resolved: {}}
        except subprocess.TimeoutExpired:
            error = "CLI timeout"
        end = dt.datetime.now(dt.timezone.utc)
        row = {"key": key, "request": request, "response": response, "error": error,
               "elapsed_s": round(time.monotonic() - clock, 3), "started_utc": start.isoformat(),
               "ended_utc": end.isoformat()}
        save_json(cache, row)
        trace(self.connection, key, request, response, start, end)
        return row
