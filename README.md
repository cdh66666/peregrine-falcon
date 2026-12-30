# 游隼 · Peregrine Falcon

可收展双翼、独立俯仰和偏航、尾轮转向的机械游隼。当前版本 **V18**，用于地面试装与机构研究，尚未完成实物承载或飞行验证。

[下载 Fusion 可动装配体](../../raw/main/V18/Falcon-V18-Motion.f3d) · [安装与验证](V18/安装与验证.md) · [零件目录](V18/) · [测试记录](tests/)

![V18 双翼从全展收至 63° 再展开](preview/wing.gif)

## 看机构怎么动

| 右侧连杆 · 隐去外壳和翼面 | 尾轮转向 · 从底部看 |
|---|---|
| ![连杆运动](preview/link.gif) | ![尾轮转向](preview/wheel.gif) |
| **水平尾翼 · 俯仰** | **垂直方向舵 · 偏航** |
| ![尾翼俯仰](preview/pitch.gif) | ![方向舵偏航](preview/yaw.gif) |

动画由 V18 装配网格和关节轨迹生成，角标显示驱动角度。局部视图隐藏了遮挡件，播放速度仅用于演示。[全展静态图](preview/final.png) · [侧视图](preview/profile.png)

## 在 Fusion 中试转

导入 F3D，展开关节，右键选择「驱动关节」。先从全展位置缓慢收翼，观察两侧翼尖是否对称，再逐一试尾部控制。

|关节|范围|观察重点|
|---|---|---|
|V18 DRIVE|0° 至 −63°|只驱动主关节，连杆随动|
|V16 转向 · 后移|±25°|轮叉与轮轴绕新主销同步转动|
|俯仰|±25°|一体式水平尾翼|
|偏航|±20°|前置舵机带动一体式方向舵|

![收翼](preview/folded.png)

## 这版解决了什么

早期实车出现地面左偏、低速转向困难，翼连杆受力后也可能越过死点。V18 调换了方向舵支架和尾轮总成的前后位置，增加连杆背筋、挡块和关节限位。轴距从 113 增至 156.5 mm，前轮座加高 6 mm，按等径三轮落地计算，机头上仰约 2.2°。实车跑偏和抗倾覆效果仍需复测。

![侧视与轨迹](preview/proof.png)

## 零件选用

|目录|用途|
|---|---|
|[V18](V18/)|24 件新版 STEP 和对应 STL。fan、rudder 为整件，stand、carrier、front 为新轮座与舵座。L 后缀代表左侧，raw 开头是建模输入，不要重复打印|
|[V17](V17/)|沿用的机壳、面部和压条。旧说明只参考这些部分，翼面以 V18 为准|
|[wheel16](wheel16/)|沿用 turn 和 rod。fixed 仅供脚本生成新 carrier，不能直接代替新座|
|[早期装配说明](docs/装配.md)|原骨架、打印轮轴和紧固件历史参考|
|[tests](tests/)|轨迹、重新打开后的关节角与有限元输出，连杆以 rods.txt 加密网格为准|

STL 保留设计坐标，切片前逐件确认摆放、支撑和孔位。F3D 中保留隐藏旧件。先核对实物孔距，再决定是否加工。

## 从源码复查

在独立工作副本根目录运行。建模脚本会覆盖同名输出。完整装配和关节以 F3D 为准，下面的脚本用于零件生成与数值检查。

```sh
python -m pip install cadquery numpy trimesh gmsh scikit-fem scipy shapely neuralfoil
python build18.py links wings tails
python move18.py
python fea18.py
python fea18.py stand carrier front
python aero18.py
```

升力数字来自两个截面的二维估算。完整工况、边界条件和未验证项见[工程说明](V18/安装与验证.md)。
