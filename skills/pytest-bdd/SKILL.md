---
name: "pytest-bdd"
description: "Python BDD with pytest-bdd: Discovery, Gherkin .feature files, step definitions, red-green loop. Use for BDD, Gherkin, Given/When/Then, feature files, acceptance tests, pytest-bdd."
---

# pytest-bdd 行為驅動開發

用「可執行的 Gherkin 情境」驅動開發：`.feature` 檔**就是**測試，不是另外一份文件。

流程分三段：**Discovery → Formulation → Automation**。依任務需要從對應階段開始，已經完成的階段不要重做。

## 何時用 / 不用

- **用**：使用者看得到的行為、驗收條件、API 契約、CLI 行為、主機或基礎設施的預期狀態（DevOps 驗收）。
- **不用**：內部演算法、純函式、私有 helper。這些直接寫一般 pytest（交給 `superpowers:test-driven-development`）。Gherkin 不是用來包 unit test 的。

## 階段一：Discovery（釐清行為）

動手寫情境前，先確認：

1. **規則（Rules）**：這個功能有哪幾條業務規則？
2. **範例（Examples）**：每條規則至少一個正常例、一個邊界例、一個錯誤例。
3. **未決問題（Questions）**：有不清楚的地方就用 AskUserQuestion 問，**不要自己假設**。

需求很模糊時，先用 `superpowers:brainstorming`；需要正式 spec 時，可用 `product-management:write-spec` 產出 Given/When/Then 驗收條件，再進入下一段。

專案若有 `GLOSSARY.md` 或領域用語文件，先讀，讓情境用詞與領域語言一致。

## 階段二：Formulation（寫 .feature）

### 目錄慣例

```
tests/
├── features/            # .feature 檔（業務可讀）
│   └── checkout.feature
├── step_defs/
│   ├── conftest.py      # 跨 feature 共用的 steps 與 fixtures
│   └── test_checkout.py # 一個 feature 對應一個 test 檔
```

`pyproject.toml`：

```toml
[tool.pytest.ini_options]
bdd_features_base_dir = "tests/features"
markers = ["smoke", "wip"]   # feature 裡用到的 @tag 都要在這裡註冊
```

若專案已有自己的目錄結構，沿用既有慣例，不要另起一套。

### 寫法規則

- **宣告式，不是命令式**：寫「做什麼」，不寫「怎麼點」。
  - ✅ `When 使用者以有效帳號登入`
  - ❌ `When 在 #username 輸入 "bob" 並點擊 #submit`
- **一個 Scenario 只驗一個行為**；Then 驗的是可觀察的結果，不是內部狀態。
- **Given 是狀態、When 是動作（通常只有一個）、Then 是結果。**
- 用 `Rule:` 把情境依業務規則分組；共同前置條件放 `Background:`。
- 只差資料的多個情境 → 用 `Scenario Outline` + `Examples`。
- 語言跟著專案與使用者走（中文情境完全可行，pytest-bdd 支援 Unicode step 與測試名稱）。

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
        | 999   | 999  |
        | 1000  | 900  |
```

**寫完 .feature 後，把情境給使用者確認，再進入 Automation。** 情境就是驗收規格，方向錯了後面全錯。

## 階段三：Automation（紅綠循環）

遵循 `superpowers:test-driven-development` 的鐵律：**沒看過測試失敗，就不准寫產品程式碼。** 每次只推進一個 Scenario。

### 1. 綁定 feature

```python
# tests/step_defs/test_checkout.py
from pytest_bdd import scenarios, given, when, then, parsers

scenarios("checkout.feature")   # 綁定整個 feature 的所有情境
```

優先用 `scenarios()`；只有單一情境需要特殊處理（額外 fixture、特殊 marker）時才用 `@scenario("x.feature", "情境名稱")`。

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
- `@tag` 會變成 pytest marker：`pytest -m smoke`、`pytest -m "not wip"`。

### 4. 綠：最小實作

只寫讓目前情境通過的最少產品程式碼。跑全部測試確認沒有弄壞別的情境。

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
| 主機 / 基礎設施 | `pytest-testinfra` 的 `host` fixture（服務狀態、檔案內容、port、套件版本） |

基礎設施範例：

```gherkin
Feature: SSH 強化
  Scenario: root 不能以密碼登入
    Given 一台已套用 SSH 強化設定的主機
    Then sshd 設定 PermitRootLogin 應為 no
    And sshd 設定 PasswordAuthentication 應為 no
```

```python
@then(parsers.parse("sshd 設定 {key} 應為 {value}"))
def sshd_option(host, key, value):
    out = host.check_output("sudo sshd -T")
    assert f"{key.lower()} {value}" in out
```

黑箱測試時，**不要在 step 裡 mock 被測系統本身**；只替換外部依賴（第三方服務、時間、網路），而且優先用行為真實的 test double（in-memory repo、本機容器），而不是 mock 正在實作的那個方法。

## 反模式（看到就修）

| 反模式 | 改成 |
|---|---|
| `.feature` 寫了，但測試是另外一份普通 pytest，兩者沒綁定 | 用 `scenarios()` 綁定，讓 .feature 本身可執行 |
| step 寫 CSS selector、SQL、HTTP 細節 | 細節藏在 step definition 或 page object 裡 |
| 一個 Scenario 有多個 When、驗多件事 | 拆成多個 Scenario |
| Then 驗內部變數或 private 屬性 | 驗可觀察的輸出 |
| 為了讓測試過而改 .feature | 情境是規格；要改先跟使用者確認 |
| 先寫產品碼再補情境 | 刪掉產品碼，從紅燈重來 |
| 用全域 dict 在 step 間傳狀態 | `target_fixture` |

## 完成前檢查

- [ ] 每個 Scenario 都看過紅燈，且失敗原因是「行為未實作」
- [ ] `pytest` 全綠，沒有 skip 掉的情境（除非明確標 `@wip` 並告知使用者）
- [ ] feature 中用到的 tag 都已在 `markers` 註冊（否則 pytest 會警告）
- [ ] 沒有未使用的 step definition
- [ ] 情境文字仍符合使用者確認過的版本

依 `superpowers:verification-before-completion`：回報完成前要貼出實際執行的測試指令與結果。