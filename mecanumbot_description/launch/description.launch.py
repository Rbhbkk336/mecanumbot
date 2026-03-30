from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    package_name = "mecanumbot_description"
    package_share_path = get_package_share_path(package_name)

    namespace = LaunchConfiguration("namespace")
    use_sim_time = LaunchConfiguration('use_sim_time')
    xacro_args = LaunchConfiguration("xacro_args")

    model_path = str(package_share_path / "urdf" / "mecanumbot.urdf.xacro")

    robot_state_publisher_cmd = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        namespace=namespace,
        parameters=[{
            "robot_description": Command([
                "xacro ",
                model_path,
                " ",
                xacro_args
            ]),
            "use_sim_time": use_sim_time
        }]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            name='use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'
        ),
        DeclareLaunchArgument(
            name="namespace",
            default_value="",
            description="Top-level namespace"
        ),
        DeclareLaunchArgument(
            name="xacro_args",
            default_value="display:=false",
            description="Arguments passed to xacro"
        ),

        robot_state_publisher_cmd,
    ])

