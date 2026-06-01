from pathlib import Path

from app.analyzer.parser import RepositoryParser


def test_repository_parser_extracts_python_imports(tmp_path: Path) -> None:
    package_dir = tmp_path / "sample"
    package_dir.mkdir()
    source = package_dir / "main.py"
    (package_dir / "utils.py").write_text("VALUE = 1\n", encoding="utf-8")
    (package_dir / "core.py").write_text("runner = object()\n", encoding="utf-8")
    source.write_text(
        "import sample.utils\nfrom sample.core import runner\n",
        encoding="utf-8",
    )

    parser = RepositoryParser(tmp_path)
    parsed = parser.parse()

    node = parsed.files["sample/main.py"]
    assert "sample/utils.py" in node.imports
    assert "sample/core.py" in node.imports


def test_repository_parser_extracts_relative_python_imports(tmp_path: Path) -> None:
    package_dir = tmp_path / "sample"
    package_dir.mkdir()
    (package_dir / "__init__.py").write_text("", encoding="utf-8")
    (package_dir / "utils.py").write_text("VALUE = 1\n", encoding="utf-8")
    (package_dir / "core.py").write_text("runner = object()\n", encoding="utf-8")
    (package_dir / "main.py").write_text(
        "from . import utils\nfrom .core import runner\n",
        encoding="utf-8",
    )

    parser = RepositoryParser(tmp_path)
    parsed = parser.parse()

    node = parsed.files["sample/main.py"]
    assert "sample/utils.py" in node.imports
    assert "sample/core.py" in node.imports


def test_repository_parser_extracts_module_imported_from_package(tmp_path: Path) -> None:
    package_dir = tmp_path / "sample"
    package_dir.mkdir()
    (package_dir / "__init__.py").write_text("", encoding="utf-8")
    (package_dir / "utils.py").write_text("VALUE = 1\n", encoding="utf-8")
    (package_dir / "main.py").write_text("from sample import utils\n", encoding="utf-8")

    parser = RepositoryParser(tmp_path)
    parsed = parser.parse()

    assert "sample/utils.py" in parsed.files["sample/main.py"].imports


def test_repository_parser_keeps_python_file_when_ast_parse_fails(tmp_path: Path) -> None:
    source = tmp_path / "broken.py"
    source.write_text(
        "initial_poses{b} = p.getPositionAndOrientation(b)\n",
        encoding="utf-8",
    )

    parser = RepositoryParser(tmp_path)
    parsed = parser.parse()

    assert "broken.py" in parsed.files
    assert parsed.files["broken.py"].imports == set()


def test_repository_parser_extracts_js_and_require_imports(tmp_path: Path) -> None:
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    source = src_dir / "index.js"
    source.write_text(
        "import helper from './helper';\nimport './setup';\nconst lib = require('./lib');\n",
        encoding="utf-8",
    )
    (src_dir / "helper.js").write_text("export default 1;\n", encoding="utf-8")
    (src_dir / "setup.js").write_text("console.log('x');\n", encoding="utf-8")
    (src_dir / "lib.js").write_text("module.exports = {};\n", encoding="utf-8")

    parser = RepositoryParser(tmp_path)
    parsed = parser.parse()

    node = parsed.files["src/index.js"]
    assert "src/helper.js" in node.imports
    assert "src/setup.js" in node.imports
    assert "src/lib.js" in node.imports
