from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path


SUPPORTED_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx"}
IGNORED_DIRS = {".git", "node_modules", "dist", "build", ".next", "coverage", "venv", ".venv", "__pycache__"}


@dataclass(slots=True)
class ParsedFile:
    path: str
    imports: set[str] = field(default_factory=set)
    functions: list[str] = field(default_factory=list)
    classes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ParsedRepository:
    files: dict[str, ParsedFile]


class RepositoryParser:
    IMPORT_RE = re.compile(
        r"""(?:import\s+(?:.+?\s+from\s+)?|require\()\s*['"](?P<target>[^'"]+)['"]\)?""",
        re.MULTILINE,
    )

    def __init__(self, repo_root: Path) -> None:
        self.repo_root = repo_root

    def parse(self) -> ParsedRepository:
        files: dict[str, ParsedFile] = {}
        candidates = list(self._iter_source_files())
        module_index = self._build_module_index(candidates)

        for file_path in candidates:
            relative_path = self._relative(file_path)
            parsed_file = ParsedFile(path=relative_path)
            if file_path.suffix == ".py":
                self._parse_python(file_path, parsed_file, module_index)
            else:
                self._parse_javascript(file_path, parsed_file)
            files[relative_path] = parsed_file

        return ParsedRepository(files=files)

    def _iter_source_files(self) -> list[Path]:
        files: list[Path] = []
        for path in self.repo_root.rglob("*"):
            if not path.is_file():
                continue
            if any(part in IGNORED_DIRS for part in path.relative_to(self.repo_root).parts):
                continue
            if path.suffix.lower() in SUPPORTED_EXTENSIONS:
                files.append(path)
        return files

    def _build_module_index(self, files: list[Path]) -> dict[str, str]:
        index: dict[str, str] = {}
        for file_path in files:
            relative_path = self._relative(file_path)
            without_suffix = relative_path.rsplit(".", 1)[0]
            dotted = without_suffix.replace("/", ".")
            index[dotted] = relative_path
            if dotted.endswith(".__init__"):
                index[dotted[: -len(".__init__")]] = relative_path
        return index

    def _parse_python(self, file_path: Path, parsed_file: ParsedFile, module_index: dict[str, str]) -> None:
        try:
            tree = ast.parse(file_path.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            return
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                parsed_file.functions.append(node.name)
            elif isinstance(node, ast.AsyncFunctionDef):
                parsed_file.functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                parsed_file.classes.append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    resolved = self._resolve_python_module(alias.name, module_index)
                    if resolved and resolved != parsed_file.path:
                        parsed_file.imports.add(resolved)
            elif isinstance(node, ast.ImportFrom):
                for resolved in self._resolve_python_from_import(file_path, node, module_index):
                    if resolved != parsed_file.path:
                        parsed_file.imports.add(resolved)

    def _resolve_python_from_import(
        self,
        file_path: Path,
        node: ast.ImportFrom,
        module_index: dict[str, str],
    ) -> set[str]:
        base_module = self._python_import_base(file_path, node)
        resolved_imports: set[str] = set()

        for alias in node.names:
            if alias.name == "*":
                continue
            alias_module = f"{base_module}.{alias.name}" if base_module else alias.name
            resolved = self._resolve_python_module(alias_module, module_index)
            if resolved:
                resolved_imports.add(resolved)

        base_resolved = self._resolve_python_module(base_module, module_index) if base_module else None
        if base_resolved and (not resolved_imports or not base_resolved.endswith("__init__.py")):
            resolved_imports.add(base_resolved)

        return resolved_imports

    def _python_import_base(self, file_path: Path, node: ast.ImportFrom) -> str:
        if node.level == 0:
            return node.module or ""

        relative_path = file_path.relative_to(self.repo_root)
        package_parts = list(relative_path.parent.parts)
        if relative_path.name == "__init__.py":
            package_parts = list(relative_path.parent.parts)

        keep_count = max(0, len(package_parts) - (node.level - 1))
        base_parts = package_parts[:keep_count]
        if node.module:
            base_parts.extend(node.module.split("."))
        return ".".join(base_parts)

    def _resolve_python_module(self, module_name: str, module_index: dict[str, str]) -> str | None:
        if module_name in module_index:
            return module_index[module_name]

        candidate = f"{module_name.replace('.', '/')}.py"
        if candidate in module_index.values():
            return candidate
        return None

    def _parse_javascript(self, file_path: Path, parsed_file: ParsedFile) -> None:
        content = file_path.read_text(encoding="utf-8")
        for match in self.IMPORT_RE.finditer(content):
            target = match.group("target")
            resolved = self._resolve_js_import(file_path, target)
            if resolved:
                parsed_file.imports.add(resolved)

    def _resolve_js_import(self, source_file: Path, target: str) -> str | None:
        if not target.startswith("."):
            return None
        base = (source_file.parent / target).resolve()
        candidates = []
        if base.suffix:
            candidates.append(base)
        else:
            for suffix in (".js", ".jsx", ".ts", ".tsx"):
                candidates.append(base.with_suffix(suffix))
            for suffix in (".js", ".jsx", ".ts", ".tsx"):
                candidates.append(base / f"index{suffix}")
        for candidate in candidates:
            try:
                relative = candidate.relative_to(self.repo_root)
            except ValueError:
                continue
            if candidate.exists():
                return self._relative(relative)
        return None

    def _relative(self, file_path: Path) -> str:
        if file_path.is_absolute():
            file_path = file_path.relative_to(self.repo_root)
        return file_path.as_posix()
