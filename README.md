# ROS 2 Jazzy 哨兵机器人导航仿真适配

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

本仓库用于记录和维护对开源哨兵机器人导航仿真项目的个人适配工作，目标运行环境为 **Ubuntu 24.04、ROS 2 Jazzy 和 Gazebo Harmonic**。

> **项目状态：适配与验证中（Work in Progress）**
>
> 这是基于上游开源项目进行的个人移植与修改，不是上游团队的官方项目，也不代表任何学校或战队。当前内容尚未完成全面验证，请勿将其视为开箱即用的稳定版本。

## 项目来源

本项目基于以下上游仓库开展适配：

- 原始项目：[SMBU-PolarBear-Robotics-Team/pb2025_sentry_nav](https://github.com/SMBU-PolarBear-Robotics-Team/pb2025_sentry_nav)
- 原始项目组织：[SMBU-PolarBear-Robotics-Team](https://github.com/SMBU-PolarBear-Robotics-Team)

上游项目提供了哨兵机器人导航仿真的基础实现。本仓库在其基础上进行 ROS 2 发行版与 Gazebo 仿真环境适配，并保留原项目的来源信息。

## 适配目标与当前范围

| 项目 | 目标环境 |
| --- | --- |
| 操作系统 | Ubuntu 24.04 |
| ROS 2 | Jazzy |
| 仿真器 | Gazebo Harmonic（Gazebo Sim 8） |
| 导航框架 | Nav2 |

目前的工作重点是让上游导航仿真项目适配 Jazzy 与 Gazebo Harmonic，包括相关启动配置、仿真资源和接口兼容性调整。

具体功能是否可用，以仓库当前代码和后续验证结果为准。暂不承诺与上游 Humble 环境完全兼容，也不代表已经完成实车部署验证。

## 使用说明

上游项目原有的安装、编译和运行说明主要面向 Ubuntu 22.04、ROS 2 Humble 等环境，不能直接视为本仓库 Jazzy / Gazebo Harmonic 适配版本的操作指南。

适配版的依赖安装、工作空间构建和仿真启动说明将在验证完成后逐步补充。在此之前，建议先阅读上游项目文档以了解原始架构：

- [上游项目 README](https://github.com/SMBU-PolarBear-Robotics-Team/pb2025_sentry_nav)
- [上游项目 Wiki](https://github.com/SMBU-PolarBear-Robotics-Team/pb2025_sentry_nav/wiki)
- [ROS 2 Nav2](https://github.com/ros-navigation/navigation2)

## 致谢与许可证

感谢深圳北理莫斯科大学北极熊战队（SMBU PolarBear Robotics Team）开源原始项目，以及相关贡献者提供的代码与文档。

本仓库遵循上游项目的 **Apache License 2.0**。原项目的版权声明、许可证及各文件中已有的作者信息应以原始仓库为准；本仓库的修改不改变上游贡献者的原有署名与权利。

如需使用、分发或进一步修改代码，请阅读仓库中的 [LICENSE](LICENSE)，并遵守相应许可证条款。
