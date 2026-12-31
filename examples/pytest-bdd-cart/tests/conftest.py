# tests/conftest.py
from pathlib import Path

import pytest
from pytest_bdd.feature import get_features
from pytest_bdd.scenario import scenario_wrapper_template_registry

TESTS = Path(__file__).resolve().parent
# 導入前就有、還沒接 step 的 .feature（相對於 features/ 的路徑）。只能減少，不能新增
LEGACY_UNBOUND = set()
LEGACY_KEY = pytest.StashKey()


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
    missing, legacy = [], []
    for f in get_features([str(TESTS / "features")]):
        path = Path(f.filename).resolve()
        rel = path.relative_to(TESTS / "features").as_posix()
        for name in f.scenarios:
            if (path, name) not in bound:
                (legacy if rel in LEGACY_UNBOUND else missing).append(f"{rel}：{name}")
    if missing:
        raise pytest.UsageError("沒有綁定測試的情境：\n" + "\n".join(missing))
    config.stash[LEGACY_KEY] = legacy


def pytest_terminal_summary(terminalreporter, config):
    legacy = config.stash.get(LEGACY_KEY, [])
    if legacy:
        terminalreporter.section(f"舊檔還沒接 step 的情境：{len(legacy)} 個")
        for line in legacy:
            terminalreporter.write_line(line)
