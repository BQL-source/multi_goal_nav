from setuptools import setup
import os
from glob import glob

package_name = 'multi_goal_nav'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # 安装目标点配置文件
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        # 安装 launch 文件，否则 ros2 launch 找不到
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='multi_goal_nav contributors',
    maintainer_email='todo@example.com',
    description='Sequential multi-goal navigation node for TurtleBot3 with Nav2',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'multi_goal_nav_node = multi_goal_nav.multi_goal_nav_node:main',
        ],
    },
)
