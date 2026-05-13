"""Takeoff-hover-land for MULTIPLE CF. 多台同时起飞、悬停、降落"""

from pycrazyswarm import Crazyswarm

TAKEOFF_DURATION = 2.5
HOVER_DURATION = 5.0

def main():
    swarm = Crazyswarm()
    timeHelper = swarm.timeHelper
    
    # 获取所有连接的无人机
    all_cfs = swarm.allcfs.crazyflies

    # ----------------------
    # 所有飞机 同时起飞
    # ----------------------
    for cf in all_cfs:
        cf.takeoff(targetHeight=1.0, duration=TAKEOFF_DURATION)
    
    # 等待起飞 + 悬停时间
    timeHelper.sleep(TAKEOFF_DURATION + HOVER_DURATION)

    # ----------------------
    # 所有飞机 同时降落
    # ----------------------
    for cf in all_cfs:
        cf.land(targetHeight=0.04, duration=2.5)
    
    timeHelper.sleep(TAKEOFF_DURATION)

if __name__ == "__main__":
    main()
