#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
import yaml
import os
from ament_index_python.packages import get_package_share_directory

class MultiGoalNavNode(Node):
    def __init__(self):
        super().__init__('multi_goal_nav_node')
        self.nav_client = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self.goals = []
        self.current_goal_index = 0
        self.timer = self.create_timer(2.0, self.load_and_navigate)
        self.get_logger().info('多目标点导航节点已启动，等待 Nav2...')

    def speak(self, msg):
        # 彩色终端显示语音播报
        print("\033[1;36m" + "=" * 60 + "\033[0m")
        print("\033[1;32m[语音播报]\033[0m \033[1;33m" + msg + "\033[0m")
        print("\033[1;36m" + "=" * 60 + "\033[0m\n")

    def load_and_navigate(self):
        if len(self.goals) == 0:
            try:
                package_path = get_package_share_directory('multi_goal_nav')
                config_path = os.path.join(package_path, 'config', 'goals.yaml')
                with open(config_path, 'r') as f:
                    data = yaml.safe_load(f)
                    self.goals = data.get('goals', [])
                self.get_logger().info('加载了 ' + str(len(self.goals)) + ' 个目标点')
                self.speak('已加载 ' + str(len(self.goals)) + ' 个目标点')
            except Exception as e:
                self.get_logger().error('加载配置文件失败: ' + str(e))
                return

        if self.current_goal_index >= len(self.goals):
            self.get_logger().info('所有目标点已到达，导航完成！')
            self.speak('所有目标点已到达，导航完成')
            self.timer.cancel()
            return

        goal = self.goals[self.current_goal_index]
        goal_msg = PoseStamped()
        goal_msg.header.frame_id = 'map'
        goal_msg.pose.position.x = goal['x']
        goal_msg.pose.position.y = goal['y']
        goal_msg.pose.orientation.w = 1.0

        self.get_logger().info('前往目标点 ' + str(self.current_goal_index + 1) + ': x=' + str(goal['x']) + ', y=' + str(goal['y']))
        self.speak('正在前往目标点 ' + str(self.current_goal_index + 1))
        self.nav_client.wait_for_server()

        nav_goal = NavigateToPose.Goal()
        nav_goal.pose = goal_msg

        future = self.nav_client.send_goal_async(nav_goal)
        future.add_done_callback(self.goal_response_callback)
        self.timer.cancel()

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn('目标点被 Nav2 拒绝')
            self.speak('目标点被拒绝，跳过')
            self.current_goal_index += 1
            self.timer = self.create_timer(1.0, self.load_and_navigate)
            return
        self.get_logger().info('目标点已被接受，等待到达...')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.goal_result_callback)

    def goal_result_callback(self, future):
        result = future.result()
        if result.result:
            self.get_logger().info('到达目标点 ' + str(self.current_goal_index + 1) + '！')
            self.speak('已到达目标点 ' + str(self.current_goal_index + 1))
        else:
            self.get_logger().warn('目标点 ' + str(self.current_goal_index + 1) + ' 导航失败')
            self.speak('目标点 ' + str(self.current_goal_index + 1) + ' 导航失败')
        self.current_goal_index += 1
        self.timer = self.create_timer(1.0, self.load_and_navigate)

def main(args=None):
    rclpy.init(args=args)
    node = MultiGoalNavNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
