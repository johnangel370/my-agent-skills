# agent-skills

個人維護的 AI agent skills，採用 [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) 的 `SKILL.md` 格式。Claude（Claude.ai / Claude Code），以及其他讀得懂 SKILL.md 的 agent 都能使用。

## Skills

| Skill | 用途 |
|---|---|
| [`pytest-bdd`](skills/pytest-bdd/SKILL.md) | 以 pytest-bdd 進行行為驅動開發（BDD）：Discovery → Gherkin `.feature` → step definitions → 紅綠循環。也支援用黑箱方式驗收非 Python 系統（API、CLI、主機與基礎設施） |

## 安裝

### 用 `skills` CLI（Claude Code、Codex 等）

```bash
# 安裝到目前專案的 .claude/skills
npx -y skills add <your-github-username>/agent-skills --skill pytest-bdd --agent claude-code
```

### 手動安裝到 Claude Code

```bash
git clone --depth 1 https://github.com/<your-github-username>/agent-skills.git /tmp/agent-skills

# 個人層級（所有專案都能用）
mkdir -p ~/.claude/skills
cp -r /tmp/agent-skills/skills/pytest-bdd ~/.claude/skills/

# 或專案層級
mkdir -p .claude/skills
cp -r /tmp/agent-skills/skills/pytest-bdd .claude/skills/
```

### Claude.ai

把 `skills/pytest-bdd` 資料夾壓成 zip，到 Settings → Capabilities → Skills 上傳。

## 範例

[`examples/pytest-bdd-cart`](examples/pytest-bdd-cart) 是一個依照 `pytest-bdd` skill 寫法完成、可以直接執行的範例，用到的功能有 `Rule`、`Background`、`Scenario Outline`、Data Table、tag marker，情境以中文撰寫。

```bash
cd examples/pytest-bdd-cart
pip install pytest pytest-bdd
pytest -q
```

CI 會在每次 push 時跑這個範例，pytest-bdd 改版時就能及早發現 skill 裡的寫法是否已經過時。

## 目錄結構

```
agent-skills/
├── skills/
│   └── <skill-name>/
│       └── SKILL.md        # 每個 skill 一個資料夾
├── examples/               # 驗證 skill 寫法的可執行範例
└── .github/workflows/      # CI
```

新增 skill 時，在 `skills/` 底下建立同名資料夾，並在上方表格補上一列。

## License

[MIT](LICENSE)
