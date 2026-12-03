import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchContext, LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    GroupAction,
    OpaqueFunction,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, TextSubstitution
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import RewrittenYaml
from sdformat_tools.urdf_generator import UrdfGenerator
from sdformat_tools.xmacro4sdf import XMLMacro4sdf


def launch_setup(context: LaunchContext) -> list:
    """
    NOTE: Using OpaqueFunction in order to get the context in string format...
    But it is too hacky and not recommended.
    """

    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration("use_sim_time")
    params_file = LaunchConfiguration("params_file")
    rviz_config_file = LaunchConfiguration("rviz_config_file")
    use_rviz = LaunchConfiguration("use_rviz")
    use_respawn = LaunchConfiguration("use_respawn")
    log_level = LaunchConfiguration("log_level")

    # Load the robot xmacro file from the launch configuration
    # 创建XMacro解析器
    xmacro = XMLMacro4sdf()
    # 读取机器人模型文件
    xmacro.set_xml_file(context.launch_configurations["robot_xmacro_file"])

    # Generate SDF from xmacro
    # 展开XMacro
    xmacro.generate()
    # 得到展开后的SDF
    robot_xml = xmacro.to_string()

    # Generate URDF from SDF
    # 创建URDF生成器
    urdf_generator = UrdfGenerator()
    # 读取sdf
    urdf_generator.parse_from_sdf_string(robot_xml)
    # 得到urdf
    robot_urdf_xml = urdf_generator.to_string()

    # Create our own temporary YAML files that include substitutions
    param_substitutions = {"use_sim_time": use_sim_time}

    # 准备一份经过动态处理的参数配置，供后面的节点使用
    # 也就是可以让节点使用启动时指定的值
    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key=namespace,
            param_rewrites=param_substitutions,
            convert_types=True,
        ),
        allow_substs=True,
    )

    stdout_linebuf_envvar = SetEnvironmentVariable(
        "RCUTILS_LOGGING_BUFFERED_STREAM", "1"
    )

    colorized_output_envvar = SetEnvironmentVariable("RCUTILS_COLORIZED_OUTPUT", "1")

    bringup_cmd_group = GroupAction(
        [
            #joint_state_publisher
            # 负责提供关节状态（Joint States）。
            # 例如：某个关节当前转过了多少角度。
            Node(
                # 指定程序所属的ros包
                package="joint_state_publisher",
                # 指定真正运行的可执行程序
                executable="joint_state_publisher",
                name="joint_state_publisher",
                output="screen",
                # 是否在节点退出后重新启动
                respawn=use_respawn,
                respawn_delay=2.0,
                parameters=[configured_params],
                arguments=["--ros-args", "--log-level", log_level],
            ),
            # robot_state_publisher
            # 根据机器人模型（URDF）和关节状态，计算各个 Link 之间的坐标变换（Transform），并发布 TF。
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                output="screen",
                respawn=use_respawn,
                respawn_delay=2.0,
                parameters=[
                    configured_params,
                    {"robot_description": robot_urdf_xml},
                ],
                arguments=["--ros-args", "--log-level", log_level],
            ),
            Node(
                # 控制是否启动rviz
                condition=IfCondition(use_rviz),
                package="rviz2",
                executable="rviz2",
                # 让rviz加载指定的配置文件
                arguments=["-d", rviz_config_file],
                output="screen",
            ),
        ]
    )

    return [
        stdout_linebuf_envvar,
        colorized_output_envvar,
        bringup_cmd_group, #启动节点组
    ]

# ROS 2Launch会调用这个函数 获得这个文件的启动描述
def generate_launch_description():
    # Get the launch directory
    bringup_dir = get_package_share_directory("pb2025_robot_description")

    declare_namespace_cmd = DeclareLaunchArgument(
        "namespace",
        default_value="",
        description="Top-level namespace",
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        "use_sim_time",
        default_value="False",
        description="Use simulation (Gazebo) clock if true",
    )

    declare_robot_name_cmd = DeclareLaunchArgument(
        "robot_name",
        default_value="simulation_robot",
        description="The file name of the robot xmacro to be used",
    )

    declare_robot_xmacro_file_cmd = DeclareLaunchArgument(
        "robot_xmacro_file",
        default_value=[
            # Use TextSubstitution to concatenate strings
            TextSubstitution(text=os.path.join(bringup_dir, "resource", "xmacro", "")),
            LaunchConfiguration("robot_name"),
            TextSubstitution(text=".sdf.xmacro"),
        ],
        description="The file path of the robot xmacro to be used",
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        "params_file",
        default_value=os.path.join(bringup_dir, "params", "robot_description.yaml"),
        description="Full path to the ROS2 parameters file to use for all launched nodes",
    )

    declare_rviz_config_file_cmd = DeclareLaunchArgument(
        "rviz_config_file",
        default_value=os.path.join(bringup_dir, "rviz", "visualize_robot.rviz"),
        description="Full path to the RViz config file to use",
    )

    declare_use_rviz_cmd = DeclareLaunchArgument(
        "use_rviz", default_value="True", description="Whether to start RViz"
    )

    declare_use_respawn_cmd = DeclareLaunchArgument(
        "use_respawn",
        default_value="False",
        description="Whether to respawn if a node crashes. Applied when composition is disabled.",
    )

    declare_log_level_cmd = DeclareLaunchArgument(
        "log_level", default_value="info", description="log level"
    )

    # Create the launch description and populate
    # 创建一个空的launch描述u对象 可以理解为一个启动任务清单
    ld = LaunchDescription()

    # Declare the launch options
    # 注册启动参数 将前面定义的参数声明加入启动清单 这样在启动launch的时候 就可以传入这些参数
    ld.add_action(declare_namespace_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_robot_name_cmd)
    ld.add_action(declare_robot_xmacro_file_cmd)
    ld.add_action(declare_params_file_cmd)
    ld.add_action(declare_rviz_config_file_cmd)
    ld.add_action(declare_use_rviz_cmd)
    ld.add_action(declare_use_respawn_cmd)
    ld.add_action(declare_log_level_cmd)

    # Add the actions to launch all of the nodes
    # 注册启动函数
    # 这里是整个 Launch 文件的连接点。
    # OpaqueFunction 会在 Launch 执行阶段调用 launch_setup()。
    # 随后返回完整的 LaunchDescription，交给 ROS 2 Launch 系统执行。
    ld.add_action(OpaqueFunction(function=launch_setup))

    return ld
