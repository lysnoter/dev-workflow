#!/usr/bin/env bash
# 仓库统一 verify v0.1 骨架（复制到业务仓库 scripts/verify.sh 后按技术栈填写）
# 退出码语义：0 = 全部通过；非 0 = 任一校验失败（本地与 CI 必须调用同一入口）

set -euo pipefail

MODE="${1:-default}"

echo "==> [verify] mode=${MODE}"

# Step 1: 编译与静态检查（必填）
echo "==> [1/2] compile / static checks"
# 示例 (Maven):  mvn -B -q test-compile
# 示例 (Node):   npm run typecheck && npm run lint
echo "TODO: 替换为当前仓库的编译/静态检查命令" >&2
exit 2

# Step 2: 测试执行（按需扩展：单元 -> 核心路径集成）
echo "==> [2/2] tests"
# 示例 (Maven):  mvn -B test
# 示例 (单测+指定集成测试): mvn -B verify -Dit.test=CoreFlowIT
