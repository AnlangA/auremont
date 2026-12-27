use super::*;

#[derive(Component, Clone, Copy)]
pub enum Panel {
    Location,
    Compass,
    Help,
    Action,
}

#[derive(Resource)]
pub struct Language(pub bool);

#[derive(Resource)]
pub struct MapFont(pub Handle<Font>);

pub fn setup(mut commands: Commands, mut fonts: ResMut<Assets<Font>>) {
    // Use a local CJK face if available. No system font files are distributed.
    let face = [
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    .iter()
    .find_map(|p| Font::try_from_bytes(std::fs::read(p).ok()?).ok());
    let cn = face.is_some();
    let font = face.map(|f| fonts.add(f)).unwrap_or_default();
    commands.insert_resource(Language(cn));
    commands.insert_resource(MapFont(font.clone()));
    for kind in [Panel::Location, Panel::Compass, Panel::Help, Panel::Action] {
        let action = matches!(kind, Panel::Action);
        let top = matches!(kind, Panel::Location);
        let compass = matches!(kind, Panel::Compass);
        let mut node = Node {
            position_type: PositionType::Absolute,
            align_items: AlignItems::Center,
            justify_content: JustifyContent::Center,
            width: Val::Percent(100.),
            ..default()
        };
        if top {
            node.top = Val::Px(22.);
            node.justify_content = JustifyContent::Start;
            node.padding.left = Val::Px(24.);
        } else if compass {
            node.top = Val::Px(22.);
            node.justify_content = JustifyContent::End;
            node.padding.right = Val::Px(24.);
        } else {
            node.bottom = Val::Px(if action { 83. } else { 22. });
        }
        commands.spawn(node).with_children(|root| {
            root.spawn((
                Node {
                    max_width: Val::Percent(95.),
                    padding: UiRect::axes(Val::Px(if compass { 15. } else { 18. }), Val::Px(10.)),
                    border: if top {
                        UiRect::left(Val::Px(3.))
                    } else if compass {
                        UiRect::right(Val::Px(3.))
                    } else {
                        UiRect::all(Val::Px(1.))
                    },
                    ..default()
                },
                BackgroundColor(Color::srgba(0.036, 0.069, 0.093, 0.84)),
                BorderColor(Color::srgba(
                    0.96,
                    0.776,
                    0.44,
                    if top || compass { 0.92 } else { 0.58 },
                )),
                BorderRadius::all(Val::Px(5.)),
            ))
            .with_children(|b| {
                b.spawn((
                    Text::new(""),
                    kind,
                    TextFont {
                        font: font.clone(),
                        font_size: if action {
                            19.
                        } else if top {
                            16.
                        } else {
                            15.
                        },
                        ..default()
                    },
                    TextColor(if top || action {
                        Color::srgb(1., 0.865, 0.585)
                    } else if compass {
                        Color::srgb(0.95, 0.91, 0.81)
                    } else {
                        Color::srgb(0.968, 0.937, 0.847)
                    }),
                ));
            });
        });
    }
}

fn title(door: &walk::Door) -> &str {
    let houses = [
        "金穗面包坊",
        "铜鹿酒馆",
        "药剂铺",
        "地图馆",
        "王冠珠宝铺",
        "绸缎庄",
        "蔷薇花房",
        "酒商之家",
        "蜡烛铺",
        "天鹅旅店",
        "炉火铁匠铺",
        "制琴师之家",
        "花园茶室",
        "木匠行会",
        "果园酒坊",
        "狐狸与蕨酒馆",
        "薰衣草农舍",
        "湖畔客栈",
        "磨坊面包屋",
        "织布工坊",
        "车匠之家",
        "路畔书店",
    ];
    match door.key.as_str() {
        "North" => "国王之门",
        "West" => "西城门",
        "East" => "东城门",
        "Citadel" => "高地要塞",
        "Academy" => "星辰学院",
        "Arsenal" => "海事公会",
        "Opera" => "皇家歌剧院",
        "Conservatory" => "皇家温室",
        "Baths" => "七泉浴场",
        "Mint" => "铸币厂",
        "Stables" => "皇家马厩",
        "Horologium" => "钟楼工坊",
        "Mill" => "风车磨坊",
        "Winery" => "丰收酒庄",
        "Armoury" => "王家军械库",
        "Beacon" => "航海博物馆",
        "Templars" => "骑士庄园",
        "Retreat" => "山林行宫",
        "HoneyHall" => "蜂蜜会馆",
        "GrandPrix" => "赛马奖杯厅",
        "Granary" => "谷仓",
        "Abbey" => "北境修道院",
        "Lodge" => "皇家猎庄",
        "SummerCourt" => "夏宫",
        "Garrison" => "北境卫戍厅",
        "Potters" => "陶匠客栈",
        "Alchemy" => "炼金学院",
        "Grotto" => "石窟",
        "Glassworks" => "琉璃工坊",
        "Shipwright" => "造船公会",
        "ClothHall" => "织锦大厅",
        "Gate" => "王冠城门",
        "Palace" => "王宫",
        "Chapel" => "圣奥蕾莉亚礼拜堂",
        k => k
            .strip_prefix("Shop")
            .and_then(|s| s.parse::<usize>().ok())
            .and_then(|i| houses.get(i))
            .copied()
            .unwrap_or(&door.label),
    }
}

#[derive(Component)]
pub struct ControlsPage;

#[derive(Component)]
pub struct NetworkOverlay;

#[derive(Component)]
pub struct NetworkToggleButton;

#[derive(Default)]
pub struct HelpState {
    open: bool,
    size: Vec2,
    audio_toast: f32,
    time_toast: f32,
}

// Scales as one panel so the keycaps and labels align on smaller displays.
fn guide(commands: &mut Commands, font: &Handle<Font>, cn: bool, size: Vec2) {
    const W: f32 = 486.;
    const H: f32 = 856.;
    let k = ((size.x - 24.) / W)
        .min((size.y - 30.) / H)
        .clamp(0.32, 1.12);
    let px = |v: f32| Val::Px(v * k);
    let gold = Color::srgb(1., 0.843, 0.524);
    let paper = Color::srgb(0.952, 0.934, 0.862);
    let tr = |zh: &'static str, en: &'static str| if cn { zh } else { en };
    let text = |line: &'static str, color: Color, points: f32| {
        (
            Text::new(line),
            TextFont {
                font: font.clone(),
                font_size: points * k,
                ..default()
            },
            TextColor(color),
        )
    };
    let lines = [
        ("移动与探索", "MOVEMENT", ""),
        (
            "移动   /   奔跑、疾驰或加速游泳",
            "Move   /   Run, gallop or swim",
            "WASD   Shift",
        ),
        (
            "跳跃   /   翻滚   /   上下马",
            "Jump   /   Roll   /   Mount",
            "Space   Q   G",
        ),
        (
            "自动巡行   /   前往划船与游泳码头",
            "Auto-walk   /   Travel to pier",
            "X   J",
        ),
        (
            "抓住墙面、岩石或码头梯子",
            "Grab a surface or pier ladder",
            "C",
        ),
        (
            "上下攀爬   /   左右横移",
            "Climb up or down   /   Traverse",
            "W S   A D",
        ),
        (
            "开关门窗   /   上下船",
            "Doors, windows or board / leave",
            "E",
        ),
        ("视角与地图", "CAMERA & MAP", ""),
        (
            "鸟瞰与漫游切换   /   人物视角",
            "Walk or orbit   /   Change view",
            "Tab   V",
        ),
        (
            "静止环视人物   /   滚轮调节视距",
            "Orbit idle hero   /   Scroll zoom",
            "Mouse   Wheel",
        ),
        (
            "王城地图（拖动平移、单击设标）",
            "City atlas (drag pan, click pin)",
            "M   1–0",
        ),
        (
            "鸟瞰或地图上选点到达",
            "Travel from orbit or atlas",
            "Shift + Click",
        ),
        (
            "保存高清截图   /   隐藏界面   /   重置",
            "Screenshot   /   Hide HUD   /   Reset",
            "K   H   R",
        ),
        ("天色、天气与声音", "SKY, WEATHER & SOUND", ""),
        (
            "日出 / 日落 / 晚霞 / 午夜",
            "Sunrise / Sunset / Glow / Midnight",
            "F5 – F8",
        ),
        (
            "切换时段   /   暂停或继续时间",
            "Next phase   /   Pause or resume time",
            "O   P",
        ),
        (
            "切换天气   /   自动天气",
            "Cycle weather   /   Automatic",
            "F   T",
        ),
        (
            "雷暴天气   /   闪电开关",
            "Thunderstorm   /   Toggle flashes",
            "B   L",
        ),
        (
            "静音   /   调低或调高音量",
            "Mute   /   Lower or raise volume",
            "N   [   ]",
        ),
        ("角色互动与联机", "DUO INTERACTIONS & MULTIPLAYER", ""),
        (
            "触发/接受双人互动   /   切换互动动作",
            "Trigger/Accept duo action   /   Cycle action",
            "I   U",
        ),
        (
            "切换操控角色   /   同伴跟随或待命",
            "Switch role   /   Companion follow/stay",
            "Z   Y",
        ),
        (
            "联机状态与连接面板（F3 快速连断）",
            "Multiplayer status panel (F3 connect)",
            "F2   F3",
        ),
    ];
    commands
        .spawn((
            ControlsPage,
            GlobalZIndex(250),
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px((size.y - H * k) * 0.5),
                right: Val::Px((size.x * 0.026).clamp(10., 34.)),
                width: px(W),
                height: px(H),
                flex_direction: FlexDirection::Column,
                padding: UiRect::axes(px(21.), px(15.)),
                border: UiRect::all(px(1.)),
                ..default()
            },
            BackgroundColor(Color::srgba(0.031, 0.063, 0.083, 0.962)),
            BorderColor(Color::srgba(0.954, 0.77, 0.43, 0.74)),
            BorderRadius::all(px(7.)),
        ))
        .with_children(|p| {
            p.spawn(Node {
                width: Val::Percent(100.),
                height: px(42.),
                align_items: AlignItems::Center,
                justify_content: JustifyContent::SpaceBetween,
                border: UiRect::bottom(px(1.)),
                ..default()
            })
            .insert(BorderColor(Color::srgba(0.954, 0.77, 0.43, 0.6)))
            .with_children(|head| {
                head.spawn(text(tr("操作指南", "Controls"), paper, 21.));
                head.spawn(text(tr("F1   收起", "F1   Close"), gold, 14.));
            });
            for (zh, en, keys) in lines {
                let heading = keys.is_empty();
                p.spawn(Node {
                    width: Val::Percent(100.),
                    height: px(if heading { 38. } else { 30. }),
                    align_items: AlignItems::Center,
                    justify_content: JustifyContent::SpaceBetween,
                    ..default()
                })
                .with_children(|r| {
                    if heading {
                        r.spawn(text(tr(zh, en), gold, 14.));
                    } else {
                        r.spawn(text(tr(zh, en), paper, 15.));
                        r.spawn((
                            Node {
                                width: px(132.),
                                height: px(23.),
                                align_items: AlignItems::Center,
                                justify_content: JustifyContent::Center,
                                ..default()
                            },
                            BackgroundColor(Color::srgba(0.94, 0.77, 0.48, 0.09)),
                            BorderRadius::all(px(3.)),
                        ))
                        .with_child(text(keys, gold, 13.5));
                    }
                });
            }
        });
}

fn compass_label(view: &View, cn: bool) -> String {
    if view.aerial || !view.ready {
        return String::new();
    }
    let deg = view.heading.to_degrees().rem_euclid(360.);
    let idx = ((deg + 22.5) / 45.).floor() as usize % 8;
    let dir = if cn {
        ["北", "东北", "东", "东南", "南", "西南", "西", "西北"][idx]
    } else {
        ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][idx]
    };
    let mut s = format!("{dir}  {:03.0}°", deg);
    if let Some(pin) = view.waypoint {
        let delta = pin * PLAN - view.pos;
        let dist = delta.length().round() as i32;
        let target_heading = delta.x.atan2(delta.y);
        let rel = (target_heading - view.heading)
            .sin()
            .atan2((target_heading - view.heading).cos());
        let arrow = if rel.abs() < 0.35 {
            "↑"
        } else if rel > 2.45 || rel < -2.45 {
            "↓"
        } else if rel > 1.15 {
            "→"
        } else if rel < -1.15 {
            "←"
        } else if rel > 0. {
            "↗"
        } else {
            "↖"
        };
        if cn {
            s.push_str(&format!("   ·   ★ {arrow} {dist} 米"));
        } else {
            s.push_str(&format!("   ·   ★ {arrow} {dist} m"));
        }
    }
    s
}

fn citadel_room(pos: Vec2, height: f32) -> [&'static str; 2] {
    if pos.x.abs() > 15.4 {
        return if pos.x < 0. {
            ["高地要塞 · 西钟楼", "Citadel · West Belfry"]
        } else {
            ["高地要塞 · 东钟楼", "Citadel · East Belfry"]
        };
    }
    // Split each flight at mid-height, so the label changes on the way up.
    match height {
        h if h >= 51.5 => ["要塞 11 层 · 观景台", "Citadel 11 · Lookout"],
        h if h >= 46. => ["要塞 10 层 · 灯塔上廊", "Citadel 10 · Upper Lantern"],
        h if h >= 40.5 => ["要塞 9 层 · 灯塔下廊", "Citadel 9 · Lower Lantern"],
        h if h >= 35.2 => ["要塞 8 层 · 观星阁", "Citadel 8 · Observatory"],
        h if h >= 30. => ["要塞 7 层 · 藏书室", "Citadel 7 · Archive"],
        h if h >= 24.8 => ["要塞 6 层 · 军议厅", "Citadel 6 · War Council"],
        h if h >= 19.5 => ["要塞 5 层 · 军械厅", "Citadel 5 · Armoury"],
        h if h >= 14.2 => ["要塞 4 层 · 高窗廊", "Citadel 4 · Clerestory"],
        h if h >= 8.6 => ["要塞 3 层 · 拱廊", "Citadel 3 · Arcade"],
        h if h >= 2.8 => ["要塞 2 层 · 唱诗席", "Citadel 2 · Choir Loft"],
        _ => ["要塞 1 层 · 星穹大厅", "Citadel 1 · Star Hall"],
    }
}

fn district(view: &View, cn: bool) -> &'static str {
    let pos = view.pos / PLAN;
    let name = if view.aerial {
        ["奥雷蒙特", "AUREMONT"]
    } else if view.motion.action == crate::motion::Action::Swim || view.boats.active.is_some() {
        ["鹰湖", "Lake of Eagles"]
    } else if crate::motion::wilderness(view.pos) {
        if pos.length_squared() > 700. * 700. {
            ["雪岭与山麓", "Alpine Range"]
        } else {
            ["南岭林道", "Abbey Ridge"]
        }
    } else if (pos.x.abs() < 15.44 && (113.0..161.3).contains(&pos.y))
        || ((15.44..28.94).contains(&pos.x.abs()) && (113.1..127.5).contains(&pos.y))
    {
        citadel_room(pos, view.motion.feet - 25.)
    } else if pos.y > 331. {
        ["北部山林", "North Woods"]
    } else if pos.y < -410. {
        ["南郊花园", "Garden Suburb"]
    } else if pos.y < -211. {
        ["南部农庄", "South Farms"]
    } else if pos.x.abs() > 335. {
        ["郊野庄园", "Country Estates"]
    } else if pos.y >= 190. {
        ["北境行宫", "Northern Marches"]
    } else if pos.x > 211. {
        ["东岸商路", "Eastern Strand"]
    } else if pos.x < -211. {
        ["西岸平原", "Western Marches"]
    } else if pos.x.abs() > 68. {
        match (pos.x > 0., pos.y) {
            (true, y) if y > 59. => ["骑士区", "Knights' Ward"],
            (false, y) if y > 59. => ["艺术区", "Arts Quarter"],
            (true, y) if y < -117. => ["灯塔港", "Beacon Quay"],
            (false, y) if y < -117. => ["葡萄园", "Vineyards"],
            (true, _) => ["东港", "East Harbour"],
            _ => ["学院区", "Academy"],
        }
    } else if pos.y > 42. {
        ["高地要塞", "High Citadel"]
    } else if pos.y >= 16. {
        ["王宫露台", "Royal terrace"]
    } else if pos.y > -34. {
        ["王城街区", "Old town"]
    } else if pos.y > -75. {
        ["圣埃利安桥", "Saint Elian Bridge"]
    } else {
        ["湖畔村", "Abbey Vale"]
    };
    name[usize::from(!cn)]
}

use crate::interaction::interaction_kind_label;

fn role_label(role: auremont_proto::CharacterRole, cn: bool) -> &'static str {
    match (role, cn) {
        (auremont_proto::CharacterRole::Knight, true) => "骑士",
        (auremont_proto::CharacterRole::Knight, false) => "Knight",
        (auremont_proto::CharacterRole::Princess, true) => "公主",
        (auremont_proto::CharacterRole::Princess, false) => "Princess",
    }
}

fn action_hint(
    view: &View,
    town: &Town,
    windows: &crate::casement::Windows,
    interaction: Option<&crate::interaction::InteractionState>,
    mount_catalog: Option<&crate::character::MountCatalog>,
    cn: bool,
) -> String {
    use crate::motion::Action;
    let tr = |zh: &'static str, en: &'static str| if cn { zh } else { en };
    if !view.ready {
        return tr(
            "正在载入奥雷蒙特王城与碰撞网格…",
            "Loading Auremont & collision mesh…",
        )
        .into();
    }
    if view.travel_failed > 0. {
        return tr(
            "这里没有安全落点，请选择附近的平地或水面",
            "Choose a clear patch of land or water",
        )
        .into();
    }
    if view.aerial {
        return String::new();
    }
    if view.capture_toast > 0. {
        return if cn {
            format!("已保存截图   ·   {}", view.capture_label)
        } else {
            format!("Saved screenshot   ·   {}", view.capture_label)
        };
    }
    if let Some(inter) = interaction {
        if inter.status_toast > 0. {
            let msg = inter.localized_toast(cn);
            if !msg.is_empty() {
                return msg.to_owned();
            }
        }
        if let crate::interaction::InteractionPhase::PendingRequest {
            initiator, kind, ..
        } = &inter.phase
        {
            if *initiator != inter.local_role {
                let act = interaction_kind_label(*kind, cn);
                return if cn {
                    format!("[ I ]   接受双人互动 · {act}")
                } else {
                    format!("[ I ]   Accept duo {act}")
                };
            }
        }
    }
    if let Some(message) = crate::boat::hint(view) {
        return message[usize::from(!cn)].into();
    }
    if let Some(index) = view.window_target {
        if windows.is_passage(index) {
            return if windows.is_open(index) {
                tr("[ E ]   关闭阳台落地窗", "[ E ]   Close balcony window")
            } else {
                tr(
                    "[ E ]   打开落地窗通往阳台",
                    "[ E ]   Open window to balcony",
                )
            }
            .into();
        }
        return if windows.is_open(index) {
            tr("[ E ]   关窗", "[ E ]   Close window")
        } else {
            tr("[ E ]   开窗", "[ E ]   Open window")
        }
        .into();
    }
    if view.horse_hint > 0. {
        return tr(
            "请在开阔的平地上下马",
            "Move to clear ground to mount or dismount",
        )
        .into();
    }
    if view.blocked > 0. {
        return tr("请退后一步，给门留出空间", "Step back to clear the door").into();
    }
    if view.mounted {
        if let Some(i) = view.near_door(town) {
            let d = &town.doors[i];
            let act = if d.open {
                tr("关门", "Close")
            } else {
                tr("开门", "Open")
            };
            return format!(
                "[ E ]   {}    ·    {}",
                act,
                if cn { title(d) } else { &d.label }
            );
        }
        return tr(
            "Shift  疾驰    Space  跳跃    G  下马    E  开关门",
            "Shift Gallop   Space Jump   G Dismount   E Door",
        )
        .into();
    }
    let msg = match view.motion.action {
        Action::Climb => tr(
            "W S  上下    A D  横移    Space  松手",
            "W S  Climb    A D  Traverse    Space  Release",
        ),
        Action::Mantle => tr("翻越", "Pulling up"),
        Action::Swim if view.motion.at_pier => tr("C  抓住码头梯子", "C  Grab the pier ladder"),
        Action::Swim if view.motion.can_grip => tr("[ C ]   攀上岸边", "[ C ]   Grip the bank"),
        Action::Swim => tr(
            "WASD  游泳    Shift  加速    C  攀爬",
            "WASD  Swim    Shift  Sprint    C  Climb",
        ),
        Action::Roll => tr("翻滚", "Rolling"),
        Action::Jump | Action::Fall if view.motion.can_grip => tr("[ C ]   抓住", "[ C ]   Grip"),
        Action::Jump | Action::Fall => "",
        _ if view.motion.at_pier => tr(
            "C  爬下梯子    朝水面移动并按 Space 跳入水中",
            "C  Climb down    Move out + Space  Dive in",
        ),
        _ => {
            if let Some(i) = view.near_door(town) {
                let d = &town.doors[i];
                let act = if d.open {
                    tr("关门", "Close")
                } else {
                    tr("开门", "Open")
                };
                return format!(
                    "[ E ]   {}    ·    {}",
                    act,
                    if cn { title(d) } else { &d.label }
                );
            }
            if view.motion.can_grip {
                tr("[ C ]   攀爬", "[ C ]   Climb")
            } else if view.pos.distance(view.horse_pos) < 3.4 {
                let role =
                    interaction.map_or(auremont_proto::CharacterRole::Knight, |i| i.local_role);
                let mount_label = mount_catalog
                    .map(|mc| {
                        let m = &mc.get(role).manifest;
                        if cn && !m.display_name_zh.is_empty() {
                            m.display_name_zh.as_str()
                        } else if !cn && !m.display_name.is_empty() {
                            m.display_name.as_str()
                        } else if cn {
                            "坐骑"
                        } else {
                            "mount"
                        }
                    })
                    .unwrap_or_else(|| if cn { "坐骑" } else { "mount" });
                return if cn {
                    format!("[ G ]   骑上{mount_label}")
                } else {
                    format!("[ G ]   Mount {mount_label}")
                };
            } else if let Some(inter) = interaction {
                let a = inter.actor(inter.local_role);
                let b = inter.actor(inter.local_role.other());
                if matches!(inter.phase, crate::interaction::InteractionPhase::Idle)
                    && crate::interaction::can_interact(
                        a,
                        b,
                        crate::interaction::LOCAL_INTERACT_MAX_DIST,
                    )
                    .is_ok()
                {
                    let kind = interaction_kind_label(inter.selected_kind, cn);
                    return if cn {
                        format!("[ I ]   {kind}   (U 切换动作)")
                    } else {
                        format!("[ I ]   {kind}   (U Cycle)")
                    };
                }
                ""
            } else {
                ""
            }
        }
    };
    msg.to_owned()
}

use bevy::ecs::system::SystemParam;

#[derive(SystemParam)]
pub struct HudState<'w> {
    lang: Res<'w, Language>,
    view: Res<'w, View>,
    climate: Res<'w, Climate>,
    daylight: Res<'w, crate::sky::Daylight>,
    town: Res<'w, Town>,
    windows: Res<'w, crate::casement::Windows>,
    atlas: Res<'w, crate::atlas::Atlas>,
    mix: Res<'w, crate::audio::Mix>,
    storm: Res<'w, crate::lightning::Storm>,
    font: Res<'w, MapFont>,
    interaction: Option<Res<'w, crate::interaction::InteractionState>>,
    mount_catalog: Option<Res<'w, crate::character::MountCatalog>>,
    network: Option<ResMut<'w, crate::network::NetworkState>>,
}

fn spawn_network_overlay(
    commands: &mut Commands,
    font: &Handle<Font>,
    cn: bool,
    net: &crate::network::NetworkState,
    interaction: Option<&crate::interaction::InteractionState>,
) {
    let gold = Color::srgb(1., 0.843, 0.524);
    let paper = Color::srgb(0.952, 0.934, 0.862);
    let status_text = match &net.status {
        crate::network::ConnectionStatus::Offline => {
            if cn {
                "离线（单机）".into()
            } else {
                "Offline (Solo)".into()
            }
        }
        crate::network::ConnectionStatus::Connecting => {
            if cn {
                "连接中…".into()
            } else {
                "Connecting…".into()
            }
        }
        crate::network::ConnectionStatus::Online => {
            if cn {
                format!("已连接 · RTT {} ms", net.rtt_ms.unwrap_or(0))
            } else {
                format!("Online · RTT {} ms", net.rtt_ms.unwrap_or(0))
            }
        }
        crate::network::ConnectionStatus::Error(err) => format!("Error: {err}"),
    };
    let role_str = interaction
        .map(|i| role_label(i.local_role, cn))
        .unwrap_or("Knight");
    let partner_str = if net.remote.present {
        if cn {
            "已加入"
        } else {
            "Connected"
        }
    } else if cn {
        "等待同伴"
    } else {
        "Waiting for partner"
    };
    let btn_label = if net.is_active_or_connecting() {
        if cn {
            "断开连接  (F3)"
        } else {
            "Disconnect  (F3)"
        }
    } else if cn {
        "连接服务器  (F3)"
    } else {
        "Connect  (F3)"
    };

    commands
        .spawn((
            NetworkOverlay,
            GlobalZIndex(260),
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(74.),
                right: Val::Px(24.),
                width: Val::Px(336.),
                flex_direction: FlexDirection::Column,
                row_gap: Val::Px(8.),
                padding: UiRect::all(Val::Px(16.)),
                border: UiRect::all(Val::Px(1.)),
                ..default()
            },
            BackgroundColor(Color::srgba(0.031, 0.063, 0.083, 0.95)),
            BorderColor(Color::srgba(0.954, 0.77, 0.43, 0.8)),
            BorderRadius::all(Val::Px(6.)),
        ))
        .with_children(|p| {
            p.spawn((
                Text::new(if cn {
                    "联机状态   (F2 关闭)"
                } else {
                    "Multiplayer   (F2 Close)"
                }),
                TextFont {
                    font: font.clone(),
                    font_size: 17.,
                    ..default()
                },
                TextColor(gold),
            ));
            for line in [
                format!("{}: {}", if cn { "状态" } else { "Status" }, status_text),
                format!(
                    "{}: {}",
                    if cn { "地址" } else { "Server" },
                    net.target_addr
                ),
                format!("{}: {}", if cn { "角色" } else { "Role" }, role_str),
                format!("{}: {}", if cn { "同伴" } else { "Partner" }, partner_str),
            ] {
                p.spawn((
                    Text::new(line),
                    TextFont {
                        font: font.clone(),
                        font_size: 14.,
                        ..default()
                    },
                    TextColor(paper),
                ));
            }
            p.spawn((
                Button,
                NetworkToggleButton,
                Node {
                    margin: UiRect::top(Val::Px(6.)),
                    padding: UiRect::axes(Val::Px(12.), Val::Px(8.)),
                    justify_content: JustifyContent::Center,
                    align_items: AlignItems::Center,
                    border: UiRect::all(Val::Px(1.)),
                    ..default()
                },
                BackgroundColor(Color::srgba(0.94, 0.77, 0.48, 0.16)),
                BorderColor(gold),
                BorderRadius::all(Val::Px(4.)),
            ))
            .with_child((
                Text::new(btn_label),
                TextFont {
                    font: font.clone(),
                    font_size: 14.,
                    ..default()
                },
                TextColor(gold),
            ));
        });
}

#[allow(clippy::too_many_arguments)]
pub fn refresh(
    mut commands: Commands,
    mut hud: HudState,
    keys: Res<ButtonInput<KeyCode>>,
    time: Res<Time>,
    window: Single<&Window>,
    pages: Query<Entity, With<ControlsPage>>,
    net_overlays: Query<Entity, With<NetworkOverlay>>,
    mut net_buttons: Query<&Interaction, (Changed<Interaction>, With<NetworkToggleButton>)>,
    mut state: Local<HelpState>,
    mut texts: Query<(&Panel, &mut Text, &Parent)>,
    mut panels: Query<&mut Visibility>,
) {
    use KeyCode::*;
    let cn = hud.lang.0;
    let view = &hud.view;
    let climate = &hud.climate;
    let daylight = &hud.daylight;
    let town = &hud.town;
    let atlas = &hud.atlas;
    let mix = &hud.mix;
    let storm = &hud.storm;
    let font = &hud.font;
    let tr = |zh: &'static str, en: &'static str| if cn { zh } else { en };
    let size = Vec2::new(window.width(), window.height());
    if keys.just_pressed(F1) && !atlas.open {
        state.open = !state.open;
    }
    if atlas.open || view.hidden || keys.just_pressed(Escape) {
        state.open = false;
    }
    let redraw = state.size != size;
    state.size = size;
    if !state.open || redraw {
        for id in &pages {
            commands.entity(id).despawn_recursive();
        }
    }
    if state.open && (pages.is_empty() || redraw) {
        guide(&mut commands, &font.0, cn, size);
    }

    if let Some(net) = hud.network.as_deref_mut() {
        for btn_inter in &mut net_buttons {
            if *btn_inter == Interaction::Pressed {
                if net.is_active_or_connecting() {
                    net.disconnect();
                } else {
                    let addr = net.target_addr.clone();
                    net.connect(addr);
                }
            }
        }
        for id in &net_overlays {
            commands.entity(id).despawn_recursive();
        }
        if net.overlay_open && !view.hidden && !atlas.open {
            spawn_network_overlay(&mut commands, &font.0, cn, net, hud.interaction.as_deref());
        }
    }

    let dt = time.delta_secs();
    state.audio_toast = (state.audio_toast - dt).max(0.);
    state.time_toast = (state.time_toast - dt).max(0.);
    if !atlas.open && keys.any_just_pressed([KeyN, BracketLeft, BracketRight, KeyL]) {
        state.audio_toast = 1.8;
    }
    if !atlas.open && keys.any_just_pressed([KeyO, KeyP, F5, F6, F7, F8]) {
        state.time_toast = 2.0;
    }
    for (kind, mut text, parent) in &mut texts {
        let Ok(mut visible) = panels.get_mut(parent.get()) else {
            continue;
        };
        let string = match kind {
            Panel::Location => {
                let mode = if climate.auto {
                    tr("自动", "Auto")
                } else {
                    tr("手动", "Manual")
                };
                let muted = if mix.muted {
                    tr("   ·   静音", "   ·   Muted")
                } else {
                    ""
                };
                let cruise = if view.auto_walk && !view.aerial {
                    tr("   ·   巡行中", "   ·   Auto-walk")
                } else {
                    ""
                };
                let role_badge = if let Some(inter) = hud.interaction.as_deref() {
                    let role = role_label(inter.local_role, cn);
                    let net_badge = match hud.network.as_deref().map(|n| &n.status) {
                        Some(crate::network::ConnectionStatus::Online) => {
                            let rtt = hud
                                .network
                                .as_deref()
                                .and_then(|n| n.rtt_ms)
                                .map(|ms| format!(" {ms}ms"))
                                .unwrap_or_default();
                            if cn {
                                format!("联机·{role}{rtt}")
                            } else {
                                format!("Online·{role}{rtt}")
                            }
                        }
                        Some(crate::network::ConnectionStatus::Connecting) => {
                            if cn {
                                format!("连接中·{role}")
                            } else {
                                format!("Connecting·{role}")
                            }
                        }
                        _ => {
                            let comp = match (inter.companion_mode, cn) {
                                (crate::interaction::CompanionMode::Follow, true) => "跟随",
                                (crate::interaction::CompanionMode::Follow, false) => "Follow",
                                (crate::interaction::CompanionMode::Stay, true) => "待命",
                                (crate::interaction::CompanionMode::Stay, false) => "Stay",
                            };
                            if cn {
                                format!("单机·{role}·同伴{comp}")
                            } else {
                                format!("Solo·{role}·{comp}")
                            }
                        }
                    };
                    format!("   ·   {net_badge}")
                } else {
                    String::new()
                };
                format!(
                    "{}   /   {} {}   ·   {} · {}{}{}{}",
                    district(view, cn),
                    daylight.title(cn),
                    daylight.clock_label(),
                    climate.title(cn),
                    mode,
                    cruise,
                    muted,
                    role_badge
                )
            }
            Panel::Compass => compass_label(view, cn),
            Panel::Help if view.aerial && size.x < 780. => {
                tr("Shift + 单击到达    Enter 步行    M 地图", "Shift + Click Travel    Enter Walk    M Map").into()
            }
            Panel::Help if size.x < 780. => {
                tr("M 地图    O 时段    F1 操作指南", "M Map    O Time    F1 Controls").into()
            }
            Panel::Help if view.aerial && !hud.network.as_deref().is_some_and(|net| net.is_active_or_connecting()) => tr(
                "拖动旋转   滚轮缩放    Shift + 单击到达    Enter 步行    E 开关全城窗户    M 地图    F1 指南",
                "Drag orbit   Scroll zoom   Shift + Click Travel   Enter Walk   E All windows   M Map   F1 Help",
            )
            .into(),
            Panel::Help if view.aerial => tr(
                "拖动旋转   滚轮缩放    Shift + 单击到达    Enter 步行    M 地图    O 昼夜    F1 指南",
                "Drag orbit   Scroll zoom   Shift + Click Travel   Enter Walk   M Map   O Time   F1 Help",
            )
            .into(),
            Panel::Help => {
                let perspective = if view.third {
                    tr("第一人称", "First person")
                } else {
                    tr("第三人称", "Third person")
                };
                if cn {
                    format!("WASD 移动    Shift 跑步    I/U 互动    Z 换人    Y 同伴    F2 联机    V {perspective}    M 地图    F1 指南")
                } else {
                    format!("WASD Move    Shift Run    I/U Interact    Z Switch    Y Companion    F2 Net    V {perspective}    M Map    F1 Controls")
                }
            }
            Panel::Action if state.time_toast > 0. => {
                let flow = if daylight.cycle {
                    tr("时间流逝中", "Time running")
                } else {
                    tr("时间已暂停", "Time paused")
                };
                format!(
                    "{}  {}   ·   {}",
                    daylight.title(cn),
                    daylight.clock_label(),
                    flow
                )
            }
            Panel::Action if state.audio_toast > 0. => {
                let audio = if mix.muted {
                    tr("已静音", "Muted").to_owned()
                } else {
                    format!("{} {:.0}%", tr("音量", "Volume"), mix.volume * 100.)
                };
                let flashes = if storm.enabled {
                    tr("闪电已开启", "Flashes on")
                } else {
                    tr("闪电已关闭", "Flashes off")
                };
                format!("{audio}   ·   {flashes}")
            }
            Panel::Action => action_hint(
                view,
                town,
                &hud.windows,
                hud.interaction.as_deref(),
                hud.mount_catalog.as_deref(),
                cn,
            ),
        };
        let want = if view.hidden || atlas.open || string.is_empty() || state.open {
            Visibility::Hidden
        } else {
            Visibility::Visible
        };
        if *visible != want {
            *visible = want;
        }
        if text.0 != string {
            text.0 = string;
        }
    }
}
