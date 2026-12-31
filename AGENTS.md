# AGENTS.md

`dev-workflow` 是**核心协议技术栈无关、Agent 无关、渐进式演进**的 AI 研发工作流框架仓库，采用**维护态拆细、运行态静态装配收口**架构。

## 仓库契约指针

- **统一验收命令（`verify`）**：`python3 scripts/build.py --check && python3 -m unittest discover -s tests -q`
  - 校验 `atoms/*.md` 的 `prevents:` 元数据、`flows/*.yaml` 合法性、`dist/*/SKILL.md` 与源码逐字节同步及孤儿产物拦截，并运行 `tests/test_build.py` 负向与边界单测。
  - **覆盖说明**：`scripts/build.py` 已有标准库单元测试守护核心解析与门禁，但仍锁 L3 路径，改动须人工核查核心 diff。
- **高风险路径清单**：见下方「L3 高风险路径」内联表（暂不拆独立 `REVIEW.md`）。
- **活知识文档**：设计总纲与边界见 `FRAMEWORK.md`；目录说明与客户端接入见 `README.md` 与 `examples/install-clients.md`。

## 目录边界与常用命令

- `atoms/*.md`：维护态原子积木（单职责、100% 通用）。
- `flows/*.yaml`：入口编排清单（声明每个对外技能由哪些 `atoms` 静态组装）。
- `scripts/build.py`：零外部依赖 Python 3 静态装配与校验脚本。
- `tests/test_build.py`：`scripts/build.py` 的零外部依赖标准库单元测试（聚焦解析边界与门禁不变量）。
- `dist/<skill>/SKILL.md`：运行态静态生成产物（直链各客户端，**禁止手改**）。
- `examples/`：渐进期落地参考模板与客户端接入说明（与核心积木物理隔离）。

```bash
python3 scripts/build.py                                                       # 重新装配 dist/*/SKILL.md
python3 scripts/build.py --check && python3 -m unittest discover -s tests -q   # verify：校验同步与运行单测
```

## L3 高风险路径（命中即锁 L3，AI 无降档裁量权）

凡预期或实际改动触及以下任一路径，直接锁定 **L3（实跑 `verify` + 零上下文证伪 + 规则防削弱审计 + 人工必审核心 diff）**：

| 路径 | 高风险原因 |
| :--- | :--- |
| `scripts/build.py` | 静态装配逻辑与 `prevents:` 元数据校验门禁 |
| `flows/*.yaml` | 对外暴露的入口技能清单，直接影响多客户端触发面 |
| `atoms/common-guardrails.md`、`atoms/align-routing.md`、`atoms/verify-evidence.md`、`atoms/verify-tamper.md` | 核心护栏、双旋钮/高风险兜底、证据铁律与防篡改规则 |
| `AGENTS.md`（及未来 `REVIEW.md` / CI 配置） | 仓库契约与审查标准自身（防自改评判标准） |

## 不可逾越红线（零妥协）

1. **禁手改 `dist/`**：`dist/*/SKILL.md` 为静态生成产物；修改 `atoms/` 或 `flows/` 后必须运行 `python3 scripts/build.py` 并通过 `--check`。
2. **核心层 100% 技术栈/Agent 无关**：`atoms/*.md` 与 `flows/*.yaml` 严禁写死特定语言命令或客户端私有 API；落地示例与客户端说明仅放 `examples/`。
3. **原子轻量与可删除**：每个 `atoms/*.md` 只负责单一职责，首行必须声明 `<!-- atom: <id> | prevents: <防哪种失败> -->`。
4. **入口自包含**：运行时技能严禁依赖本机外部技能路径，内部复用能力一律收敛到 `atoms/`。
5. **装配脚本零外部依赖**：`scripts/build.py` 仅使用 Python 3 标准库。
6. **证据铁律与防削弱**：宣称完成或通过前，必须附带当前最终工作区状态的新鲜命令输出与真实退出码；禁止削弱校验逻辑或未获确认放宽 L3/红线。
7. **Tier 2/3 不入主干**：`.dev-workflow/` 仅留本地（已 `.gitignore`），严禁提交进默认分支。

## 默认偏好与演进约定

- **默认偏好（允许打破，但须用 1 句话写明 Why）**：
  - **结构简单与可读性优先**：保持结构简单、不过度设计与抽象（Rule of Three / 拍平深层嵌套），以人类可读性为先，注释只写 Why（设计意图与不变量）不写 What（行数本身不作为最高标准）；
  - **克制改动与入口**：外科手术式改动不顺手扩 diff；对外入口（`flows/`）保持极少、宁删勿增；能下沉到 `scripts/build.py` 确定性校验的规则不写长文档。
- **L3 协作节拍兜底**：动 L3 路径前先发 ≤5 行报路由与改动边界并等确认；内部执行与审计保持过程静默，小改动（含 L3）交付压到 ≤12 行。
- **渐进演进**：实战踩坑缺上下文时，完成后仅提议 1–3 条最小增量补充并标明防哪种失败，经人确认才写入本文件；模型变强后不再发生的约束直接删除。
