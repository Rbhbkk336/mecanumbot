from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    DeclareLaunchArgument
)
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, TextSubstitution
from launch.event_handlers import OnExecutionComplete


def generate_launch_description():
    package_name = "mecanumbot_gazebo"
    package_share_path = get_package_share_path(package_name)

    bridge_path = package_share_path / "config" / "gz_bridge.yaml"

    world = LaunchConfiguration("world")

    gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(get_package_share_path("ros_gz_sim") / "launch" / "gz_sim.launch.py")]
        ),
        launch_arguments={
            "gz_args": [
                TextSubstitution(text=f" -r -v 3 "),
                world,
            ]
        }.items(),
    )

    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": str(bridge_path)}],
        output="screen",
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "world",
                default_value="empty.sdf",
                description="path to SDF world file"
            ),

            ros_gz_bridge,
            gazebo_cmd,
        ]
    )
