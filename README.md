# `dev-workflow`

面向长期演进生产代码库的 **核心协议技术栈无关、Agent 无关、渐进式演进** AI 研发工作流框架。

设计总纲见 [`FRAMEWORK.md`](./FRAMEWORK.md)。

## 目录结构

```text
dev-workflow/
├── FRAMEWORK.md          # 总架构蓝图
├── atoms/                # [维护态] 极细原子积木（100% 通用；每块必须声明 prevents: 防哪种失败）
├── flows/                # 编排清单（声明对外入口技能由哪些 atoms 组装）
├── scripts/build.py      # 零依赖静态装配脚本（Python 3 stdlib）
├── dist/                 # [运行态] 静态生成的自包含 SKILL.md（直接软链到各 Agent 客户端）
└── examples/             # [渐进参考] 零基重建 AGENTS.md 模板、verify v0.1 骨架、客户端安装命令
```

## 修改与重新装配

修改任意 `atoms/*.md` 或 `flows/*.yaml` 后，运行：

```bash
python3 scripts/build.py          # 重新生成 dist/*/SKILL.md
python3 scripts/build.py --check  # 校验 dist/ 与源码是否一致
```

## 快速开始（渐进式冷启动）

1. **安装入口技能**：按 [`examples/install-clients.md`](./examples/install-clients.md) 将 `dist/` 下的入口技能（常规入口 `dev-align`、`dev-verify`，以及仅手动调用的 `dev-onboard`、`dev-compound`、`dev-tune`、`dev-evolve`）软链到你使用的客户端技能目录。
2. **业务仓底座冷启动与定期体检**：已有零散 AI 规则/规约文档的仓库直接手动调用 `dev-onboard`（先只读评估老上下文，拍板后归档至 `bak/` 并重建精简底座）；全新项目可直接运行 `dev-onboard`（空白直通），或按 [`examples/AGENTS.zero-base.md`](./examples/AGENTS.zero-base.md) 创建极简 `AGENTS.md`（无 `bak/` 时删掉隔离红线）并在 `.gitignore` 中忽略 `.dev-workflow/`。**已接入仓也可定期手动调用 `dev-onboard`**，自动切入原地健康体检模式，排查上下文膨胀、腐败与违规引用并原地瘦身修复。
3. **直接拿真实需求开跑**：用 `dev-align` 对齐当前需求并拍板（把“顺手封装 `verify` v0.1 脚本并跑绿”写入验收条件）→ 实现并边踩坑边补上下文 → 用 `dev-verify` 实跑验收；在开发途中遇坑或需求收尾时，按需手动调用 `dev-evolve`（一条命令同时复盘当前项目底座与工作流本身），或分别调用 `dev-compound`（仅看当前仓底座复利）与 `dev-tune`（仅看工作流与积木本身）。
