# Copyright 2025 Lihan Chen
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


# NOTE: This startup file is only used when the navigation module is standalone
# It is used to launch the robot state publisher and joint state publisher.
# But in a complete robot system, this part should be completed by an independent robot startup module
# 翻译：当导航模块独立运行时，由它负责启动机器人状态发布相关节点。
# 但如果是一个完整的机器人系统，机器人状态发布应该由独立的机器人启动模块负责。
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import PushRosNamespace, SetRemap


def generate_launch_description():
    # Get the launch directory
    # 获取pb2025_robot_description功能包安装后的share目录
    pkg_pb2025_robot_description_dir = get_package_share_directory(
        "pb2025_robot_description"
    )

    # LaunchConfiguration：获取启动参数的值，供后面的启动动作使用
    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration("use_sim_time")
    robot_name = LaunchConfiguration("robot_name")

    # Declare the launch arguments
    # DeclareLaunchArgument：声明可配置的启动参数
    declare_namespace_cmd = DeclareLaunchArgument(
        "namespace",
        default_value="",
        description="Top-level namespace",
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        "use_sim_time",
        default_value="false",
        description="Use simulation (Gazebo) clock if true",
    )

    declare_robot_name_cmd = DeclareLaunchArgument(
        "robot_name",
        default_value="pb2025_sentry_robot",
        description="The file name of the robot xmacro to be used",
    )

    # GroupAction：把多个启动动作组合起来
    bringup_cmd_group = GroupAction(
        [
            # 设置ROS命名空间 启动时可以传入namspace:=
            PushRosNamespace(namespace=namespace),
            # 将绝对话题话题名称重映射为相对话题名称
            # eg.将/tf重映射为tf
            # 为什么要这么做？ 因为绝对话题名称不会因为命名空间的改变而改变 但是相对话题名称会
            # eg.在red_standard_robot1 命名空间下：
            # /tf        → /red_standard_robot1/tf
            # /tf_static → /red_standard_robot1/tf_static
            # 这样可以让不同机器人的tf话题隔离
            SetRemap("/tf", "tf"),
            SetRemap("/tf_static", "tf_static"),
            # IncludeLaunchDescription：引入另一个launch文件
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(
                        # 该文件主要负责将XMacro转换成urdf
                        pkg_pb2025_robot_description_dir,
                        "launch",
                        "robot_description_launch.py",
                    )
                ),
                launch_arguments={
                    "namespace": namespace,
                    "use_sim_time": use_sim_time,
                    "robot_name": robot_name,
                    "use_rviz": "False",
                }.items(),
            ),
        ]
    )

    # Create the launch description and populate
    # 创建launch描述
    ld = LaunchDescription()

    # Declare the launch options
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_robot_name_cmd)

    # Add the actions to launch all nodes
    ld.add_action(bringup_cmd_group)

    return ld
