import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # TurtleBot3 官方仿真环境（Gazebo）
    turtlebot3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(turtlebot3_gazebo, 'launch', 'turtlebot3_world.launch.py')
        )
    )

    # 多目标点顺序导航调度节点
    # 注意：可执行名必须与 setup.py 中 entry_points 注册的名称一致
    multi_goal_node = Node(
        package='multi_goal_nav',
        executable='multi_goal_nav_node',
        name='multi_goal_nav_node',
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        gazebo_launch,
        multi_goal_node,
    ])
