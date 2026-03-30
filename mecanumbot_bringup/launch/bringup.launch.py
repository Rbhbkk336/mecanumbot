from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    package_name = "mecanumbot_bringup"

    navigation_package_name = "mecanumbot_nav"
    navigation_package_share_path = get_package_share_path(navigation_package_name)

    moveit_package_name = "arm_moveit_config"
    moveit_package_share_path = get_package_share_path(moveit_package_name)

    launch_navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(navigation_package_share_path / "launch" / "navigation.launch.py")
        )
    )

    launch_moveit = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            str(moveit_package_share_path / "launch" / "arm_moveit.launch.py")
        )
    )

    return LaunchDescription([
        launch_navigation,
        launch_moveit
    ])