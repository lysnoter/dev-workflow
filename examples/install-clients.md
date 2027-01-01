# 多客户端技能软链参考

只将 `dist/` 下少量对外入口技能软链到本机客户端目录（`atoms/` 纯内部积木不暴露，避免触发污染与旧技能冲突）。

假设本仓库位于 `DEV_WORKFLOW_DIR`：

```bash
DEV_WORKFLOW_DIR="/Users/admin/workspace-ai/skills/dev-workflow"

# 1. 通用 Agent Skills 聚合目录（~/.agents/skills）
# 其中 dev-onboard、dev-compound、dev-tune 与 dev-evolve 声明了 disable-model-invocation: true，仅支持手动调用
mkdir -p ~/.agents/skills
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-align"    ~/.agents/skills/dev-align
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-verify"   ~/.agents/skills/dev-verify
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-onboard"  ~/.agents/skills/dev-onboard
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-compound" ~/.agents/skills/dev-compound
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-tune"     ~/.agents/skills/dev-tune
ln -sfn "$DEV_WORKFLOW_DIR/dist/dev-evolve"   ~/.agents/skills/dev-evolve

# 2. Antigravity / Gemini（~/.gemini/config/skills）
mkdir -p ~/.gemini/config/skills
ln -sfn ~/.agents/skills/dev-align    ~/.gemini/config/skills/dev-align
ln -sfn ~/.agents/skills/dev-verify   ~/.gemini/config/skills/dev-verify
ln -sfn ~/.agents/skills/dev-onboard  ~/.gemini/config/skills/dev-onboard
ln -sfn ~/.agents/skills/dev-compound ~/.gemini/config/skills/dev-compound
ln -sfn ~/.agents/skills/dev-tune     ~/.gemini/config/skills/dev-tune
ln -sfn ~/.agents/skills/dev-evolve   ~/.gemini/config/skills/dev-evolve

# 3. Claude Code（~/.claude/skills，如使用）
# mkdir -p ~/.claude/skills
# ln -sfn ~/.agents/skills/dev-align    ~/.claude/skills/dev-align
# ln -sfn ~/.agents/skills/dev-verify   ~/.claude/skills/dev-verify
# ln -sfn ~/.agents/skills/dev-onboard  ~/.claude/skills/dev-onboard
# ln -sfn ~/.agents/skills/dev-compound ~/.claude/skills/dev-compound
# ln -sfn ~/.agents/skills/dev-tune     ~/.claude/skills/dev-tune
# ln -sfn ~/.agents/skills/dev-evolve   ~/.claude/skills/dev-evolve
```

> 以后每次修改 `atoms/` 或 `flows/` 后，只需在仓库根目录执行 `python3 scripts/build.py`，所有软链客户端自动生效。
