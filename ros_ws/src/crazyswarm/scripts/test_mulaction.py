"""
多机/单机控制脚本（全版本兼容，旋转360°修复）
1. 1号机先起飞1米，其他间隔2秒起飞0.8米
2. 前进0.2m → 后退0.2m
3. 左移0.2m → 右移0.2m
4. 原地旋转360°
5. 降落
"""

import numpy as np
from pycrazyswarm import Crazyswarm

# ====================== 参数 ======================
TAKEOFF_DURATION = 2.5
MOVE_DURATION = 2.5
ROTATE_DURATION = 4.0    # 旋转360°总时间
EXTRA_WAIT = 1.0
HEIGHT_MAIN = 1.0
HEIGHT_OTHER = 0.8
TAKEOFF_INTERVAL = 2.0
LAND_HEIGHT = 0.04
LAND_DURATION = 2.5

def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    all_cfs = swarm.allcfs.crazyflies
    count = len(all_cfs)
    print(f"检测到 {count} 架飞机")

    # 起飞
    if count >= 1:
        print("1号机起飞...")
        all_cfs[0].takeoff(HEIGHT_MAIN, TAKEOFF_DURATION)
        
        if count >= 2:
            timeHelper.sleep(TAKEOFF_INTERVAL)
            print("2~号机起飞...")
            for cf in all_cfs[1:]:
                cf.takeoff(HEIGHT_OTHER, TAKEOFF_DURATION)
        
        timeHelper.sleep(TAKEOFF_DURATION + EXTRA_WAIT)
        print("起飞完成")

    # 前进 0.2m
    print("前进 0.2m")
    for cf in all_cfs:
        pos = cf.initialPosition + np.array([0.2, 0, 0])
        cf.goTo(pos, 0.0, MOVE_DURATION)
    timeHelper.sleep(MOVE_DURATION + EXTRA_WAIT)

    # 后退 0.2m
    print("后退 0.2m")
    for cf in all_cfs:
        pos = cf.initialPosition + np.array([0.0, 0.0, 0.0])
        cf.goTo(pos, 0.0, MOVE_DURATION)
    timeHelper.sleep(MOVE_DURATION + EXTRA_WAIT)

    # 左移 0.2m
    print("左移 0.2m")
    for cf in all_cfs:
        pos = cf.initialPosition + np.array([0.0, 0.2, 0.0])
        cf.goTo(pos, 0.0, MOVE_DURATION)
    timeHelper.sleep(MOVE_DURATION + EXTRA_WAIT)

    # 右移 0.2m
    print("右移 0.2m")
    for cf in all_cfs:
        pos = cf.initialPosition + np.array([0.0, 0.0, 0.0])
        cf.goTo(pos, 0.0, MOVE_DURATION)
    timeHelper.sleep(MOVE_DURATION + EXTRA_WAIT)

    # ====================== 旋转 360°（终极修复版，所有版本通用） ======================
    print("开始旋转 360°")
    for cf in all_cfs:
        # 获取当前悬停高度位置
        current_pos = cf.position()
        # 分段旋转 0° → 120° → 240° → 360°，实现平滑旋转360°
        cf.goTo(current_pos, yaw=2*np.pi/3, duration=ROTATE_DURATION/3)
    timeHelper.sleep(ROTATE_DURATION/3 + 0.1)
    
    for cf in all_cfs:
        current_pos = cf.position()
        cf.goTo(current_pos, yaw=4*np.pi/3, duration=ROTATE_DURATION/3)
    timeHelper.sleep(ROTATE_DURATION/3 + 0.1)
    
    for cf in all_cfs:
        current_pos = cf.position()
        cf.goTo(current_pos, yaw=2*np.pi, duration=ROTATE_DURATION/3)
    timeHelper.sleep(ROTATE_DURATION/3 + 0.5)
    
    print("旋转360°完成")

    # 降落
    print("开始降落")
    for cf in all_cfs:
        cf.land(LAND_HEIGHT, LAND_DURATION)
    timeHelper.sleep(LAND_DURATION + EXTRA_WAIT)

    print("✅ 全部任务完成！")

if __name__ == "__main__":
    main()
