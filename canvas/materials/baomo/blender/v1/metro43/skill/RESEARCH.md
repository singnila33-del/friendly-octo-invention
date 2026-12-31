# 地铁站 V1 反复返修研究记录
## 先查文献和失败案例
- [中国图象图形学报，遮挡人体姿态估计综述](https://www.cjig.cn/zh/article/doi/10.11834/jig.230730/) 讨论遮挡造成结构信息丢失。项目应用建议为可见关节优先，遮挡或出画的关节用前后帧和骨长约束，单列不确定性。
- [斯坦福 HuMoR 失败案例 1 和 4](https://geometry.stanford.edu/projects/humor/supp.html) 明示首帧严重遮挡和躺卧时的地面估计风险。[论文](https://geometry.stanford.edu/projects/humor/docs/humor.pdf) 联合考虑接触位置与运动。项目应对掌根、腕、前臂分别测真实地面和凸条的间隙，支撑期间测世界坐标漂移，离地时解除约束。
## 再筛选开源实现
- [mov2rig](https://github.com/dextune/mov2rig) 已有本地 edits.py 和 review.py。保留原观测和修订记录，使用同一时间轴。其 take 格式与本项目投影数组不同，不能直接将 projected.json 当作 take。
- [Blender Agent Skills](https://github.com/EL4CTEO/blender-skills) 可选 camera_frame 检查跨帧裁切。特写需保留任务书要求的裁顶，不能自动重构图。尚未接入。上述工具均不代替真人动作验收。
## 本地证据和放行条件
4.2 与 4.3 试算第 25–28 帧两膝水平投影间距分别约为 87、42、46、54 和 48、6、17、35 像素。第 26 帧纵坐标约 382 和 359，画高 360。出画关节不能当作原片实测。下一步检查三维腿部实体间距、膝弯方向与脚底支撑，再对照 22–30 帧原片可见髋部和大腿。611–615 逐帧看右腿抬起及左脚支撑。保留未通过项，禁止以投影平滑代替动作核对。
