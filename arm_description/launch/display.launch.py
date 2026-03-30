from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource


def generate_launch_description():
    package_name = "arm_description"

    package_share_path = get_package_share_path(package_name)

    gui = LaunchConfiguration("gui")
    rviz_config = LaunchConfiguration("rviz_config")

    joint_state_publisher_node = Node(
        package="joint_state_publisher",
        executable="joint_state_publisher",
        name="joint_state_publisher",
        condition=UnlessCondition(gui),
    )

    joint_state_publisher_gui_node = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        name="joint_state_publisher_gui",
        condition=IfCondition(gui),
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", rviz_config],
        output="screen",
    )

    launch_description = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(package_share_path / "launch" / "description.launch.py")
        )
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
            launch_description,
            joint_state_publisher_node,
            joint_state_publisher_gui_node,
            rviz_node,
        ]
    )
