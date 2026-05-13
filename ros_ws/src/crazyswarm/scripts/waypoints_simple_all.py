"""Multiple CFs: takeoff, follow absolute-coords waypoints, land. 多机同步飞行"""

import numpy as np

from pycrazyswarm import Crazyswarm


Z = 0.5
TAKEOFF_DURATION = 2.5
GOTO_DURATION = 3.0
WAYPOINTS = np.array([
    (0.3, 0.0, Z),
    (0.3, 0.3, Z),
    (0.0, 0.3, Z),
    (0.0, 0.0, Z),
])


def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    # 获取 所有 无人机（关键修改）
    all_cfs = swarm.allcfs.crazyflies

    # ----------------------
    # 所有飞机 一起起飞
    # ----------------------
    for cf in all_cfs:
        cf.takeoff(targetHeight=Z, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)

    # ----------------------
    # 所有飞机 一起飞所有航点（关键）
    # ----------------------
    for p in WAYPOINTS:
        # 每到一个航点，所有飞机同时飞过去
        for cf in all_cfs:
            cf.goTo(cf.initialPosition + p, yaw=0.0, duration=GOTO_DURATION)
        timeHelper.sleep(GOTO_DURATION + 1.0)

    # ----------------------
    # 所有飞机 一起降落
    # ----------------------
    for cf in all_cfs:
        cf.land(targetHeight=0.05, duration=TAKEOFF_DURATION)
    timeHelper.sleep(TAKEOFF_DURATION + 1.0)


if __name__ == "__main__":
    main()
