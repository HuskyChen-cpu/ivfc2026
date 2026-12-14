# IVFC CARLA 标准测试车与传感器参数说明

本文介绍 CARLA 0.9.16 环境中的 IVFC 定制 MKZ 标准测试车、固定传感器布局、相机内参和算法输入格式。环境统一安装传感器并推进仿真，算法通过 SDK 接收数据。

## 1. 车辆与运行配置

| 项目 | 配置 |
|---|---|
| 标准车型 | IVFC 定制林肯 MKZ |
| 车辆蓝图 ID | `vehicle.ivfc.mkz_final` |
| CARLA 版本 | 0.9.16 |
| SDK 传感器配置 | `fixed-rig-v1` |
| 几何标定文件 | `sdk/ivfc_mkz_scene0061_rig.json` |
| 运行配置生成 | `sdk/fixed_sensors.py` 的 `standard_sensors()` |
| 仿真步长 | 0.05 秒 |
| 正常算法请求间隔 | 0.05 秒 |
| 实体传感器采样周期 | 0.05 秒，20 Hz |
| 车速状态读取频率 | 20 Hz |

在公开测试包根目录查询完整发布配置：

```bash
sudo python3 controller.py --show-interface
```

Reset 请求的 `sensors` 包含各传感器的安装位置、姿态和专用参数，`sensor_configuration_id` 标识完整运行配置。

## 2. 传感器配置总览

| 输入 | 数量 | 主要参数 | 频率 |
|---|---|---|---|
| RGB 相机 | 6 | 输出 1600×900，BGRA uint8 | 20 Hz |
| 毫米波雷达 | 5 | 250 m，水平 120°、垂直 20°，1500 点/秒 | 20 Hz |
| 激光雷达 | 1 | 32 线，70 m，水平 360°，345600 点/秒，20 转/秒 | 20 Hz |
| GNSS | 1 | 纬度、经度、高程 | 20 Hz |
| IMU | 1 | 三轴加速度、三轴角速度、compass | 20 Hz |
| 车速状态 | 1 项 | m/s | 20 Hz |

合计 14 个实体传感器和 1 项车速状态输入。算法使用 SDK ID 查找观测。

## 3. 安装坐标与名称

安装位置为车辆 Actor 局部坐标，X 向前、Y 向右、Z 向上，平移单位米，pitch/yaw/roll 单位度。以下位置已完成源标定到 Actor 坐标的转换，算法无需再次翻转 Y 或叠加后轴偏移。

表内位置与姿态保留 6 位小数，算法读取 Reset 配置中的完整精度。

| SDK ID | 标定通道 | 方位 | x | y | z | pitch | yaw | roll |
|---|---|---|---|---|---|---|---|---|
| `front` | `CAM_FRONT` | 前向 | 0.307193 | -0.015946 | 1.477482 | -0.323226 | -0.325455 | -0.046128 |
| `rear` | `CAM_BACK` | 后向 | -1.365272 | -0.003452 | 1.545628 | 0.959396 | -179.857407 | 0.229229 |
| `front_left` | `CAM_FRONT_LEFT` | 左前 | 0.130280 | -0.494632 | 1.475853 | 0.140225 | -55.160667 | 0.121436 |
| `front_right` | `CAM_FRONT_RIGHT` | 右前 | 0.157250 | 0.493404 | 1.462272 | -0.781992 | 56.397316 | 0.518892 |
| `rear_left` | `CAM_BACK_LEFT` | 左后 | -0.357907 | -0.484795 | 1.557495 | -0.917357 | -108.596801 | -0.215210 |
| `rear_right` | `CAM_BACK_RIGHT` | 右后 | -0.378720 | 0.480568 | 1.528920 | -0.932012 | 110.789213 | 0.619177 |
| `radar_front` | `RADAR_FRONT` | 前向 | 2.018402 | -0.000000 | 0.466524 | 0.000000 | -0.200000 | 0.000000 |
| `radar_front_left` | `RADAR_FRONT_LEFT` | 左前侧 | 1.028402 | -0.800000 | 0.746524 | 0.000000 | -88.360000 | 0.000000 |
| `radar_front_right` | `RADAR_FRONT_RIGHT` | 右前侧 | 1.028402 | 0.800000 | 0.736524 | 0.000000 | 90.980000 | 0.000000 |
| `radar_rear_left` | `RADAR_BACK_LEFT` | 左后 | -1.955598 | -0.628000 | 0.496524 | 0.000000 | -174.410000 | 0.000000 |
| `radar_rear_right` | `RADAR_BACK_RIGHT` | 右后 | -1.955598 | 0.618000 | 0.496524 | 0.000000 | 176.110000 | 0.000000 |
| `lidar` | `LIDAR_TOP` | 车顶 | -0.449885 | -0.000000 | 1.806754 | -1.388376 | -0.124693 | 0.338126 |
| `gps` | `GPS` | 后轴地面参考点 | -1.393598 | -0.000000 | -0.033476 | 0.000000 | 0.000000 | 0.000000 |
| `imu` | `IMU` | 后轴地面参考点 | -1.393598 | -0.000000 | -0.033476 | 0.000000 | 0.000000 | 0.000000 |

几何标定中的 `T_actor_from_sensor_carla` 将 CARLA 传感器局部 XYZ 转换到车辆 Actor 局部 XYZ。变换到世界坐标时，继续使用对应时刻的车辆位姿。GNSS 和 IMU 使用表列的后轴地面参考点。

## 4. 六个 RGB 相机

### 4.1 输出尺寸与内参

环境原始渲染尺寸为 1660×1004，按采样偏移进行亚像素重采样，输出 1600×900 BGRA 图像。相机输出内参为：

```text
K = [[fx, 0, cx],
     [0, fy, cy],
     [0, 0, 1]]
```

下表来自 `standard_sensors()` 的 `intrinsic` 和 `fov` 字段。

| SDK ID | fx | fy | cx | cy | 输出 fov（度） |
|---|---|---|---|---|---|
| `front` | 1266.417203 | 1266.417203 | 816.267020 | 491.507066 | 64.561479 |
| `rear` | 809.220991 | 809.220991 | 829.219600 | 481.778424 | 89.343387 |
| `front_left` | 1272.597947 | 1272.597947 | 826.615493 | 479.751654 | 64.309837 |
| `front_right` | 1260.847445 | 1260.847445 | 807.968245 | 495.334427 | 64.789755 |
| `rear_left` | 1256.741481 | 1256.741481 | 792.112574 | 492.775747 | 64.958960 |
| `rear_right` | 1259.513741 | 1259.513741 | 807.252905 | 501.195799 | 64.844630 |

### 4.2 渲染与采样字段

| 字段 | 用途 |
|---|---|
| `width` / `height` | 输出图像尺寸 1600 / 900 |
| `intrinsic` | 实际发送图像的完整 3×3 内参 |
| `fov` | 输出图像的水平 FOV 描述 |
| `render_width` / `render_height` | 原始渲染尺寸 1660 / 1004 |
| `render_fov` | 原始渲染的水平 FOV |
| `source_pixel_offset_xy` | 从原始渲染图像采样的 x/y 偏移 |

算法使用 `intrinsic` 投影实际收到的图像。图像缩放、裁剪后，相机矩阵按相同操作更新。

### 4.3 图像属性

| 属性 | 配置 |
|---|---|
| lens_k | 0.0 |
| lens_kcube | 0.0 |
| lens_circle_multiplier | 0.0 |
| enable_postprocess_effects | false |
| motion_blur_intensity | 0.0 |

相机数据格式为 `uint8[900,1600,4]`，通道顺序 B、G、R、A。模型需要 RGB 时进行通道转换，按模型要求处理尺寸和归一化。

```python
sample = request['sensors']['front']
if sample['valid']:
    bgra = sample['data']
    rgb = bgra[:, :, [2, 1, 0]].copy()
```

## 5. 五个毫米波雷达

雷达使用 `sensor.other.radar`，五个输入共享以下配置：

| 属性 | 配置 | 单位 |
|---|---|---|
| range | 250.0 | 米 |
| horizontal_fov | 120.0 | 度 |
| vertical_fov | 20.0 | 度 |
| points_per_second | 1500 | 点/仿真秒 |
| sensor_tick | 0.05 | 仿真秒 |

| 其他属性 | 配置 |
|---|---|
| noise_seed | 0 |

SDK 将每条雷达检测整理为：

```text
[depth, altitude, azimuth, velocity]
```

数组为 `float32[N,4]`，距离单位米，角度单位弧度，速度单位 m/s。每帧检测条数通过数组长度读取。

## 6. 车顶激光雷达

LiDAR 使用 `sensor.lidar.ray_cast`，SDK ID 为 `lidar`，标定通道为 `LIDAR_TOP`。

| 属性 | 配置 | 单位 |
|---|---|---|
| channels | 32 | 线 |
| range | 70.0 | 米 |
| points_per_second | 345600 | 点/仿真秒 |
| rotation_frequency | 20.0 | 转/仿真秒 |
| horizontal_fov | 360.0 | 度 |
| upper_fov | 10.0 | 度 |
| lower_fov | -30.0 | 度 |
| sensor_tick | 0.05 | 仿真秒 |

| 其他属性 | 配置 |
|---|---|
| noise_stddev | 0.0 |
| dropoff_general_rate | 0.0 |
| dropoff_zero_intensity | 0.0 |
| noise_seed | 0 |

LiDAR 每 0.05 秒旋转一圈。按 345600 点/秒和 20 转/秒估算，每圈约 17280 条射线，每线约 540 条；每帧命中点数通过收到的数组长度读取。

数据为 `float32[N,4]`，列顺序为 x、y、z、intensity，XYZ 位于 LiDAR 局部坐标，单位米。

```python
points = request['sensors']['lidar']['data']
xyz = points[:, :3]
intensity = points[:, 3]
```

## 7. GNSS IMU 与车速

### 7.1 GNSS

SDK ID 为 `gps`，类型为 `sensor.other.gnss`。输出为 `float64[3]`，顺序为纬度、经度、高程；纬经度单位度，高程单位米。

| 属性 | 配置 |
|---|---|
| noise_seed | 0 |
| noise_lat_stddev | 0.0 |
| noise_lat_bias | 0.0 |
| noise_lon_stddev | 0.0 |
| noise_lon_bias | 0.0 |
| noise_alt_stddev | 0.0 |
| noise_alt_bias | 0.0 |

### 7.2 IMU

SDK ID 为 `imu`，类型为 `sensor.other.imu`。输出为 `float64[7]`，顺序为：

```text
[ax, ay, az, gx, gy, gz, compass]
```

加速度单位 m/s²，角速度单位 rad/s，compass 单位 rad。

| 属性 | 配置 |
|---|---|
| noise_seed | 0 |
| noise_accel_stddev_x | 0.0 |
| noise_accel_stddev_y | 0.0 |
| noise_accel_stddev_z | 0.0 |
| noise_gyro_stddev_x | 0.0 |
| noise_gyro_stddev_y | 0.0 |
| noise_gyro_stddev_z | 0.0 |
| noise_gyro_bias_x | 0.0 |
| noise_gyro_bias_y | 0.0 |
| noise_gyro_bias_z | 0.0 |

### 7.3 车速

SDK ID 为 `speed`，类型为 `sensor.speedometer`，提供长度为 1 的数值数组，表示车速状态，单位 m/s。

```python
speed_mps = float(request['sensors']['speed']['data'][0])
```

## 8. 数据时间与算法接口

每项观测包含以下字段：

| 字段 | 含义 |
|---|---|
| `data` | 已解码的数组 |
| `frame_id` | 数据来源帧号 |
| `timestamp` | 数据来源仿真时间，秒 |
| `valid` | 数据有效标记 |

Step 顶层的 `frame_id` 和 `simulation_time` 表示当前请求时间。场景故障可能造成延迟观测或无效帧，算法读取每项来源时间和有效标记后处理。

世界和实体传感器均按 0.05 秒推进和采样；环境提供最多两条历史观测，按从旧到新排列。算法在 `run_step(request)` 中处理数据，并返回 throttle、brake、steer、reverse、hand_brake 五个控制字段。

接入方法见 [参赛者手册](参赛者手册v2.0.zh-CN.md)，启动与结果查看见 [平台联调指南](CARLA仿真平台联调指南.zh-CN.md)。

## 9. 配置读取与模型适配

环境通过 `standard_sensors()` 生成固定传感器列表：实体 `sensor_tick` 为 0.05 秒，LiDAR `rotation_frequency` 为 20，车速 `reading_frequency` 为 20。几何、相机矩阵和其他属性由配套标定文件生成。

使用 Reset 提供的配置完成模型适配：

1. 按 SDK ID 建立相机、雷达、LiDAR、GNSS 和 IMU 输入映射。
2. 用 `intrinsic` 和安装外参构造模型标定。
3. 按传感器类型处理数组形状和通道顺序。
4. 根据模型的缩放和坐标约定执行变换。
5. 用 timestamp、frame_id 和 valid 管理多传感器时序。
6. 将模型轨迹转换为车辆控制量。

传感器安装与配置由环境统一管理，算法无需自行创建或订阅 CARLA Sensor Actor。
