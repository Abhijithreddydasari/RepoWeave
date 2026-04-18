from dataclasses import dataclass

from app.analyzer.parser import ParsedFile


@dataclass(slots=True)
class SummaryResult:
    role: str
    summary: str
    is_entrypoint: bool


class HeuristicSummarizer:
    ENTRYPOINT_NAMES = {"main.py", "app.py", "index.js", "index.ts", "server.js", "server.ts"}
    CONFIG_MARKERS = {"config", "settings", "vite.config", "package.json", "pyproject.toml"}
    TEST_MARKERS = {"test_", "_test.", ".spec.", ".test.", "tests/"}

    def summarize(self, parsed_file: ParsedFile) -> SummaryResult:
        path = parsed_file.path.lower()
        name = path.rsplit("/", 1)[-1]
        is_entrypoint = name in self.ENTRYPOINT_NAMES

        if "tests/" in path or any(marker in name for marker in self.TEST_MARKERS):
            role = "test"
        elif any(marker in path for marker in self.CONFIG_MARKERS):
            role = "config"
        elif is_entrypoint:
            role = "entrypoint"
        elif "utils" in path or "helpers" in path:
            role = "utility"
        else:
            role = "module"

        parts: list[str] = []
        if is_entrypoint:
            parts.append("Likely application entrypoint")
        elif role == "test":
            parts.append("Test module")
        elif role == "config":
            parts.append("Configuration module")
        elif role == "utility":
            parts.append("Utility helpers")
        else:
            parts.append("Core module")

        if parsed_file.classes:
            parts.append(f"defines {len(parsed_file.classes)} class(es)")
        if parsed_file.functions:
            parts.append(f"defines {len(parsed_file.functions)} function(s)")
        if parsed_file.imports:
            parts.append(f"depends on {len(parsed_file.imports)} local module(s)")

        return SummaryResult(
            role=role,
            summary=". ".join(parts) + ".",
            is_entrypoint=is_entrypoint,
        )
