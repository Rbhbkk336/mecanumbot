from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    DeclareLaunchArgument,
    TimerAction
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    package_name = "mecanumbot_nav"
    package_share_path = get_package_share_path(package_name)

    gazebo_package_share_path = get_package_share_path("mecanumbot_gazebo")
    controllers_package_share_path = get_package_share_path("mecanumbot_control")

    rviz_config = LaunchConfiguration("rviz_config")
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')

    gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(gazebo_package_share_path / "launch" / "mecanumbot_gazebo.launch.py")]
        ),
    )

    rviz_cmd = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", rviz_config],
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}]
    )

    rectificated_laser_cmd = Node(
        package=package_name,
        executable="rectificated_laser",
        name="rectificated_laser",
        output="screen",
        namespace=namespace,
        remappings=[
            ("/scan", "/mecanumbot/scan"),
            ("/rectificated_scan", "/mecanumbot/rectificated_scan")
        ]
    )

    controllers_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(controllers_package_share_path / "launch" / "controllers.launch.py")]
        ),
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            name="rviz_config",
            default_value=str(package_share_path / "rviz" / "simulation.rviz"),
            description="Path to RViz config file"
        ),
        DeclareLaunchArgument(
            name='namespace',
            default_value='mecanumbot',
            description='Top-level namespace'
        ),
        DeclareLaunchArgument(
            name='use_sim_time',
            default_value='true',
            description='Use simulation clock'
        ),

        TimerAction(
            period=4.0,
            actions=[rviz_cmd, rectificated_laser_cmd, controllers_cmd]
        ),

        gazebo_cmd,
    ])
