from ament_index_python.packages import get_package_share_path
from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

from moveit_configs_utils import MoveItConfigsBuilder
from nav2_common.launch import ReplaceString

def generate_launch_description():
    package_name = "arm_moveit_config"

    package_share_path = get_package_share_path(package_name)

    moveit_config = MoveItConfigsBuilder("arm", package_name="arm_moveit_config").to_moveit_configs()

    allow_trajectory_execution = LaunchConfiguration("allow_trajectory_execution")
    publish_monitored_planning_scene = LaunchConfiguration("publish_monitored_planning_scene")
    capabilities = LaunchConfiguration("capabilities")
    disable_capabilities = LaunchConfiguration("disable_capabilities")
    namespace = LaunchConfiguration('namespace')
    use_sim_time = LaunchConfiguration('use_sim_time')

    moveit_group_configuration = {
        "publish_robot_description_semantic": True,
        "allow_trajectory_execution": allow_trajectory_execution,
        "capabilities": ParameterValue(capabilities, value_type=str),
        "disable_capabilities": ParameterValue(disable_capabilities, value_type=str),
        "publish_planning_scene": publish_monitored_planning_scene,
        "publish_geometry_updates": publish_monitored_planning_scene,
        "publish_state_updates": publish_monitored_planning_scene,
        "publish_transforms_updates": publish_monitored_planning_scene
    }
    moveit_group_params = {
        **moveit_config.to_dict(),
        **moveit_group_configuration
    }
    moveit_group_cmd = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        namespace=namespace,
        parameters=[
            moveit_group_params, 
            {"use_sim_time": True}
        ]
    )

    rviz_parameters = {
        **moveit_config.planning_pipelines,
        **moveit_config.robot_description_kinematics,
        **moveit_config.joint_limits
    }
    namespaced_rviz_file = ReplaceString(
        source_file=str(package_share_path / "config" / "moveit.rviz"),
        replacements={'<robot_namespace>': ('/', namespace)}
	)
    rviz_cmd = Node(
        package="rviz2",
        executable="rviz2",
        output="screen",
        namespace=namespace,
        arguments=["-d", namespaced_rviz_file],
        parameters=[
            rviz_parameters,
            {"use_sim_time": use_sim_time}
        ],
        remappings=[
            ("/display_planned_path", "display_planned_path"),
            ("/attached_collision_object", "attached_collision_object"),
            ("/rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/feedback", "rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/feedback"),
            ("/rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/update", "rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/update"),
            ("/rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/get_interactive_markers", "rviz_moveit_motion_planning_display/robot_interaction_interactive_marker_topic/get_interactive_markers"),
            ("/execute_trajectory", "execute_trajectory"),
            ("/move_action", "move_action"),
            ("/trajectory_execution_event", "trajectory_execution_event"),
            ("/compute_cartesian_path", "compute_cartesian_path"),
            ("/get_planner_params", "get_planner_params"),
            ("/query_planner_interface", "query_planner_interface"),
            ("/set_planner_params", "set_planner_params")
        ]
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "allow_trajectory_execution",
            default_value="true",
            description="Whether to allow MoveGroup to execute trajectories",
        ),

        DeclareLaunchArgument(
            "publish_monitored_planning_scene",
            default_value="true",
            description="Publish monitored planning scene",
        ),

        DeclareLaunchArgument(
            "capabilities",
            default_value="",
            description="Comma-separated list of capabilities to enable",
        ),

        DeclareLaunchArgument(
            "disable_capabilities",
            default_value="",
            description="Comma-separated list of capabilities to disable",
        ),
        DeclareLaunchArgument(
            name='namespace',
            default_value='mecanumbot',
            description='Top-level namespace'
        ),
        DeclareLaunchArgument(
            name='use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock if true'
        ),
        
        moveit_group_cmd,
        rviz_cmd
    ])