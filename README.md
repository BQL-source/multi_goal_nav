# ROS 2 多目标点顺序导航系统（TurtleBot3 + Nav2）

基于 **ROS 2 Humble + TurtleBot3 Burger + Gazebo 11 + Nav2** 的室内移动机器人仿真项目。在单点定点导航的基础上，自研多目标点任务调度节点，读取 YAML 目标点配置并依次下发导航任务，支持目标被拒绝或导航失败时自动切换到下一个点，并通过彩色终端日志输出运行状态。

[![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-orange)]()
[![ROS2](https://img.shields.io/badge/ROS2-Humble-blue)]()
[![Gazebo](https://img.shields.io/badge/Gazebo-11-green)]()
[![Python](https://img.shields.io/badge/Python-3.10+-yellow)]()
[![License](https://img.shields.io/badge/License-MIT-lightgrey)]()

> 底层仿真、定位与路径规划复用 ROS 2 / Nav2 成熟框架；多目标点调度、配置加载、异常切换与状态反馈为自主开发。

## 效果演示

| 仿真环境与激光雷达 | SLAM 建图与 AMCL 定位 |
| :---: | :---: |
| ![Gazebo 与激光雷达](docs/images/01_gazebo_lidar.png) | ![SLAM 建图与定位](docs/images/02_slam_amcl.png) |

| 多目标点顺序导航终端日志 | 动态障碍物避障 |
| :---: | :---: |
| ![多目标导航日志](docs/images/03_multi_goal_terminal.png) | ![动态避障](docs/images/04_dynamic_obstacle.png) |

项目说明书与测试报告中包含成员姓名、学号等个人信息，因此未放入公开仓库；如需在简历或答辩中展示，可在脱敏后另行提供。

## 核心功能

- **YAML 配置化目标点**：在 `config/goals.yaml` 中增删坐标即可改变巡逻路线，无需修改节点代码。
- **顺序任务调度**：节点通过 Nav2 的 `NavigateToPose` Action 依次下发目标点，到达后自动前往下一点，全部完成后停止。
- **异常自动切换**：目标点被 Nav2 拒绝或导航失败时，自动跳过当前点并继续后续任务，避免任务队列中断。
- **终端状态播报**：以彩色日志输出“加载目标点 / 前往目标点 / 到达 / 失败 / 被拒绝”等状态，不依赖网络或语音服务。
- **动态避障**：由 Nav2 的局部规划器（DWA）结合激光雷达实时数据完成障碍物绕行，节点负责任务级调度。

## 系统架构

```mermaid
flowchart LR
    YAML[goals.yaml] --> NODE[multi_goal_nav_node<br/>任务调度]
    NODE -- NavigateToPose Action --> NAV2[Nav2<br/>AMCL / A* / DWA]
    NAV2 --> CMD[cmd_vel]
    CMD --> ROBOT[TurtleBot3 / Gazebo]
    LIDAR[激光雷达] --> NAV2
    ROBOT --> LIDAR
```

## 运行环境

- Ubuntu 22.04
- ROS 2 Humble
- Gazebo Classic 11
- TurtleBot3 Burger
- Nav2（`navigation2`、`nav2_bringup`）
- 建图工具：SLAM Toolbox 或 Cartographer（二选一，按实际建图方案安装）
- Python 3.10、`python3-yaml`

安装依赖：

```bash
sudo apt update
sudo apt install -y \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-turtlebot3 \
  ros-humble-turtlebot3-gazebo \
  ros-humble-slam-toolbox \
  ros-humble-cartographer \
  ros-humble-cartographer-ros \
  python3-yaml
```

## 目录结构

```text
multi_goal_nav/
├── package.xml
├── setup.py
├── setup.cfg
├── resource/
│   └── multi_goal_nav            # ament 资源标记文件
├── config/
│   └── goals.yaml                # 目标点坐标配置
├── launch/
│   └── multi_goal_nav.launch.py  # Gazebo + 调度节点启动文件
└── multi_goal_nav/
    ├── __init__.py
    └── multi_goal_nav_node.py    # 多目标点调度节点（核心）
```

## 编译

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
# 将本仓库中的 multi_goal_nav 文件夹放入 src 目录
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

## 运行

### 方式一：分终端启动（推荐，便于观察）

**终端 1：启动 Gazebo 仿真环境**

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

**终端 2：启动 Nav2（需要地图）**

如果已有建好的地图：

```bash
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
  use_sim_time:=true \
  map:=/绝对路径/地图.yaml
```

如果还没有地图，可先使用 SLAM Toolbox 或 Cartographer 在线建图，保存后再加载。

**终端 3：启动多目标点调度节点**

```bash
source ~/ros2_ws/install/setup.bash
ros2 run multi_goal_nav multi_goal_nav_node
```

节点启动后会自动读取 `config/goals.yaml` 并开始顺序导航。

### 方式二：一键启动 Gazebo 与调度节点

```bash
source ~/ros2_ws/install/setup.bash
ros2 launch multi_goal_nav multi_goal_nav.launch.py
```

> 说明：该 launch 文件只拉起 Gazebo 与调度节点，**不包含 Nav2 和地图**。请按“方式一”另行启动 Nav2；如需把 Nav2、地图和参数一并纳入一键启动，可在 launch 中追加 `navigation2` 的 `IncludeLaunchDescription`。

## 修改目标点

编辑 `config/goals.yaml`：

```yaml
goals:
  - x: -2.5
    y: 1.5
  - x: 2.5
    y: 1.5
  - x: 0.0
    y: -2.0
```

使用 `--symlink-install` 编译后，修改 YAML 并重启节点即可生效；若未使用软链接安装，需要重新执行 `colcon build`。

## 动态障碍物

测试中在 Gazebo 场景内手动插入自定义小球模型（`My Sphere`）作为动态障碍，Nav2 依据激光雷达数据进行局部避障。该模型未包含在本仓库中，可在 Gazebo 中通过 `Insert` 菜单添加，或自行编写 `model.sdf` / `model.config` 后放入 `~/.gazebo/models/`。

## 常见问题

- **提示找不到 `multi_goal_nav_node`**：确认已 `source install/setup.bash`，且 `setup.py` 的 `entry_points` 与命令名一致（本项目为 `multi_goal_nav_node`）。
- **提示找不到 `goals.yaml`**：确认 `colcon build` 成功，且 `setup.py` 已将 `config/*.yaml` 安装到 `share/multi_goal_nav/config/`。
- **RViz 中 Docking / Selector 面板加载失败**：属于 Nav2 RViz 插件版本差异，不影响导航功能，可关闭对应面板。
- **仓库未包含地图文件**：地图需自行建图保存，或使用其他现成地图；没有地图时可先进行在线 SLAM 建图。

## 项目成员（匿名）

- 成员 A：项目统筹、测试与文档
- 成员 B：核心节点开发与导航调试
- 成员 C：仿真测试
- 成员 D：文档整理

## 许可证

本项目采用 [MIT License](LICENSE)。
