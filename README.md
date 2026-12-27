# 奥雷蒙特 · Auremont

使用 **Rust + Bevy 0.15** 与 **Blender Python** 构建的中世纪湖畔王城探索与双人联机互动项目，包含骑士与美乐蒂元素公主角色、双坐骑骑乘系统、动作互动、昼夜天气与权威 Linux 联机服务端。

## 核心特性

- **开放湖畔王城场景**：由 [art/build.py](art/build.py) 程序化生成，含 192 个入口、6,451 扇活动窗和 343 段楼梯。楼上有 94 扇落地窗可通往阳台。沿湖畔村主路向南走，可经林间栈道登上 42.7 米高的观景台，再下山前往南岸。
- **高地要塞**：按 6 到正门，按 E 开门。进入大厅后沿两侧石阶登上唱诗席，继续沿折返楼梯上行。主楼与中央塔共 11 层，5 至 7 层有通道连接两座 9 层钟楼。靠近窗户按 E 开关。
- **写实光照与水面**：Bevy 客户端使用 HDR 天空环境光、材质粗糙度分级反射、级联阴影和环境光遮蔽。近岸浅水可见折射和水底焦散，远处湖面映出天色。
- **昼夜流逝**：从清晨 06:15 开始，现实 4 分钟走完游戏中的一天。日出、白昼、日落、晚霞、夜晚、午夜按顺序过渡，随后迎来次日清晨。
- **水路与远山**：每座码头初始停靠一艘可驾驶的划艇，25 座码头加上湖面上的 4 艘，共有 29 艘。地图上的青色圆点标出码头，船形图标显示划艇实时位置。可从外湖游上山麓浅滩，或在鸟瞰视角选中雪峰落脚。
- **骑士 & 美乐蒂公主（Blender 资产管线）**：
  - 骑士（[assets/characters/knight/knight.glb](assets/characters/knight/knight.glb)）：CC0 动漫男性基础模型搭配哥特钢甲与腰间佩剑。
  - 美乐蒂公主（[assets/characters/princess/princess.glb](assets/characters/princess/princess.glb)）：CC0 动漫少女原版服饰搭配原创美乐蒂风兔耳头巾、黄花与蝴蝶结。
  - **双坐骑 & 马术骑姿**：骑士枣红战马（[assets/mounts/warhorse/warhorse.glb](assets/mounts/warhorse/warhorse.glb)）与公主樱粉白马（[assets/mounts/princess_horse/princess_horse.glb](assets/mounts/princess_horse/princess_horse.glb)），配连续蒙皮缰绳、前后开口马镫与解析 2-Bone IK 对称马术坐姿。
- **骑士 ↔ 公主动作交互**：支持致意、赠礼玫瑰、共舞、守护、击掌和欢呼，可单机切换角色或双人联机互动。
- **模型与逻辑严格解耦（R4）**：游戏逻辑通过 [assets/characters/registry.json](assets/characters/registry.json)、[assets/mounts/registry.json](assets/mounts/registry.json) 与各模型 `manifest.json`（逻辑动画名、挂点 Socket 与步幅/坐姿偏移）驱动，更换外部 Blender 模型无需修改 Rust 游戏逻辑，并配有自动化校验脚本 [checks/verify_decoupling.py](checks/verify_decoupling.py)。
- **跨平台客户端 + Linux 联机服务端**：
  - `crates/auremont_proto`：NDJSON/TCP 联机协议 v3，同步角色姿态、门窗状态、坐骑、划艇与双人动作。客户端与服务器需一同更新，服务端编译时读取 `assets/town.json`。
  - `crates/auremont_server`：面向 Linux 的无图形权威联机服务端，支持 macOS / Windows 客户端联机接入。

## 操作按键

| 按键 | 操作 |
|---|---|
| Enter / Tab | 切换鸟瞰与地面漫游 |
| V | 切换第一、第三人称 |
| WASD、Shift | 移动、跑步、加速游泳或骑马疾驰 |
| 鼠标、滚轮、方向键 | 地面单击捕获鼠标，Esc 释放；滚轮调节第三人称视距 |
| E | 靠近并朝向门窗开关，抬头可选择高处的窗户。单机鸟瞰时开关全城窗户 |
| Space、Q、X | 跳跃、向移动方向翻滚、开关自动巡行 |
| C、W/S、A/D | 面对实体表面攀爬与翻越 |
| G | 召唤/骑乘或下马（骑士与公主各自拥有专属坐骑） |
| U、I | 切换双人动作、发起或接受互动 |
| Z、Y | 单机切换角色、切换同伴跟随或待命 |
| J、E | 前往东桥码头、上船。游到小艇旁也可按 E 上船 |
| W/S、A/D、Shift、E（船上） | 前划或倒划，松开后滑行。A/D 转向，Shift 加速，E 靠岸或下水 |
| M / 1–0 | 打开旅行地图 / 快捷传送。地图单击设标，滚轮缩放，拖动平移 |
| Shift + 鼠标左键 | 在地图或鸟瞰视角选择落点。地图优先选择街面或室内，鸟瞰按点击的高度落脚，水面进入游泳 |
| F5、F6、F7、F8 | 前往日出、日落、晚霞、午夜 |
| O、P | 切到下一时段、暂停或继续时间。切换时段会保留当前的运行或暂停状态 |
| F、T、B、L | 天气、自动天气、雷暴与闪电 |
| N、[、] | 静音、调节游戏音量 |
| K、F1、H、R | 保存截图、帮助、隐藏界面、重置位置 |

在 Blender 中播放 1–144 帧可预览小艇滑行与门窗开合。移动名为 `Skiff_编号_Hull` 的船体时，两支桨会一起移动。

## 快速开始

### 1. 生成主场景模型

为了保持开源仓库轻量化，约 1 GB 的主世界模型 `assets/auremont.glb` 及中间纹理未提交到 Git 仓库。克隆后可运行 Blender 脚本重建主场景（需安装 Blender 5.x，以及 Python 的 `numpy` 与 `Pillow`，并按 [art/scans/index.json](art/scans/index.json) 准备 CC0 PBR 扫描贴图）：

```sh
python3 art/materials.py
python3 art/foliage.py
blender -b --factory-startup --python-exit-code 1 -P art/build.py
python3 checks/swim.py
python3 checks/verify.py
```

如需重新构建角色、马匹与道具（需按 [art/characters/ATTRIBUTION.md](art/characters/ATTRIBUTION.md) 下载 CC0 基础素材到 `art/characters/sources/`）：

```sh
blender -b --factory-startup --python-exit-code 1 -P art/characters/build_all.py
```

### 2. 运行客户端与测试

```sh
cargo test --workspace --locked
python3 checks/verify_decoupling.py
cargo run --release --locked
```

打包 Apple Silicon macOS 应用包（需先生成 `assets/auremont.glb`）：

```sh
./package_macos.sh
```

### 3. 启动 Linux 联机服务端

```sh
cargo run --release --locked -p auremont-server -- --bind 0.0.0.0:7878 --tick-hz 30 --max-clients 2
```

客户端联机示例：

```sh
cargo run --release --locked -- --server <SERVER_IP>:7878 --role knight
cargo run --release --locked -- --server <SERVER_IP>:7878 --role princess
```

Linux `systemd` 部署模板位于 [deploy/linux/](deploy/linux/)。

## 素材与许可归属

- 角色、马匹、动作库与武器基础素材均采用 **CC0 1.0** 开源素材，完整来源与修改记录见 [art/characters/ATTRIBUTION.md](art/characters/ATTRIBUTION.md)。
- 场景 PBR 材质来源与作者清单见 [art/scans/index.json](art/scans/index.json)（Poly Haven CC0 授权）。
- 原创脚本、Rust 代码、美乐蒂头巾、骑士盔甲、马具与玫瑰道具均在本仓库中以源码形式提供。
