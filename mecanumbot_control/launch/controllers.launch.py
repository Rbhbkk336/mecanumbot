from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, TextSubstitution
from launch.actions import RegisterEventHandler, DeclareLaunchArgument
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node


def generate_launch_description():

    namespace = LaunchConfiguration("namespace")

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        namespace=namespace,
        arguments=["joint_state_broadcaster"]
    )

    robot_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        output='screen',
        namespace=namespace,
        arguments=[
            'mecanum_robot_controller',  
            "--controller-ros-args",
            [TextSubstitution(text='--remap /'),
            namespace,
            TextSubstitution(text='/mecanum_robot_controller/tf_odometry:=/'),
            namespace,
            TextSubstitution(text='/tf')]
        ],
    )

    imu_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        namespace=namespace,
        arguments=["imu_sensor_broadcaster"]
    )

    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        namespace=namespace,
        arguments=["arm_controller"]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            name="namespace",
            default_value="mecanumbot",
            description="Top-level namespace"
        ),

        RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=joint_state_broadcaster_spawner,
                on_exit=[robot_controller_spawner, imu_broadcaster_spawner, arm_controller_spawner]
            )
        ),
        joint_state_broadcaster_spawner
    ])