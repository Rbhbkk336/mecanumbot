from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    package_name = "arm_description"

    package_share_path = get_package_share_path(package_name)

    model_path = LaunchConfiguration("model")

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": Command(["xacro", " ", model_path, " "])}],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                name="model",
                default_value=str(package_share_path / "urdf" / "arm.urdf.xacro"),
                description="Path to the URDF model file",
            ),

            robot_state_publisher,
        ]
    )
