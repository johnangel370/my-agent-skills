# 主機與基礎設施驗收

用 `pytest-testinfra` 檢查主機最後的狀態。流程、確認時機和回報格式都照 `SKILL.md`，這裡只補充主機驗收特有的寫法。

基礎設施範例：

```gherkin
Feature: SSH 強化
  Scenario Outline: 不論來源，root 都不能登入，也不能用密碼
    Given 一台已套用 SSH 強化設定的主機
    When 查詢 "<user>" 從 "<addr>" 連線時的生效設定
    Then sshd 設定 PermitRootLogin 應為 no
    And sshd 設定 PasswordAuthentication 應為 no

    Examples:
      | user  | addr         |
      | root  | 203.0.113.10 |
      | root  | 10.20.0.5    |
      | alice | 10.20.0.5    |

  Scenario: 每個 Match 例外都有對應的驗收案例
    Given 一台已套用 SSH 強化設定的主機
    Then 設定中的 Match 條件只能有以下這些
      | 條件                 |
      | Address 10.20.0.0/16 |
```

testinfra 內建的 `host` fixture 靠 pytest 參數化產生，由 step 動態取用時會出現 `'SubRequest' object has no attribute 'param'`，所以在 `conftest.py` 自己定義一個：

```python
# tests/step_defs/conftest.py
import os
import pytest
import testinfra

@pytest.fixture
def host():
    # 例：TARGET_HOST=ssh://admin@bastion；預設驗收本機
    return testinfra.get_host(os.environ.get("TARGET_HOST", "local://"))
```

```python
@given("一台已套用 SSH 強化設定的主機")
def hardened_host(host):
    assert host.package("openssh-server").is_installed

@when(parsers.parse('查詢 "{user}" 從 "{addr}" 連線時的生效設定'), target_fixture="sshd")
def effective_sshd_config(host, user, addr):
    # -C 才會套用符合條件的 Match 區塊
    out = host.check_output(f"sudo sshd -T -C user={user},host=client,addr={addr}")
    return dict(line.split(" ", 1) for line in out.splitlines() if " " in line)

@then(parsers.parse("sshd 設定 {key} 應為 {value}"))
def sshd_option(sshd, key, value):
    assert sshd[key.lower()] == value

@then("設定中的 Match 條件只能有以下這些")
def matches_are_covered(host, datatable):
    # 有人新增 Match 卻沒補案例時，讓測試失敗，而不是默默通過
    r = host.run(r"sudo grep -rhiE '^\s*Match\s' /etc/ssh/sshd_config /etc/ssh/sshd_config.d")
    assert r.rc in (0, 1), r.stderr   # 1 = 沒有任何 Match
    found = {" ".join(line.split()[1:]).lower() for line in r.stdout.splitlines()}
    covered = {row[0].lower() for row in datatable[1:]}
    assert found <= covered, f"沒有驗收案例的 Match：{found - covered}"
```

驗**實際生效的設定**，不要只比對設定檔文字：sshd 採用先讀到的值，`sshd_config.d/` 的 drop-in 可能蓋掉主檔。只跑 `sshd -T` 也看不到 `Match` 例外，所以主機上每個 `Match` 條件，都要在 Examples 有對應的一列。

**涵蓋範圍本身也要有測試**，不能只寫在註解或回覆裡提醒。`sshd -T -C` 只回答你問到的連線，之後有人新增 `Match User deploy` 放行密碼，原本的案例仍會全綠；上面的 Match 清單情境就是用來擋這種情況。若設定從其他路徑 `Include`，掃描的路徑也要一起加上。
