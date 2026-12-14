"""Minimal protocol example: always brakes; not a driving baseline."""
# 最小协议示例：始终采取刹车动作；这仅用于跑通流程，并不是一个真正的驾驶基线算法。

class Agent:
    def reset(self, request):
        """回合初始化方法。在每个仿真测试场景开始时，环境会首先调用一次此方法。"""
        # 1. 获取传感器配置：包含各类相机的内参/外参、雷达安装位置等信息，用于后续视觉和点云处理。
        self.sensors = request['sensors']
        # 2. 获取仿真步长：通常为 0.05 秒（对应 20Hz 控制频率），对于预测车辆未来的运动轨迹至关重要。
        self.dt = request['simulation_dt']
        # 3. 获取导航信息：包含起始点、终点以及密集的全局规划路径。
        self.navigation = request['navigation']
        # 4. 获取初始任务：例如“前往某某目的地”或特定场景的定制任务指令。
        self.initial_task = request.get('task')
        # 【接入点】：您可以在此处加载深度学习模型权重、初始化内部状态机或清空缓存历史。
    def run_step(self, request):
        """每一步的执行方法。环境会以固定频率（20Hz）循环调用此方法，直到场景结束。"""
        # Integrate your image preprocessing, state estimation, planner and controller here.
        # 【接入点】：在此处整合你的图像预处理、状态估计（定位/测速）、轨迹规划器和底层控制器。
        # request['sensors'] contains frame/time/valid/data per sensor ID.
        # 输入参数 request['sensors'] 是一个字典，包含了当前帧所有传感器的数据、时间戳、帧号以及有效性标志（valid）。
        # 例如：request['sensors']['front']['data'] 可以获取前置摄像头的 RGB 数组。
        # 获取当前任务（任务可能在运行中途发生改变，例如场景 S6 目的地不可用与任务改变）。
        task = request.get('task')
        # 返回底层车辆控制指令。
        # throttle: 油门踏板深度 (0.0 到 1.0)
        # brake:   刹车踏板深度 (0.0 到 1.0)
        # steer:   方向盘转角 (-1.0 到 1.0，通常 -1 为左满舵，1 为右满舵)
        # reverse: 是否倒车 (布尔值)
        # hand_brake: 是否拉起手刹 (布尔值)
        # 当前示例中：throttle=0.0, brake=1.0 意味着油门踩死为0，刹车踩死为1，车辆将原地刹停。
        return dict(throttle=0.0, brake=1.0, steer=0.0, reverse=False, hand_brake=False)
    def close(self):
        """回合关闭方法。在场景结束或测试断开时调用，用于释放资源。"""
        pass
        # 【接入点】：在此处清理临时文件、释放 GPU 显存资源，或者关闭你的算法模块中的线程池。