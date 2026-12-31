---
name: "pytest-bdd"
description: "Python BDD with pytest-bdd: Discovery, Gherkin .feature files, step definitions, red-green loop. Use for BDD, Gherkin, Given/When/Then, feature files, acceptance tests, pytest-bdd. Not for plain unit tests of internal algorithms, pure functions or private helpers."
---

# pytest-bdd 行為驅動開發

用「可執行的 Gherkin 情境」驅動開發：`.feature` 檔**就是**測試，不是另外一份文件。

**這份 skill 要達成的事**：AI 寫程式的速度比人看 code 快，所以由人審核情境，不必逐行看程式。要讓這件事成立，情境要少到看得完，而且每個情境都真的有驗證。

流程分三段：**Discovery → Formulation → Automation**。依任務需要從對應階段開始，已經完成的階段不要重做。

## 三個階段總覽

| 階段 | 目的 | 輸入 | 產出 | 進入下一段的條件 |
|---|---|---|---|---|
| **一、Discovery** | 在寫任何東西之前，先把「系統該怎麼表現」講清楚，找出規則、範例與還沒想到的情況 | 需求描述、issue、spec、口頭說明 | **Example Map**：規則 → 範例 → 未決問題 | 使用者確認規則與範例，未決問題都有答案（或明確延後） |
| **二、Formulation** | 把確認過的**重要規則**寫成業務人員也看得懂、又能被機器執行的規格 | Example Map | `tests/features/*.feature` | 使用者確認 `.feature` 內容 |
| **三、Automation** | 讓規格真的會跑，並用它驅動出實作；每個 Scenario 一輪紅 → 綠 → 重構 | `.feature` | step definitions + 產品程式碼，全部測試通過 | 「完成前檢查」全部打勾 |

為什麼要分段：Discovery 防止**做錯東西**，Formulation 讓需求變成**可驗收的共同語言**，Automation 確保**做對而且有證據**。跳過前兩段直接寫程式，`.feature` 就淪為事後補的文件。

## 如何使用

### 決定從哪個階段開始

| 手上有什麼 | 從哪裡開始 |
|---|---|
| 只有一句模糊的需求或想法 | 階段一 Discovery |
| 已有明確的驗收條件（spec、Given/When/Then、issue 裡的 AC） | 階段二 Formulation，先快速對一次規則有沒有漏 |
| 已有使用者確認過的 `.feature` 檔 | 階段三 Automation |
| 既有程式碼要補 BDD 覆蓋 | 階段一（從現有行為歸納規則）→ 二 → 三，紅燈階段改成「暫時改壞實作或斷言，確認測試抓得到」 |

開始時，用一句話告訴使用者從哪個階段開始、為什麼。

### 使用者可以這樣下指令

- `用 BDD 做「滿千打九折」功能` → 從 Discovery 開始
- `這是驗收條件，幫我寫成 feature 檔：…` → 從 Formulation 開始
- `tests/features/login.feature 已經確認了，開始實作` → 從 Automation 開始
- `只做到 Formulation 就好` → 產出 `.feature` 後停下，不寫實作
- `用 BDD 驗收這台主機的 SSH 設定` → 黑箱驗收（見後段），被測對象是主機而不是程式碼

### 每段結束都要停下來確認

階段一、二結束時，**把產出（Example Map／`.feature`）給使用者看，等確認後才進下一段**。使用者明確說「不用確認、直接做完」時才連續執行，並在最後一起回報各階段的產出。

**小範圍的工作可以合併成一次確認**：規則不超過兩三條、`[feature]` 情境大約 8 個以內時，把 Example Map 和 `.feature` 草稿放在同一份文件給使用者看。未決問題會改變規則本身時不要合併，先問清楚。不論分幾次，使用者確認情境之前都不寫 step 和產品程式碼。

## 何時用 / 不用

- **用**：使用者看得到的行為、驗收條件、API 契約、CLI 行為、主機或基礎設施的預期狀態（DevOps 驗收）。
- **放進 `.feature` 的只有「錯了會出事」的規則**，其餘範例用一般 pytest 測，判斷方式見階段一。
- **不用**：內部演算法、純函式、私有 helper。這些直接寫一般 pytest（有安裝 `superpowers:test-driven-development` 就交給它）。Gherkin 不是用來包 unit test 的。

## 階段一：Discovery（釐清行為）

**目的**：在寫任何情境或程式之前，先對齊「系統該怎麼表現」。這一段最便宜，錯誤在這裡發現的成本最低。
**產出**：Example Map（規則、範例、未決問題）。

動手寫情境前，先確認：

1. **規則（Rules）**：這個功能有哪幾條業務規則？
2. **範例（Examples）**：每條規則至少一個正常例、一個邊界例、一個錯誤例。
3. **範例放哪裡**：每個範例標上 `[feature]` 或 `[pytest]`。
   - `[feature]`：錯了會出事的規則，例如資料遺失、金額算錯、權限或資安漏洞、服務中斷，或使用者指定要親自審核的行為。每條規則留最少、最有代表性的範例。
   - `[pytest]`：其餘的邊界值、格式、進位等細節。測試一樣要寫，只是不佔用使用者的審核時間。
   - 臨界點弄錯就會出大事時（例如「滿 30 天才刪除照片」），它本身就是重要規則，標 `[feature]`。
   - 拿不準時標 `[feature]`，並請使用者決定。
4. **未決問題（Questions）**：有不清楚的地方就問使用者（有 AskUserQuestion 工具就用它），**不要自己假設**。

需求很模糊時，直接用下面的 Example Map 列出規則草案與未決問題來提問。有安裝 `superpowers:brainstorming` 可以先用它發想；需要正式 spec 且有安裝 `product-management:write-spec` 時，可用它產出 Given/When/Then 驗收條件。這些都是輔助，沒有也能完成本階段。

專案若有 `GLOSSARY.md` 或領域用語文件，先讀，讓情境用詞與領域語言一致。

產出格式（給使用者確認用）：

```markdown
## Example Map：滿額折扣

### 規則 1：滿 1000 元打九折
- [feature] 800 元 → 付 800 元（未達門檻）
- [feature] 1500 元 → 付 1350 元
- [pytest] 999 元 → 付 999 元（差 1 元）
- [pytest] 1000 元 → 付 900 元（剛好達標）

### 規則 2：折扣後金額無條件捨去
- [pytest] 1001 元 → 付 900 元（900.9 捨去）

### 未決問題
- ❓ 折扣是否和優惠碼併用？
- ❓ 運費算不算在門檻內？
```

紅卡（未決問題）太多，代表需求還沒成熟，先跟使用者釐清，不要硬進下一段。

## 階段二：Formulation（寫 .feature）

**目的**：把確認過的範例，寫成同時給人看（業務可讀）和給機器跑（可執行）的規格。`.feature` 是需求方與開發者之間的共同語言，也是之後的活文件。
**產出**：`tests/features/*.feature`。只寫 Example Map 裡標 `[feature]` 的範例：一條規則對應一個 `Rule:`，一個範例對應一個 Scenario 或 Examples 表格的一列。標 `[pytest]` 的留到階段三寫成一般測試。

### 目錄慣例

```
tests/
├── features/            # .feature 檔（業務可讀）
│   └── checkout.feature
├── step_defs/
│   ├── conftest.py      # 跨 feature 共用的 steps 與 fixtures
│   └── test_checkout.py # 一個 feature 對應一個 test 檔
├── unit/
│   └── test_checkout_rules.py # 標 [pytest] 的邊界值與細節
└── conftest.py          # @todo 與漏綁檢查，見階段三
```

`pyproject.toml`：

```toml
[tool.pytest.ini_options]
bdd_features_base_dir = "tests/features"
markers = ["smoke", "todo"]   # feature 裡用到的 @tag 都要在這裡註冊
```

若專案已有自己的目錄結構，沿用既有慣例，不要另起一套。

**動手前先查專案現有的 BDD 做法**：搜尋 `markers`、`pytest_bdd_apply_tag`、`pytest_collection_modifyitems` 和 `.feature` 裡的 `@tag`，並確認現有檢查實際涵蓋哪些目錄。

- 已有漏綁檢查就沿用，不要再加一套。它沒涵蓋這次的目錄時，告訴使用者。
- 同名標籤的意思可能不同。例如本 skill 的 `@todo` 是「還沒接 step，跳過」，有些專案的 `@todo` 是「目前會失敗，修好要拿掉」（strict xfail）。以專案的意思為準，本 skill 需要的標籤改用別的名字，例如 `@unbound`，hook 也一起改。

### 寫法規則

- **宣告式，不是命令式**：寫「做什麼」，不寫「怎麼點」。
  - ✅ `When 使用者以有效帳號登入`
  - ❌ `When 在 #username 輸入 "bob" 並點擊 #submit`
- **一個 Scenario 只驗一個行為**；Then 驗的是可觀察的結果，不是內部狀態。
- **Given 是狀態、When 是動作（通常只有一個）、Then 是結果。**
- 用 `Rule:` 把情境依業務規則分組；共同前置條件放 `Background:`。
- 只差資料的多個情境 → 用 `Scenario Outline` + `Examples`。
- 語言跟著專案與使用者走（中文情境完全可行，pytest-bdd 支援 Unicode step 與測試名稱）。
- 用 `# language: zh-TW` 寫中文關鍵字時，**`Rule:` 要保留英文**，它沒有中文版。寫成「規則:」時，有的位置會解析失敗；緊接在「功能:」後面時不會報錯，只會被當成說明文字，情境就失去規則分組。冒號後面的規則內容可以寫中文：
  ```gherkin
  # language: zh-TW
  功能: 照片備份
    Rule: 備份成功前，不可以刪除本機照片
      場景: 備份失敗時保留照片
        假設 一張本機照片
        當 備份失敗
        那麼 本機照片仍然存在
  ```

範例：

```gherkin
Feature: 購物車折扣
  Rule: 滿 1000 元打九折
    Background:
      Given 一個空的購物車

    @smoke
    Scenario Outline: 依總額計算應付金額
      Given 購物車有總額 <total> 元的商品
      When 結帳
      Then 應付金額為 <pay> 元

      Examples:
        | total | pay  |
        | 800   | 800  |
        | 1500  | 1350 |
```

**寫完 .feature 後，把情境給使用者確認，再進入 Automation。** 同時用一兩行列出哪些範例改放 pytest，讓使用者能要求移回來。情境就是驗收規格，方向錯了後面全錯。

**新情境要取代、合併或搬移既有情境時，逐句比對舊情境的每個 Given 和 Then**，列出新版少了哪些句子，以及各自的去處：留在新情境、改放 pytest，或刪除。跟草稿一起給使用者確認，不要只寫「由新情境取代」，否則舊規則會在沒人發現的情況下消失。

## 階段三：Automation（紅綠循環）

**目的**：讓 `.feature` 真的會執行，並由它驅動出最小、正確的實作。紅燈證明測試抓得到問題，綠燈證明行為已實作，重構讓程式碼保持乾淨。
**產出**：step definitions、產品程式碼，以及實際執行過的測試結果。
**節奏**：一個 Scenario 走完「綁定 → 紅 → 綠 → 重構」再換下一個，不要一次寫完所有 step 和實作。

鐵律：**沒看過測試失敗，就不准寫產品程式碼。** 沒看過它失敗，就不知道它是否真的測得到東西。每次只推進一個 Scenario。

**使用者確認後，實作期間不可修改 `.feature`**，包括改文字、刪情境、改 Examples 的數字。發現規格有錯或需要調整時，停下來說明原因並問使用者，同意後才改。唯一例外是情境接好 step 後拿掉它的 `@todo`。

### 與 superpowers:test-driven-development 的關係

本節已包含完整的紅綠循環，沒有安裝 superpowers 也能執行。若已安裝，可以搭配使用；規則衝突時，以本 skill 為準：

- **循環的單位是一個 Scenario**。`scenarios()` 會一次綁定全部情境，用 `pytest -k "情境名稱的一部分"` 逐一推進，其他還沒做的情境先不管。
- **範例一開始就通過時**，先確認它描述的是既有行為（例如「未達門檻不打折」），再暫時改壞實作，確認測試會失敗後還原。不要為了製造紅燈而改 `.feature`。
- **為既有程式或主機補驗收時**，沒有新的實作可以驅動。在副本上改壞實作或設定，確認測試抓得到；不要動到正式主機的設定。
- **完成標準是每個 Scenario 都通過**，不要求每個函式都有自己的測試。內部邏輯複雜時，才另外補 unit test。
- **規則或範例未經使用者確認前，不進入紅綠循環**，除非使用者說不用確認。

### 1. 綁定 feature

```python
# tests/step_defs/test_checkout.py
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("checkout.feature")   # 綁定整個 feature 的所有情境
```

優先用 `scenarios()`；只有單一情境需要特殊處理（額外 fixture、特殊 marker）時才用 `@scenario("x.feature", "情境名稱")`。

專案第一次使用時，在 `tests/conftest.py` 加上這兩個 hook（已有同名 hook 就合併）。沒有綁定的 `.feature`，pytest 預設**不會有任何提示**，測試照樣全綠：

```python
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
```

- **專案已有一批沒接 step 的 `.feature` 時**，把那些檔案的路徑填進 `LEGACY_UNBOUND`，例如 `{"01_login.feature"}`。它們只會列在測試結果最後，不會讓測試失敗；沒列進去的檔案照樣嚴格檢查。接好一個檔就從清單拿掉。不可把新檔加進去。回報時要告訴使用者還剩哪些檔。
- 漏綁的情境會讓 pytest 直接失敗；只跑單一檔案時不檢查，所以 CI 要跑整個 `tests/`。
- 還沒做的情境標 `@todo`，結果會顯示為 skipped。**只加 tag、沒有這個 hook，仍會因為缺 step 而失敗。** 不可為了變綠而把已確認的情境標成 `@todo`。
- 這段需要 pytest-bdd 9 以上。8.x 沒有 `scenario_wrapper_template_registry`，拿掉那行 import，改用 `s = getattr(getattr(item, "obj", None), "__scenario__", None)`。
- feature 檔不在 `tests/features`，或測試檔不叫 `test_*.py` 時，要改對應的路徑。

### 2. 紅：先確認失敗的原因正確

執行 `pytest tests/step_defs -q`，第一次通常是 `StepDefinitionNotFoundError`。

可用 `pytest --generate-missing --feature tests/features` 產生缺少的 step 骨架。**注意**：它不認得用 `parsers` 解析的 step，會把含 `<param>` 的 step 誤報為缺少，產出的骨架要手動改成 parser 版本，不要照貼。

補上 step definitions 後再跑一次，**失敗原因必須是「行為還沒實作」**（assertion 失敗、功能不存在），不能是 step 打錯字或 import 錯誤。

### 3. Step definitions 寫法

```python
@given("一個空的購物車", target_fixture="cart")
def empty_cart():
    return Cart()

@given(parsers.parse("購物車有總額 {total:d} 元的商品"))
def add_total(cart, total):
    cart.add(total)

@when("結帳", target_fixture="payable")
def checkout(cart):
    return cart.checkout()

@then(parsers.parse("應付金額為 {pay:d} 元"))
def check_payable(payable, pay):
    assert payable == pay
```

重點：

- **`Then` 必須驗證情境寫的那個結果**，而且做錯時一定會失敗。不可寫 `assert True`、`assert result is not None`、只檢查「沒有丟例外」，也不可把 assert 包在 `if` 或 `try/except` 裡讓它可能跳過：
  ```python
  # ❌ 照片全被刪光也會過
  @then("本機照片仍然存在")
  def photos_kept(result):
      assert result is not None

  # ✅ 直接檢查結果
  @then("本機照片仍然存在")
  def photos_kept(photo_dir):
      assert (photo_dir / "a.jpg").read_bytes() == b"photo-a"
  ```
- **狀態用 `target_fixture` 在 step 之間傳遞**，不要用全域變數或自製 context dict。
- Scenario Outline 的 `<param>` 用 `parsers.parse("... {name:d} ...")` 接，型別在 parser 裡轉（`:d` int、`:f` float、預設字串）。
- 字串參數含引號時用 `parsers.parse('使用優惠碼 "{code}"')`。
- **Data Table**：step 函式加 `datatable` 參數，拿到的是 `list[list[str]]`，第一列是表頭：
  ```python
  @when("加入以下商品")
  def add_items(cart, datatable):
      header, *rows = datatable
      for row in rows:
          item = dict(zip(header, row))
          cart.add(int(item["price"]))
  ```
- **Doc String**：step 函式加 `docstring` 參數。
- `datatable`、`docstring` 是保留字，不能當 parser 的參數名。
- 兩個以上 feature 會用到的 step 放 `conftest.py`；只有一個 feature 用的留在該 test 檔。
- `@tag` 會變成 pytest marker：`pytest -m smoke`、`pytest -m "not smoke"`。

### 4. 綠：最小實作

只寫讓目前情境通過的最少產品程式碼。跑全部測試確認沒有弄壞別的情境。

**高風險情境要再驗一次**：凡是涉及刪除、搬移、覆寫資料的情境，綠燈後暫時改壞產品碼（例如拿掉「NAS 有沒有掛載」的檢查），重跑並確認失敗的是 **`Then` 的 assert**，不是 Given／When 或 import 錯誤，然後還原並重跑到全綠。改壞後仍然通過時，先查是不是還有另一道防護擋著：

- **有另一道防護**（例如開始前檢查一次、每次刪除前再檢查一次）：把所有防護一起拿掉，確認情境會紅。再逐一只拿掉一道，確認各有一個測試會紅；沒有的話，補一般 pytest。
- **沒有其他防護**：代表 `Then` 是假的，要重寫。

這類測試一律用 `tmp_path` 之類的暫存資料，不可碰真實檔案。

標 `[pytest]` 的範例也在這一步補上，同樣先紅後綠：

```python
# tests/unit/test_checkout_rules.py
@pytest.mark.parametrize("total, pay", [(999, 999), (1000, 900), (1001, 900)])
def test_discount_boundaries(total, pay):
    cart = Cart()
    cart.add(total)
    assert cart.checkout() == pay
```

### 5. 重構

測試保持綠燈下整理產品碼與 step definitions（合併重複 step、抽 fixture）。重構不新增行為。

然後回到下一個 Scenario。

## 黑箱驗收：被測系統不是 Python 也可以

step definitions 一定是 Python，但被測系統可以是任何語言。透過外部介面驗證行為：

| 被測對象 | step 裡用 |
|---|---|
| HTTP API | `httpx` / `requests` |
| 網頁 UI | `playwright`（pytest-playwright 的 `page` fixture 可直接注入 step） |
| CLI 工具 | `subprocess.run(..., capture_output=True)`，驗 stdout 與 exit code |
| 資料庫 | 直接連線查詢結果 |
| 主機 / 基礎設施 | `pytest-testinfra` 的 host 物件（服務狀態、檔案內容、port、套件版本），`host` fixture 要自己定義，見下方 |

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

黑箱測試時，**不要在 step 裡 mock 被測系統本身**；只替換外部依賴（第三方服務、時間、網路），而且優先用行為真實的 test double（in-memory repo、本機容器），而不是 mock 正在實作的那個方法。

## 反模式（看到就修）

| 反模式 | 改成 |
|---|---|
| `.feature` 寫了，但測試是另外一份普通 pytest，兩者沒綁定 | 用 `scenarios()` 綁定，讓 .feature 本身可執行 |
| step 寫 CSS selector、SQL、HTTP 細節 | 細節藏在 step definition 或 page object 裡 |
| 一個 Scenario 有多個 When、驗多件事 | 拆成多個 Scenario |
| Then 驗內部變數或 private 屬性 | 驗可觀察的輸出 |
| 為了讓測試過而改 .feature | 情境是規格；要改先跟使用者確認 |
| 這次任務中，先寫了產品碼才補情境 | 只撤回**自己這次新寫、使用者還沒確認過**的產品碼，從紅燈重來。既有程式碼不可刪，改走「既有程式碼要補 BDD 覆蓋」的流程 |
| `Then` 永遠會過（`assert True`、`is not None`） | 驗證情境寫的那個結果，再改壞一次確認會紅 |
| 把所有邊界值都塞進 `.feature` | 只留錯了會出事的，其餘用一般 pytest |
| 用全域 dict 在 step 間傳狀態 | `target_fixture` |

## 完成前檢查

- [ ] 每個 Scenario 都看過紅燈，且失敗原因是「行為未實作」；一開始就通過的，已用暫時改壞的方式確認測試抓得到，並已還原
- [ ] 跑整個 `tests/` 全綠，沒有漏綁的情境，也沒有 skip 掉的情境（除非明確標 `@todo` 並告知使用者）
- [ ] 每個 `Then` 都驗證了情境寫的結果；刪除、搬移、覆寫類的已改壞確認會紅，並已還原；有多道防護的，每一道都有測試守著
- [ ] Example Map 標 `[pytest]` 的範例都有對應的一般測試
- [ ] feature 中用到的 tag 都已在 `markers` 註冊（否則 pytest 會警告）
- [ ] 沒有未使用的 step definition
- [ ] 取代或搬移既有情境時，舊情境的每一句都有去處，並已告知使用者
- [ ] 情境文字仍符合使用者確認過的版本（用 `git diff` 和 `git status` 檢查 `.feature`，未追蹤的新檔不會出現在 `git diff`）

## 回報格式

讓使用者只看這份回報就能驗收，依這個順序寫：

1. **情境變動**：分成新增、修改、刪除三類，列出情境名稱；修改的要寫出前後差異。某一類沒有就寫「無」。修改和刪除要註明使用者何時同意的。被取代的情境，要列出新版少了哪些句子、改放到哪裡。
2. **高風險的 `Then`**：貼出刪除、搬移、覆寫類情境的 `Then` step 完整程式碼，並說明怎麼改壞、哪個 assert 失敗了。沒有這類情境就寫「無」。
3. **還沒做的**：標 `@todo` 的情境與原因，以及 `LEGACY_UNBOUND` 還剩哪些檔。
4. **測試結果**：實際執行的指令與輸出摘要，以及改放一般 pytest 的範例。

有安裝 `superpowers:verification-before-completion` 就一併遵循。

## 選用：交給 CI 把關

專案有 CI 時可以建議使用者加上，不要自行更改 CI 或 repo 設定：

- 每個 PR 跑整個 `tests/`，漏綁或缺 step 就擋下。
- 用 CODEOWNERS 搭配 branch protection，讓 `.feature` 的變動必須由指定的人核准。
- 對刪除、搬移、覆寫資料的模組跑 mutation testing（例如 `mutmut`），自動找出改壞了也不會紅的測試。
