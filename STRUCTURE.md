# 项目树形结构说明（STRUCTURE）

> 维护约定：增删目录/文件或调整文件职责时同步更新本文档；`dist/` 下产物由 `scripts/build.py` 静态装配生成，**禁止手改**。

## 目录树

```text
dev-workflow/
├── .gitignore                        # 忽略本地临时工作件（.dev-workflow/）与 Python 字节码缓存
├── .agents/                          # [仅本仓自举] 仓库级技能目录（不污染全局客户端技能）
│   └── skills/
│       ├── dev-align -> ../../dist/dev-align
│       ├── dev-verify -> ../../dist/dev-verify
│       └── dev-evolve -> ../../dist/dev-evolve
├── AGENTS.md                         # [L0 唯一入口 / L3] 仓库契约指针、verify 命令、L3 高风险路径与 7 条红线
├── FRAMEWORK.md                      # 架构总纲（厚仓库底座 + 轻自适应流程设计规范）
├── README.md                         # 项目简介、常用构建命令与渐进式冷启动快速开始
├── STRUCTURE.md                      # 项目完整树形结构与文件职责说明（本文档）
│
├── atoms/                            # [维护态] 单职责原子积木（100% 技术栈与 Agent 无关，首行必含 prevents:）
│   ├── common-guardrails.md          # [L3] 通用护栏：L0 读取、bak/ 隔离、契约缺项降级、一屏预算与 3 轮熔断
│   ├── align-clarify.md              # 需求起步：先查仓库事实再做反向澄清（含前后端/跨仓联动）
│   ├── align-routing.md              # [L3] 双旋钮定级（对齐深度 × 把关强度）与确定性高风险 L3 硬兜底
│   ├── align-artifact.md             # 对齐产物锁定：一屏决策卡 / 一页契约模板、验收条件与拍板闸门
│   ├── verify-evidence.md            # [L3] 证据铁律 5 步实跑与关联测试覆盖硬判定
│   ├── verify-tamper.md              # [L3] 测试削弱与审查规则防篡改审计（重算最终把关档位）
│   ├── verify-falsify.md             # 零上下文「发现 → 实跑证伪」及无子代理客户端降级提示词协议
│   ├── verify-report.md              # 一屏风险分级验收报告（≤30 行，含 L3 核心 diff 导读与回滚要点）
│   ├── onboard-scan.md               # 底座盘点与双模式判定：扫描规约入口与引用链，区分首次接入/空白仓/原地体检
│   ├── onboard-audit.md              # 严苛淘金与健康体检：首次接入重规划，或已接入仓除腐/反膨胀/卫生核查
│   ├── onboard-migrate.md            # 底座安全落地：默认只读出方案，拍板后按模式归档重建或原地瘦身并收尾验真
│   ├── evolve-collect.md             # 渐进复盘共用：仓库确定性现场 + 限次高信号日志探测 + 降级与来源声明
│   ├── compound-diagnose.md          # 底座复利诊断：缺失上下文补 Tier 1、Bug-to-Test、规则下沉与实现减法
│   ├── tune-diagnose.md              # 工作流自调优审计：流程摩擦/漏坑、删→沉→增反膨胀提案与轻量体感复盘
│   ├── evolve-diagnose.md            # 双视角合流诊断：当前项目底座/实现与工作流摩擦/反膨胀统一排序（兼容第三方仓与本仓）
│   └── evolve-propose.md             # 渐进复盘共用：默认纯只读一屏编号提案、拍板闸门与跨仓安全草稿
│
├── flows/                            # [L3] 入口编排清单（声明对外技能元信息与静态组装的 atoms 顺序）
│   ├── dev-align.yaml                # 需求对齐与风险定级入口编排
│   ├── dev-verify.yaml               # 实跑验收与零上下文证伪入口编排
│   ├── dev-onboard.yaml              # [仅手动] 业务仓首次接入重建与定期原地健康体检入口编排（disable-model-invocation: true）
│   ├── dev-compound.yaml             # [仅手动] 当前仓底座复利与实现体检入口编排（disable-model-invocation: true）
│   ├── dev-tune.yaml                 # [仅手动] 工作流与积木自调优入口编排（disable-model-invocation: true）
│   └── dev-evolve.yaml               # [仅手动] 项目底座与工作流合并复盘入口编排（disable-model-invocation: true，第三方仓与本仓通用）
│
├── scripts/
│   └── build.py                      # [L3] 零外部依赖 Python 3 静态装配与校验脚本（配合单测构成 verify）
├── tests/
│   └── test_build.py                 # scripts/build.py 的零外部依赖标准库单元测试（解析边界与门禁不变量）
│
├── dist/                             # [运行态 · 自动生成] 自包含入口技能产物（直接软链到各客户端，禁手改）
│   ├── dev-align/
│   │   └── SKILL.md                  # 由 flows/dev-align.yaml 生成
│   ├── dev-verify/
│   │   └── SKILL.md                  # 由 flows/dev-verify.yaml 生成
│   ├── dev-onboard/
│   │   └── SKILL.md                  # 由 flows/dev-onboard.yaml 生成（仅手动调用）
│   ├── dev-compound/
│   │   └── SKILL.md                  # 由 flows/dev-compound.yaml 生成（仅手动调用）
│   ├── dev-tune/
│   │   └── SKILL.md                  # 由 flows/dev-tune.yaml 生成（仅手动调用）
│   └── dev-evolve/
│       └── SKILL.md                  # 由 flows/dev-evolve.yaml 生成（仅手动调用）
│
└── examples/                         # [渐进参考] 与核心积木物理隔离的落地模板与客户端接入说明
    ├── AGENTS.zero-base.md           # 存量业务仓「零基重建」极简 AGENTS.md 起步模板（≤30 行）
    ├── verify-v0.1.sh                # 业务仓统一 verify v0.1 脚本骨架（退出码 0/非 0）
    └── install-clients.md            # 多客户端（~/.agents、Antigravity、Claude Code）软链安装命令参考
```

## 装配映射速览

| 对外入口（`dist/`） | 触发方式 | 编排清单（`flows/`） | 组装的原子积木（`atoms/`） |
| :--- | :--- | :--- | :--- |
| `dist/dev-align/SKILL.md` | 自动 / 手动 | `dev-align.yaml` | `common-guardrails` → `align-clarify` → `align-routing` → `align-artifact` |
| `dist/dev-verify/SKILL.md` | 自动 / 手动 | `dev-verify.yaml` | `common-guardrails` → `verify-evidence` → `verify-tamper` → `verify-falsify` → `verify-report` |
| `dist/dev-onboard/SKILL.md` | **仅手动调用** | `dev-onboard.yaml` | `common-guardrails` → `onboard-scan` → `onboard-audit` → `onboard-migrate` |
| `dist/dev-compound/SKILL.md` | **仅手动调用** | `dev-compound.yaml` | `common-guardrails` → `evolve-collect` → `compound-diagnose` → `evolve-propose` |
| `dist/dev-tune/SKILL.md` | **仅手动调用** | `dev-tune.yaml` | `common-guardrails` → `evolve-collect` → `tune-diagnose` → `evolve-propose` |
| `dist/dev-evolve/SKILL.md` | **仅手动调用** | `dev-evolve.yaml` | `common-guardrails` → `evolve-collect` → `evolve-diagnose` → `evolve-propose` |
