import ast
from pathlib import Path


def test_regression_crud_uses_valid_typing_generic_without_walrus() -> None:
    """Ensure CRUDRegressionReport uses imported Any without walrus assignment."""
    source = Path("backend/app/crud/regression.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    named_exprs = [node for node in ast.walk(tree) if isinstance(node, ast.NamedExpr)]
    assert named_exprs == []

    typing_imports = [
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "typing"
        for alias in node.names
    ]
    assert "Any" in typing_imports
