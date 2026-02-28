"""
Python source code analyzer.
Extracts import statements, function calls, and decorator references.
"""

import re
from app.analyzers.base_analyzer import BaseAnalyzer


class PythonAnalyzer(BaseAnalyzer):
    @property
    def language_name(self) -> str:
        return "Python"

    @property
    def file_extensions(self) -> list[str]:
        return [".py"]

    _IMPORT_RE = re.compile(r"^\s*import\s+([\w.]+(?:\s*,\s*[\w.]+)*)")
    _FROM_IMPORT_RE = re.compile(r"^\s*from\s+([\w.]+)\s+import\s+(.+)")
    _FUNC_CALL_RE = re.compile(r"\b([a-zA-Z_][\w]*(?:\.[a-zA-Z_][\w]*)*)\s*\(")
    _DECORATOR_RE = re.compile(r"^\s*@([a-zA-Z_][\w]*(?:\.[a-zA-Z_][\w]*)*)")

    def extract_tokens(self, file_path: str) -> list[tuple[str, int, str]]:
        lines = self._read_file(file_path)
        tokens = []

        for line_no, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            m = self._IMPORT_RE.match(stripped)
            if m:
                modules = m.group(1).split(",")
                for mod in modules:
                    mod = mod.strip()
                    tokens.append((mod, line_no, stripped))
                    parts = mod.split(".")
                    if len(parts) > 1:
                        for part in parts:
                            if len(part) >= 3:
                                tokens.append((part, line_no, stripped))
                continue

            m = self._FROM_IMPORT_RE.match(stripped)
            if m:
                module = m.group(1).strip()
                imports = m.group(2).strip()
                tokens.append((module, line_no, stripped))
                for imp in re.split(r"[,\s]+", imports):
                    imp = imp.strip().rstrip(")")
                    if imp and imp != "(" and not imp.startswith("#"):
                        tokens.append((imp, line_no, stripped))
                continue

            m = self._DECORATOR_RE.match(stripped)
            if m:
                tokens.append((m.group(1), line_no, stripped))

            for m in self._FUNC_CALL_RE.finditer(stripped):
                call = m.group(1)
                if call not in _PY_KEYWORDS and len(call) >= 3:
                    tokens.append((call, line_no, stripped))
                    parts = call.split(".")
                    if len(parts) > 1:
                        for part in parts:
                            if len(part) >= 3 and part not in _PY_KEYWORDS:
                                tokens.append((part, line_no, stripped))

        return tokens


_PY_KEYWORDS = {
    "False", "None", "True", "and", "as", "assert", "async", "await",
    "break", "class", "continue", "def", "del", "elif", "else", "except",
    "finally", "for", "from", "global", "if", "import", "in", "is",
    "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
    "while", "with", "yield", "print", "len", "range", "str", "int",
    "float", "list", "dict", "set", "tuple", "type", "isinstance",
    "super", "self", "cls",
}
