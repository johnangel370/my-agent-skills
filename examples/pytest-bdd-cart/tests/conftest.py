# tests/conftest.py
from pathlib import Path

import pytest
from pytest_bdd.feature import get_features
from pytest_bdd.scenario import scenario_wrapper_template_registry

TESTS = Path(__file__).resolve().parent


def pytest_bdd_apply_tag(tag, function):
    if tag == "todo":
        pytest.mark.skip(reason="@todo：還沒接 step")(function)
        return True
    return None   # 其他 tag 照常變成 marker


@pytest.hookimpl(tryfirst=True)   # 在 -k / -m 篩選之前檢查
def pytest_collection_modifyitems(config, items):
    dirs = [d for d in ((config.invocation_params.dir / a).resolve() for a in config.args) if d.is_dir()]
    if not all(any(f.is_relative_to(d) for d in dirs) for f in TESTS.rglob("test_*.py")):
        return   # 只跑部分檔案時不檢查
    bound = set()
    for item in items:
        s = scenario_wrapper_template_registry.get(getattr(item, "obj", None))
        if s:
            bound.add((Path(s.feature.filename).resolve(), s.name))
    missing = [
        f"{Path(f.filename).name}：{name}"
        for f in get_features([str(TESTS / "features")])
        for name in f.scenarios
        if (Path(f.filename).resolve(), name) not in bound
    ]
    if missing:
        raise pytest.UsageError("沒有綁定測試的情境：\n" + "\n".join(missing))
