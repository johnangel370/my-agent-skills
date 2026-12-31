# my-agent-skills

個人維護的 AI agent skills，採用 [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) 的 `SKILL.md` 格式。Claude（Claude.ai / Claude Code），以及其他讀得懂 SKILL.md 的 agent 都能使用。

## Skills

| Skill | 用途 |
|---|---|
| [`pytest-bdd`](skills/pytest-bdd/SKILL.md) | 以 pytest-bdd 進行行為驅動開發（BDD）：Discovery → Gherkin `.feature` → step definitions → 紅綠循環。也支援用黑箱方式驗收非 Python 系統（API、CLI、主機與基礎設施） |

## 安裝

### 用 `skills` CLI（Claude Code、Codex 等）

```bash
# 安裝到目前專案的 .claude/skills
npx -y skills add johnangel370/my-agent-skills --skill pytest-bdd --agent claude-code
```

### 手動安裝到 Claude Code

```bash
git clone --depth 1 https://github.com/johnangel370/my-agent-skills.git /tmp/my-agent-skills

# 個人層級（所有專案都能用）
mkdir -p ~/.claude/skills
cp -r /tmp/my-agent-skills/skills/pytest-bdd ~/.claude/skills/

# 或專案層級
mkdir -p .claude/skills
cp -r /tmp/my-agent-skills/skills/pytest-bdd .claude/skills/
```

### Claude.ai

把 `skills/pytest-bdd` 資料夾壓成 zip，到 Settings → Capabilities → Skills 上傳。

## 範例

[`examples/pytest-bdd-cart`](examples/pytest-bdd-cart) 是一個依照 `pytest-bdd` skill 寫法完成、可以直接執行的範例，用到的功能有 `Rule`、`Background`、`Scenario Outline`、Data Table、tag marker，情境以中文撰寫。

- `tests/features/cart.feature`：只放重要規則，給人審核。
- `tests/unit/test_cart_rules.py`：999、1000、1001 元等邊界值，用一般 pytest 測。
- `tests/conftest.py`：有情境沒綁定測試時讓 pytest 失敗，並支援用 `@todo` 標記還沒做的情境、用 `LEGACY_UNBOUND` 逐步導入既有的 `.feature`（需要 pytest-bdd 9 以上）。
- `src/cart.py`：被測試的購物車程式。

```bash
cd examples/pytest-bdd-cart
pip install pytest "pytest-bdd>=9"
pytest -q
```

CI 會在每次 push 時跑這個範例，也會取出 `SKILL.md` 和 `references/` 裡的範例程式碼來跑（[`tests/test_pytest_bdd_skill.py`](tests/test_pytest_bdd_skill.py)），範例壞掉或 pytest-bdd 改版不相容時就會失敗。在 repo 根目錄自己跑：

```bash
pip install "pytest>=8" "pytest-bdd>=9" pytest-testinfra
pytest tests -q
```

SSH 範例需要準備好的主機，本機預設會跳過，只在 CI 跑。新增範例程式碼時要登記並補測試，見[擴充 `pytest-bdd` skill](#擴充-pytest-bdd-skill)。文字規則有沒有同步到 `examples/`，仍要靠人看。

## 目錄結構

```
agent-skills/
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md        # 每個 skill 一個資料夾
│       └── references/     # 選用：特定情況才需要讀的內容
├── examples/               # 驗證 skill 寫法的可執行範例
├── tests/                  # 取出 skill 裡的範例程式碼來跑
└── .github/workflows/      # CI
```

新增 skill 時，在 `skills/` 底下建立同名資料夾，並在上方表格補上一列。

## 擴充 `pytest-bdd` skill

先分清楚要加的是「做法」還是「情境」，再決定放哪裡：

| 內容 | 放哪裡 | 例子 |
|---|---|---|
| 每次用 BDD 都要遵守的規則 | `SKILL.md` | 先審情境才寫程式 |
| 只有某類驗收才需要，而且會跨專案重複用的**做法** | `references/` | 怎麼驗收主機、網頁 UI、Grafana dashboard |
| 某個專案自己的**情境** | 那個專案的 `.feature` | NAS 沒掛載時不可刪除照片 |

情境再特殊，只要是單一專案的規則，就放在那個專案裡，不要放進 skill。同一種做法真的用到第二次，再整理成 `references/`，不用先寫起來放。

新增 `references/` 檔案時：

1. **在 `SKILL.md` 用連結寫一句什麼時候要讀它**，例如「驗收網頁 UI 時，先讀 `[references/web-ui.md](references/web-ui.md)`」。沒有連結，AI 不會知道有這個檔案，CI 也會失敗。
2. **裡面有範例程式碼時，在 [`tests/test_pytest_bdd_skill.py`](tests/test_pytest_bdd_skill.py) 的 `MARKERS` 登記並補上測試**，否則 CI 會失敗。在 `SKILL.md` 新增範例程式碼時也一樣。

## License

[MIT](LICENSE)
