# 奥雷蒙特 · Auremont

使用 **Rust + Bevy 0.15** 与 **Blender Python** 构建的中世纪湖畔王城探索与双人联机互动项目，包含骑士与美乐蒂元素公主角色、双坐骑骑乘系统、动作互动、昼夜天气与权威 Linux 联机服务端。

## 核心特性

- **开放湖畔王城场景**：由 [art/build.py](art/build.py) 程序化生成的王城、堡垒、礼拜堂、学院、歌剧院、码头、农庄及南郊，共 192 个可交互门扇入口，支持步行、攀爬、游泳、鸟瞰与旅行地图传送。
- **骑士 & 美乐蒂公主（Blender 资产管线）**：
  - 骑士（[assets/characters/knight/knight.glb](assets/characters/knight/knight.glb)）：CC0 动漫男性基础模型搭配哥特钢甲、披风与腰间佩剑。
  - 美乐蒂公主（[assets/characters/princess/princess.glb](assets/characters/princess/princess.glb)）：CC0 动漫少女原版服饰搭配原创美乐蒂风兔耳头巾、黄花与蝴蝶结。
  - **双坐骑 & 马术骑姿**：骑士枣红战马（[assets/mounts/warhorse/warhorse.glb](assets/mounts/warhorse/warhorse.glb)）与公主樱粉白马（[assets/mounts/princess_horse/princess_horse.glb](assets/mounts/princess_horse/princess_horse.glb)），配连续蒙皮缰绳、前后开口马镫与解析 2-Bone IK 对称马术坐姿。
- **骑士 ↔ 公主动作交互**：支持致意（Greet）、赠礼玫瑰（Gift）、共舞（Dance）、守护（Protect）与单人角色切换 / 双人联机同步。
- **模型与逻辑严格解耦（R4）**：游戏逻辑通过 [assets/characters/registry.json](assets/characters/registry.json)、[assets/mounts/registry.json](assets/mounts/registry.json) 与各模型 `manifest.json`（逻辑动画名、挂点 Socket 与步幅/坐姿偏移）驱动，更换外部 Blender 模型无需修改 Rust 游戏逻辑，并配有自动化校验脚本 [checks/verify_decoupling.py](checks/verify_decoupling.py)。
- **跨平台客户端 + Linux 联机服务端**：
  - `crates/auremont_proto`：版本化 NDJSON/TCP 联机协议（角色分配、姿态、门状态、双坐骑与动作交互）。
  - `crates/auremont_server`：面向 Linux 的无图形权威联机服务端，支持 macOS / Windows 客户端联机接入。

## 操作按键

| 按键 | 操作 |
|---|---|
| Enter / Tab | 切换鸟瞰与地面漫游 |
| V | 切换第一、第三人称 |
| WASD、Shift | 移动、跑步、加速游泳或骑马疾驰 |
| 鼠标、滚轮、方向键 | 地面单击捕获鼠标，Esc 释放；滚轮调节第三人称视距 |
| E | 靠近并朝向入口，打开或关闭门（步骑皆可） |
| Space、Q、X | 跳跃、向移动方向翻滚、开关自动巡行 |
| C、W/S、A/D | 面对实体表面攀爬与翻越 |
| G | 召唤/骑乘或下马（骑士与公主各自拥有专属坐骑） |
| Y / U / I / P（或 HUD 提示） | 触发骑士与公主动作交互、切换角色（单机模式） |
| J | 前往东桥游泳码头 |
| M / 1–0 | 打开旅行地图 / 快捷传送 |
| O、F、T、B、L | 切换昼夜时段、天气、雷暴与闪电 |
| N、[、] | 静音、调节游戏音量 |
| K、F1、H、R | 保存截图、帮助、隐藏界面、重置位置 |

## 快速开始

### 1. 生成主场景模型

为了保持开源仓库轻量化，约 1 GB 的主世界模型 `assets/auremont.glb` 及中间纹理未提交到 Git 仓库。克隆后可运行 Blender 脚本重建主场景（需安装 Blender 5.x，以及 Python 的 `numpy` 与 `Pillow`，并按 [art/scans/index.json](art/scans/index.json) 准备 CC0 PBR 扫描贴图）：

```sh
python3 art/materials.py
python3 art/foliage.py
blender -b --factory-startup --python-exit-code 1 -P art/build.py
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
- 原创脚本、Rust 代码、美乐蒂头巾、骑士盔甲披风、马具与玫瑰道具均在本仓库中以源码形式提供。
