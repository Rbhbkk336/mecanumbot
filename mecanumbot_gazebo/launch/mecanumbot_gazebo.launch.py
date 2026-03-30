from ament_index_python import get_package_share_path

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnExecutionComplete
from launch.actions import RegisterEventHandler


def generate_launch_description():
    package_name = "mecanumbot_gazebo"

    package_share_path = get_package_share_path(package_name)
    
    gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(package_share_path / "launch" / "gazebo.launch.py")]
        )
    )

    spawn_robot_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(package_share_path / "launch" / "spawn.launch.py")]
        )
    )

    return LaunchDescription([
        RegisterEventHandler(
            OnExecutionComplete(
                target_action=gazebo_cmd,
                on_completion=[spawn_robot_cmd]
            )
        ),
        gazebo_cmd
    ])