import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SYSTEM_DOCS = ROOT / "docs" / "system"


def _documented_text(filename: str) -> str:
    path = SYSTEM_DOCS / filename
    assert path.exists(), f"缺少系统文档：{path.relative_to(ROOT)}"
    return path.read_text(encoding="utf-8")


def _code_defined_tables() -> set[str]:
    pattern = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?data_asset\.([a-zA-Z0-9_]+)",
        re.IGNORECASE,
    )
    tables: set[str] = set()
    for base, suffix in ((ROOT / "schema", "*.sql"), (ROOT / "app", "*.py")):
        for path in base.rglob(suffix):
            tables.update(pattern.findall(path.read_text(encoding="utf-8")))
    return tables


def _frontend_routes() -> set[str]:
    app_root = ROOT / "frontend" / "src" / "app"
    routes = set()
    for page in app_root.rglob("page.tsx"):
        relative = page.parent.relative_to(app_root).as_posix()
        routes.add("/" if relative == "." else f"/{relative}")
    return routes - {"/"}


def test_database_dictionary_covers_every_code_defined_table():
    document = _documented_text("database-dictionary.md")
    missing = sorted(table for table in _code_defined_tables() if f"`{table}`" not in document)
    assert not missing, f"数据库字典遗漏表：{missing}"


def test_functional_overview_covers_every_frontend_page_route():
    document = _documented_text("functional-overview.md")
    missing = sorted(route for route in _frontend_routes() if f"`{route}`" not in document)
    assert not missing, f"功能说明遗漏页面路由：{missing}"


def test_system_documentation_index_links_deliverables():
    index = _documented_text("README.md")
    assert "database-dictionary.md" in index
    assert "functional-overview.md" in index


def test_root_readme_no_longer_describes_first_stage_only():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "不包含旧前端和旧后端" not in readme


def test_delivered_markdown_does_not_contain_plaintext_credentials():
    paths = [
        ROOT / "README.md",
        SYSTEM_DOCS / "README.md",
        SYSTEM_DOCS / "database-dictionary.md",
        SYSTEM_DOCS / "functional-overview.md",
    ]
    credential_patterns = (
        re.compile(r"postgresql://[^\s:/]+:[^\s@]+@", re.IGNORECASE),
        re.compile(r"\bsk-[A-Za-z0-9_-]{12,}"),
        re.compile(r"\bapi_key\s*=\s*(?!<|\$\{|your_)[^\s]+", re.IGNORECASE),
    )
    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in credential_patterns:
            assert not pattern.search(text), f"{path.relative_to(ROOT)} 疑似包含明文凭据"
