"""REPO_MAP.md dosyasını AST ve Markdown başlıklarından deterministik olarak üret."""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING_RE = re.compile(r"^(#{1,2})[ \t]+(.+?)[ \t]*$")
EXCLUDED_DOC_DIRS = {"skills", "sonuclar"}
MISSING = object()


def _format_arg(arg: ast.arg, default=MISSING) -> str:
    text = arg.arg
    if arg.annotation is not None:
        text += ": " + ast.unparse(arg.annotation)
    if default is not MISSING:
        text += " = " + ast.unparse(default)
    return text


def format_signature(arguments: ast.arguments) -> str:
    """ast.arguments düğümünü parametre imzası metnine çevirir."""
    parts: list[str] = []
    positional = list(arguments.posonlyargs) + list(arguments.args)
    defaults = [MISSING] * (len(positional) - len(arguments.defaults)) + list(arguments.defaults)
    posonly_count = len(arguments.posonlyargs)

    for index, (arg, default) in enumerate(zip(positional, defaults)):
        parts.append(_format_arg(arg, default))
        if posonly_count and index + 1 == posonly_count:
            parts.append("/")

    if arguments.vararg is not None:
        parts.append("*" + _format_arg(arguments.vararg))
    elif arguments.kwonlyargs:
        parts.append("*")

    for arg, default in zip(arguments.kwonlyargs, arguments.kw_defaults):
        value = MISSING if default is None else default
        parts.append(_format_arg(arg, value))

    if arguments.kwarg is not None:
        parts.append("**" + _format_arg(arguments.kwarg))

    return "(" + ", ".join(parts) + ")"


def _function_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefix = "async def " if isinstance(node, ast.AsyncFunctionDef) else "def "
    return prefix + node.name + format_signature(node.args)


def _class_signature(node: ast.ClassDef) -> str:
    bases = ", ".join(ast.unparse(base) for base in node.bases)
    return "class " + node.name + ("(" + bases + ")" if bases else "")


def _module_description(tree: ast.Module) -> str:
    docstring = ast.get_docstring(tree, clean=True) or ""
    for line in docstring.splitlines():
        if line.strip():
            return re.sub(r"\s+", " ", line).strip()
    return "(modül açıklaması yok)"


def _sorted_files(directory: Path, pattern: str) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(
        (path for path in directory.rglob(pattern) if path.is_file()),
        key=lambda path: path.relative_to(ROOT).as_posix(),
    )


def _src_lines() -> list[str]:
    paths = _sorted_files(ROOT / "src", "*.py")
    lines = [f"## src/ — {len(paths)} Python dosyası", ""]
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        lines.append(f"- `{rel}` — {_module_description(tree)}")
        classes = sorted(
            (n for n in tree.body if isinstance(n, ast.ClassDef)), key=lambda n: n.name
        )
        functions = sorted(
            (n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
            key=lambda n: n.name,
        )
        symbols = sorted(
            [(n.name, n) for n in classes] + [(n.name, n) for n in functions],
            key=lambda item: item[0],
        )
        if not symbols:
            lines.append("  - Sınıf veya fonksiyon tanımı yok.")
        for _, node in symbols:
            if isinstance(node, ast.ClassDef):
                lines.append(f"  - `{_class_signature(node)}`")
                methods = sorted(
                    (n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))),
                    key=lambda n: n.name,
                )
                for method in methods:
                    lines.append(f"    - `{_function_signature(method)}`")
            else:
                lines.append(f"  - `{_function_signature(node)}`")
    return lines


def _count_tests(tree: ast.Module) -> int:
    return sum(
        1
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_")
    )


def _test_lines() -> list[str]:
    paths = _sorted_files(ROOT / "tests", "test_*.py")
    entries = []
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        entries.append((path.relative_to(ROOT).as_posix(), _count_tests(tree)))
    total = sum(count for _, count in entries)
    lines = [f"## tests/ — {len(entries)} test dosyası, {total} test fonksiyonu", ""]
    lines.extend(f"- `{rel}` — {count} test fonksiyonu" for rel, count in entries)
    return lines


def _headings(text: str) -> list[str]:
    headings: list[str] = []
    fence = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if not fence:
                fence = marker
            elif fence == marker:
                fence = ""
            continue
        if fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            title = re.sub(r"[ \t]+#+$", "", match.group(2)).strip()
            headings.append(f"{match.group(1)} {title}")
    return headings


def _doc_lines() -> list[str]:
    paths = [
        path for path in _sorted_files(ROOT / "docs", "*.md")
        if not EXCLUDED_DOC_DIRS.intersection(path.relative_to(ROOT).parts[:-1])
    ]
    lines = [f"## docs/ — {len(paths)} Markdown belgesi", ""]
    for path in paths:
        rel = path.relative_to(ROOT).as_posix()
        headings = _headings(path.read_text(encoding="utf-8"))
        summary = " · ".join(headings) if headings else "(# veya ## başlığı yok)"
        lines.append(f"- `{rel}` — {summary}")
    return lines


def build_map() -> str:
    lines = [
        "# REPO_MAP",
        "",
        "Otomatik üretilir: `python3 scripts/update_map.py` (elle düzenleme; zaman damgası içermez).",
        "",
    ]
    for section in (_src_lines(), _test_lines(), _doc_lines()):
        lines.extend(section)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    content = build_map()
    target = ROOT / "REPO_MAP.md"
    if not target.exists() or target.read_text(encoding="utf-8") != content:
        target.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
