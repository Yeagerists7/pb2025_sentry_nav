#!/usr/bin/env bash
set -e

REPO="$HOME/sentry_ws/src/rmu_gazebo_simulator"
cd "$REPO"

BACKUP=".harmonic_backup_fix_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP"

GUI="rmu_gazebo_simulator/resource/ign/gui.config"
WORLD="rmu_gazebo_simulator/resource/worlds/empty_world.sdf"

cp "$GUI" "$BACKUP/gui.config"
cp "$WORLD" "$BACKUP/empty_world.sdf"

python3 - <<'PY'
from pathlib import Path
import re

gui = Path("rmu_gazebo_simulator/resource/ign/gui.config")
world = Path("rmu_gazebo_simulator/resource/worlds/empty_world.sdf")

# 1. 修正 GUI 标签
text = gui.read_text()
opening = text.count("<ignition-gui>")
closing = text.count("</ignition-gui>")

if opening == 0 or opening != closing:
    raise SystemExit(
        f"[失败] GUI 标签数量异常：opening={opening}, closing={closing}"
    )

text = text.replace("<ignition-gui>", "<gz-gui>")
text = text.replace("</ignition-gui>", "</gz-gui>")
gui.write_text(text)

print(f"[完成] GUI 标签替换：{opening} 组")

# 2. 修复 SDF 缩进
text = world.read_text()
pattern = r'^[ \t]*name="gz::sim::systems::Imu"></plugin>$'

text, count = re.subn(
    pattern,
    '            name="gz::sim::systems::Imu"></plugin>',
    text,
    flags=re.MULTILINE
)

if count != 1:
    raise SystemExit(f"[失败] SDF 缩进匹配数量异常：{count}")

world.write_text(text)
print("[完成] empty_world.sdf 缩进修复")
PY

echo
echo "========== 最终检查 =========="

git diff --check

if grep -nE 'ignition-gui' "$GUI"; then
    echo "[失败] 仍有旧 GUI 标签"
    exit 1
else
    echo "[通过] GUI 旧标签已清理"
fi

echo
echo "========== 修改状态 =========="
git status --short
echo
echo "备份目录：$BACKUP"
echo "[完成] 本次只做源码修改，没有编译或启动仿真。"
