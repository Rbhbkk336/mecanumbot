from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    RegisterEventHandler,
    IncludeLaunchDescription,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnExecutionComplete
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from nav2_common.launch import ReplaceString


def generate_launch_description():
    package_name = "mecanumbot_gazebo"
    package_share_path = get_package_share_path(package_name)
    bridge_config_path = package_share_path / "config" / "ros_gz_bridge.yaml"

    description_package_name = "mecanumbot_description"
    description_package_share_path = get_package_share_path(description_package_name)

    namespace = LaunchConfiguration('namespace')

    robot_description_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(description_package_share_path / "launch" / "description.launch.py")
        ),
        launch_arguments={
            "namespace": namespace,
            "use_sim_time": "true"
        }.items()
    )

    spawn_robot_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(get_package_share_path("ros_gz_sim") / "launch" / "gz_spawn_model.launch.py"),
        ),
        launch_arguments={
            "topic": [namespace, "/robot_description"],
            "name": namespace,
            "world": "empty",
            "x": "-4.5",
            "y": "0.0",
            "z": "0.0",
            "Y": "0.0"
        }.items(),
    )

    namespaced_bridge_file = ReplaceString(
        source_file=str(bridge_config_path),
        replacements={'<robot_namespace>': ('/', namespace)}
    )
    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        namespace=namespace,
        parameters=[{"config_file": namespaced_bridge_file}],
        output="screen",
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            name="namespace",
            default_value="mecanumbot",
            description="Top-level namespace"
        ),
        RegisterEventHandler(
            event_handler=OnExecutionComplete(
                target_action=robot_description_cmd,
                on_completion=[spawn_robot_cmd],
            )
        ),
        RegisterEventHandler(
            event_handler=OnExecutionComplete(
                target_action=spawn_robot_cmd,
                on_completion=[ros_gz_bridge]
            )
        ),

        robot_description_cmd,
    ])

