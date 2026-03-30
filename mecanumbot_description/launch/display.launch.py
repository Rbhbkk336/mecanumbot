from ament_index_python.packages import get_package_share_path

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from nav2_common.launch import ReplaceString

def generate_launch_description():
    package_name = "mecanumbot_description"

    package_share_path = get_package_share_path(package_name)

    rviz_config = LaunchConfiguration("rviz_config")
    use_sim_time = LaunchConfiguration("use_sim_time")
    namespace = LaunchConfiguration("namespace")

    joint_state_publisher_gui_cmd = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        name="joint_state_publisher_gui",
        output="screen",
        namespace=namespace,
        parameters=[{"use_sim_time": use_sim_time}]
    )

    namespaced_rviz_file = ReplaceString(
        source_file=rviz_config,
        replacements={'<robot_namespace>': ('/', namespace)}
	)
    rviz_cmd = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", namespaced_rviz_file],
        output="screen",
        namespace=namespace,
        parameters=[{"use_sim_time": use_sim_time}]
    )

    robot_description_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(package_share_path / "launch" / "description.launch.py")
        ),
        launch_arguments={"xacro_args": "display:=true"}.items()
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                name="gui",
                default_value="true",
                description="Use joint_state_publisher_gui",
                choices=["true", "false"],
            ),
            DeclareLaunchArgument(
                name="rviz_config",
                default_value=str(package_share_path / "rviz" / "urdf.rviz"),
                description="Path to the RViz config file",
            ),
            DeclareLaunchArgument(
                name='use_sim_time',
                default_value='false',
                description='Use simulation (Gazebo) clock if true'
            ),
            DeclareLaunchArgument(
                name="namespace",
                default_value="mecanumbot",
                description="Top-level namespace"
            ),

            robot_description_cmd,
            joint_state_publisher_gui_cmd,
            rviz_cmd,
        ]
    )
