#!/usr/bin/env python3
from pathlib import Path
from datetime import datetime
import shutil
import sys

REPO = Path.home() / "sentry_ws/src/rmu_gazebo_simulator"

if not (REPO / "rmu_gazebo_simulator").is_dir():
    sys.exit(f"[错误] 找不到仿真仓库：{REPO}")

# 只处理已经确认需要适配的文件类型和目录
targets = []

for folder in [
    REPO / "rmu_gazebo_simulator/launch",
    REPO / "rmu_gazebo_simulator/config",
    REPO / "rmu_gazebo_simulator/resource/worlds",
    REPO / "scripts",
]:
    if folder.exists():
        for p in folder.rglob("*"):
            if p.is_file() and p.suffix in {".py", ".yaml", ".yml", ".sdf", ".sh"}:
                targets.append(p)

env_hook = REPO / "rmu_gazebo_simulator/env-hooks/gazebo.dsv.in"
if env_hook.exists():
    targets.append(env_hook)

# 明确的旧版 -> Harmonic 替换规则
replacements = {
    '"gz_version": "6"': '"gz_version": "8"',
    "IGN_GAZEBO_RESOURCE_PATH": "GZ_SIM_RESOURCE_PATH",
    "IGN_FILE_PATH": "GZ_FILE_PATH",
    "ignition.msgs.": "gz.msgs.",
    "libignition-gazebo-": "libgz-sim-",
    "ignition::gazebo::systems::": "gz::sim::systems::",
    "ignition-gazebo-performer-detector-system":
        "gz-sim-performer-detector-system",
}

# 只在机器人生成启动文件中替换命令名称，避免误改普通文本
spawn_file = REPO / "rmu_gazebo_simulator/launch/spawn_robots.launch.py"

# 备份目录：每次运行使用独立时间戳
backup_dir = REPO / (
    ".harmonic_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S")
)

changed = []

for path in sorted(set(targets)):
    original = path.read_text(encoding="utf-8")
    updated = original

    for old, new in replacements.items():
        updated = updated.replace(old, new)

    if path == spawn_file:
        updated = updated.replace(
            '"ign",\n                "service",',
            '"gz",\n                "service",'
        )

    if path.name == "follow.sh":
        updated = updated.replace("ign service", "gz service")

    if updated != original:
        relative = path.relative_to(REPO)
        backup_path = backup_dir / relative
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, backup_path)
        path.write_text(updated, encoding="utf-8")
        changed.append(relative)

print("\n========== Harmonic 适配结果 ==========")

if changed:
    print(f"[完成] 修改了 {len(changed)} 个文件：")
    for p in changed:
        print("  修改：", p)
    print("\n备份位置：", backup_dir)
else:
    print("[提示] 没有发现需要修改的内容，可能已经执行过适配。")

# 扫描残留的关键旧版标识
legacy_patterns = [
    "IGN_GAZEBO_RESOURCE_PATH",
    "IGN_FILE_PATH",
    "ignition.msgs.",
    "libignition-gazebo-",
    "ignition::gazebo::systems::",
    "ignition-gazebo-performer-detector-system",
    '"gz_version": "6"',
    "ign service",
]

print("\n========== 旧版标识检查 ==========")
remaining = []

for path in sorted(set(targets)):
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue

    for pattern in legacy_patterns:
        if pattern in content:
            remaining.append((path.relative_to(REPO), pattern))

if remaining:
    print("[注意] 仍发现以下旧版标识：")
    for path, pattern in remaining:
        print(f"  {path}: {pattern}")
else:
    print("[通过] 未发现上述关键旧版标识。")

print("\n========== 重要说明 ==========")
print("本脚本只完成已确认的源码标识适配。")
print("第三方 ROS/Gazebo 插件仍需检查 Jazzy + Harmonic 兼容性。")
print("没有自动安装依赖、编译项目或修改系统环境。")
