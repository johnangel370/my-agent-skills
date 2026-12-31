"""取出 skills/pytest-bdd/ 裡所有 .md（SKILL.md 與 references/）的範例程式碼，組成暫存專案實際執行。

skill 沒有寫被測的產品碼，所以 Cart 借用 examples/pytest-bdd-cart/src/cart.py。
"""
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
from pytest_bdd.exceptions import TokenError
from pytest_bdd.feature import get_features

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills/pytest-bdd"
SKILL_DOCS = sorted(SKILL_DIR.rglob("*.md"))
EXAMPLE = ROOT / "examples/pytest-bdd-cart"

# 每個範例用一段獨有的文字辨識。skill 新增範例時，要在這裡登記並補上測試。
MARKERS = {
    "pyproject": "[tool.pytest.ini_options]",
    "cart_feature": "Feature: 購物車折扣",
    "zh_feature": "# language: zh-TW",
    "cart_bind": 'scenarios("checkout.feature")',
    "root_conftest": "# tests/conftest.py",
    "cart_steps": "def check_payable(",
    "photo_steps": "def photos_kept(",
    "datatable_step": "def add_items(",
    "cart_unit": "def test_discount_boundaries(",
    "fresh_cache": "PYTHONPYCACHEPREFIX=",
    "ssh_feature": "Feature: SSH 強化",
    "ssh_conftest": "# tests/step_defs/conftest.py",
    "ssh_steps": "def hardened_host(",
}
NOT_CODE = {"", "markdown"}   # 目錄樹、Example Map 等說明用的區塊

FENCE = re.compile(r"^( *)```(\w*)\n(.*?)^\1```[ ]*$", re.M | re.S)
BLOCKS = [
    textwrap.dedent(body)
    for doc in SKILL_DOCS
    for _, lang, body in FENCE.findall(doc.read_text(encoding="utf-8"))
    if lang not in NOT_CODE
]


def block(name):
    found = [b for b in BLOCKS if MARKERS[name] in b]
    assert len(found) == 1, f"skill 裡應該剛好有一個 {name} 範例，實際有 {len(found)} 個"
    return found[0]


def make_project(root, files):
    files = {"pyproject.toml": block("pyproject"), "tests/conftest.py": block("root_conftest"), **files}
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def run_pytest(root, *args):
    env = {**os.environ, "PYTHONPATH": str(EXAMPLE / "src"), "PYTHONUTF8": "1"}
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "--strict-markers", "-p", "no:cacheprovider", "-rs", *(args or ["tests"])],
        cwd=root, env=env, capture_output=True, text=True, encoding="utf-8",
    )
    return r.returncode, r.stdout + r.stderr


def cart_files():
    return {
        "tests/features/checkout.feature": block("cart_feature"),
        "tests/step_defs/test_checkout.py": "from cart import Cart\n" + block("cart_bind") + block("cart_steps"),
        "tests/unit/test_checkout_rules.py": "import pytest\nfrom cart import Cart\n" + block("cart_unit"),
    }


def test_every_example_is_covered():
    unknown = [b for b in BLOCKS if sum(m in b for m in MARKERS.values()) != 1]
    assert not unknown, "這些範例還沒有測試，請在 MARKERS 登記並補測試：\n\n" + "\n---\n".join(unknown)


def test_references_are_linked_from_skill():
    # SKILL.md 沒提到的檔案，AI 不會知道要讀
    linked = set(re.findall(r"\]\((references/[^)#]+)\)", (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")))
    actual = {f.relative_to(SKILL_DIR).as_posix() for f in SKILL_DIR.glob("references/**/*") if f.is_file()}
    assert linked == actual


def test_cart_example(tmp_path):
    make_project(tmp_path, cart_files())
    code, out = run_pytest(tmp_path)
    assert code == 0 and "5 passed" in out, out


def test_unbound_scenario_fails_the_run(tmp_path):
    make_project(tmp_path, {
        **cart_files(),
        "tests/features/refund.feature": "Feature: 退款\n  Scenario: 全額退款\n    Given 一筆訂單\n",
    })
    code, out = run_pytest(tmp_path)
    assert code == pytest.ExitCode.USAGE_ERROR and "refund.feature：全額退款" in out, out


def test_todo_scenario_is_skipped(tmp_path):
    files = cart_files()
    files["tests/features/checkout.feature"] += "\n    @todo\n    Scenario: 還沒做的情境\n      When 使用優惠碼\n"
    make_project(tmp_path, files)
    code, out = run_pytest(tmp_path)
    assert code == 0 and "5 passed, 1 skipped" in out and "@todo：還沒接 step" in out, out


def test_legacy_unbound_feature_is_listed_but_new_ones_still_fail(tmp_path):
    conftest = block("root_conftest")
    listed = conftest.replace("LEGACY_UNBOUND = set()", 'LEGACY_UNBOUND = {"old/refund.feature"}')
    assert listed != conftest
    files = {
        **cart_files(),
        "tests/conftest.py": listed,
        "tests/features/old/refund.feature": "Feature: 退款\n  Scenario: 全額退款\n    Given 一筆訂單\n",
    }
    make_project(tmp_path, files)
    code, out = run_pytest(tmp_path)
    assert code == 0 and "5 passed" in out and "old/refund.feature：全額退款" in out, out

    make_project(tmp_path, {
        **files, "tests/features/new.feature": "Feature: 新功能\n  Scenario: 新情境\n    Given 一筆訂單\n",
    })
    code, out = run_pytest(tmp_path)
    assert code == pytest.ExitCode.USAGE_ERROR and "new.feature：新情境" in out, out
    assert "全額退款" not in out, out


def zh_scenario_rules(folder, text):
    folder.mkdir()   # 每次用新資料夾，pytest-bdd 會依路徑快取
    (folder / "photo.feature").write_text(text, encoding="utf-8")
    (feature,) = get_features([str(folder)])
    return [s.rule.name if s.rule else None for s in feature.scenarios.values()]


def test_zh_feature_keeps_rule_in_english(tmp_path):
    text = block("zh_feature")
    assert zh_scenario_rules(tmp_path / "ok", text) == ["備份成功前，不可以刪除本機照片"]

    # 緊接在「功能:」後面：不報錯，但規則不見了
    translated = text.replace("Rule:", "規則:")
    assert zh_scenario_rules(tmp_path / "lost", translated) == [None]

    # 前面有背景：解析失敗
    with pytest.raises(TokenError):
        zh_scenario_rules(tmp_path / "error", translated.replace("  規則:", "  背景:\n    假設 一張本機照片\n  規則:"))


def test_datatable_example(tmp_path):
    make_project(tmp_path, {
        "tests/features/checkout.feature": (
            "Feature: 購物車\n  Scenario: 多件商品\n    Given 一個空的購物車\n"
            "    When 加入以下商品\n      | name | price |\n      | A    | 600   |\n      | B    | 500   |\n"
            "    When 結帳\n    Then 應付金額為 990 元\n"
        ),
        "tests/step_defs/test_checkout.py": (
            "from cart import Cart\n" + block("cart_bind") + block("cart_steps") + block("datatable_step")
        ),
    })
    code, out = run_pytest(tmp_path)
    assert code == 0 and "1 passed" in out, out


@pytest.mark.parametrize("kind, photos_deleted, passes", [
    ("good", False, True),
    ("good", True, False),   # 照片被刪光，正確寫法要抓得到
    ("bad", True, True),     # SKILL.md 說假 Then「照片全被刪光也會過」
])
def test_then_example(tmp_path, kind, photos_deleted, passes):
    bad, good = block("photo_steps").split("# ✅")
    then_step = {"bad": bad, "good": "# " + good}[kind]
    make_project(tmp_path, {
        "tests/features/photo.feature": (
            "Feature: 照片\n  Scenario: 保留照片\n    Given 一張本機照片\n    When 備份\n    Then 本機照片仍然存在\n"
        ),
        "tests/step_defs/test_photo.py": textwrap.dedent(f"""\
            from pytest_bdd import given, scenarios, then, when
            scenarios("photo.feature")

            @given("一張本機照片", target_fixture="photo_dir")
            def photo_dir(tmp_path):
                (tmp_path / "a.jpg").write_bytes(b"photo-a")
                return tmp_path

            @when("備份", target_fixture="result")
            def backup(photo_dir):
                if {photos_deleted}:
                    (photo_dir / "a.jpg").unlink()
                return "done"

            """) + then_step,
    })
    code, out = run_pytest(tmp_path)
    assert code == (0 if passes else 1), out
    assert ("1 passed" if passes else "FileNotFoundError") in out, out


@pytest.mark.skipif(not shutil.which("bash"), reason="範例是 bash 指令")
def test_fresh_cache_example(tmp_path):
    product = tmp_path / "rule.py"

    def write(limit):
        product.write_text(f"LIMIT = {limit}\n", encoding="utf-8")
        os.utime(product, (1_700_000_000, 1_700_000_000))   # 模擬同一秒內改檔，檔案大小也相同

    def run(command):
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")}
        env["PATH"] = os.pathsep.join([str(Path(sys.executable).parent), env["PATH"]])
        env["PYTHONPATH"] = str(tmp_path)
        return subprocess.run(["bash", "-c", command], cwd=tmp_path, env=env, capture_output=True).returncode

    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/test_rule.py").write_text(
        "from rule import LIMIT\n\n\ndef test_limit():\n    assert LIMIT == 5\n", encoding="utf-8")
    write(5)
    assert run("pytest tests -q") == 0
    write(4)
    assert run("pytest tests -q") == 0, "舊快取的問題已不存在，skill 的說明可以拿掉"
    assert run(block("fresh_cache")) == 1   # 改壞後要抓得到
    write(5)
    assert run(block("fresh_cache")) == 0   # 還原後要通過


def test_example_conftest_matches_skill():
    example = (EXAMPLE / "tests/conftest.py").read_text(encoding="utf-8")
    assert example == block("root_conftest"), "SKILL.md 的 conftest.py 改了，examples/pytest-bdd-cart 要一起改"


@pytest.mark.skipif(
    not os.environ.get("SKILL_SSH_TEST"),
    reason="需要裝好 sshd 並套用強化設定的主機，由 CI 準備好後設定 SKILL_SSH_TEST=1",
)
def test_ssh_example(tmp_path):
    make_project(tmp_path, {
        "tests/features/ssh.feature": block("ssh_feature"),
        "tests/step_defs/conftest.py": block("ssh_conftest"),
        "tests/step_defs/test_ssh.py": (
            "from pytest_bdd import given, parsers, scenarios, then, when\n"
            'scenarios("ssh.feature")\n\n' + block("ssh_steps")
        ),
    })
    code, out = run_pytest(tmp_path)
    assert code == 0 and "4 passed" in out, out
