from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    ExecuteProcess,
    RegisterEventHandler,
    DeclareLaunchArgument,
    TimerAction
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnProcessExit
from launch.substitutions import LaunchConfiguration
from nav2_common.launch import ReplaceString


def generate_launch_description():
    package_name = "mecanumbot_nav"
    package_share_path = get_package_share_path(package_name)

    world_xacro_path = package_share_path / "world" / "maze.sdf.xacro"
    world_path = package_share_path / "world" / "maze.sdf"
    nav2_config_path = package_share_path / "config" / "navigation.yaml"
    map_path = package_share_path / "map" / "maze.yaml"
    rviz_config_path = package_share_path / "rviz" / "nav2.rviz"

    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')

    convert_xacro_cmd = ExecuteProcess(
        cmd=["xacro", str(world_xacro_path), "-o", str(world_path)],
        output="screen"
    )

    simulation_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [str(package_share_path / "launch" / "simulation.launch.py")]
        ),
        launch_arguments={
            "world": str(world_path),
            "rviz_config": str(rviz_config_path)
        }.items()
    )

    nav2_bringup_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [get_package_share_path("nav2_bringup") / "launch" / "bringup_launch.py"]
        ),
        launch_arguments={
            "map": str(map_path),
            "params_file": str(nav2_config_path),
            "use_sim_time": use_sim_time,
            "use_namespace": "true",
            "namespace": namespace
        }.items()
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            name="namespace",
            default_value="mecanumbot",
            description="Top-level namespace"
        ),
        DeclareLaunchArgument(
            name='use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock if true'
        ),

        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=convert_xacro_cmd,
                on_exit=[simulation_cmd]
            )
        ),

        TimerAction(
            period=8.0,
            actions=[nav2_bringup_cmd]
        ),

        convert_xacro_cmd,
    ])
