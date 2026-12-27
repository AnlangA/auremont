//! Shared multiplayer wire protocol and bounded NDJSON codec for Auremont.
//!
//! Kept intentionally pure-Rust (`serde` + `serde_json` only) so the headless
//! Linux server and cross-platform clients (macOS, Windows, Linux) share the
//! exact same protocol definitions without pulling in engine or OS crates.

use serde::{de::DeserializeOwned, Deserialize, Serialize};
use std::{
    error::Error,
    fmt,
    io::{self, BufRead, Write},
    str::FromStr,
};

/// Current multiplayer wire protocol version.
pub const PROTOCOL_VERSION: u32 = 3;

/// Maximum serialized NDJSON line length in bytes, including trailing `\n`.
pub const MAX_LINE_BYTES: usize = 16 * 1024;

/// Stable indices into the fleet shared by both clients.
pub const BOAT_COUNT: usize = 29;

/// Playable character role in a two-player Auremont session.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, Deserialize)]
pub enum CharacterRole {
    Knight,
    Princess,
}

impl CharacterRole {
    /// Returns the complementary partner role.
    #[must_use]
    pub const fn other(self) -> Self {
        match self {
            Self::Knight => Self::Princess,
            Self::Princess => Self::Knight,
        }
    }

    /// Lowercase canonical role identifier (`"knight"` or `"princess"`).
    #[must_use]
    pub const fn as_str(self) -> &'static str {
        match self {
            Self::Knight => "knight",
            Self::Princess => "princess",
        }
    }
}

impl fmt::Display for CharacterRole {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// Error returned when parsing a [`CharacterRole`] from text.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ParseRoleError {
    input: String,
}

impl fmt::Display for ParseRoleError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "unknown character role {:?} (expected 'knight' or 'princess')",
            self.input
        )
    }
}

impl Error for ParseRoleError {}

impl FromStr for CharacterRole {
    type Err = ParseRoleError;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s.trim().to_ascii_lowercase().as_str() {
            "knight" => Ok(Self::Knight),
            "princess" => Ok(Self::Princess),
            _ => Err(ParseRoleError {
                input: s.to_owned(),
            }),
        }
    }
}

/// Replicated locomotion/action state for a player avatar.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum NetAction {
    #[default]
    Idle,
    Walk,
    Run,
    Jump,
    Fall,
    Roll,
    Climb,
    Mantle,
    Swim,
    Mount,
    Row(u8),
}

impl NetAction {
    #[must_use]
    pub const fn boat(self) -> Option<usize> {
        match self {
            Self::Row(id) => Some(id as usize),
            _ => None,
        }
    }

    /// Returns true when the character is stably grounded and unmounted.
    #[must_use]
    pub const fn is_grounded(self) -> bool {
        matches!(self, Self::Idle | Self::Walk | Self::Run)
    }
}

/// Knight <-> Princess duo interaction kinds.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum InteractionKind {
    Greet,
    Gift,
    Dance,
    Protect,
    HighFive,
    Cheer,
}

impl InteractionKind {
    /// All interaction kinds in cycle order.
    pub const ALL: [Self; 6] = [
        Self::Greet,
        Self::Gift,
        Self::Dance,
        Self::Protect,
        Self::HighFive,
        Self::Cheer,
    ];

    /// Authoritative duration of the interaction in seconds.
    #[must_use]
    pub const fn duration_secs(self) -> f32 {
        match self {
            Self::Greet => 2.4,
            Self::Gift => 2.6,
            Self::Dance => 3.2,
            Self::Protect => 2.4,
            Self::HighFive => 2.0,
            Self::Cheer => 2.5,
        }
    }

    /// Returns the next interaction kind in cycle order.
    #[must_use]
    pub const fn next(self) -> Self {
        match self {
            Self::Greet => Self::Gift,
            Self::Gift => Self::Dance,
            Self::Dance => Self::Protect,
            Self::Protect => Self::HighFive,
            Self::HighFive => Self::Cheer,
            Self::Cheer => Self::Greet,
        }
    }
}

/// Reason an interaction ended.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, Serialize, Deserialize)]
pub enum InteractionEndReason {
    Completed,
    Cancelled,
    TimedOut,
    Disconnected,
    OutOfRange,
}

/// Authoritative snapshot state of one connected player.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct PlayerState {
    pub client_id: u32,
    pub role: CharacterRole,
    pub name: String,
    pub pos: [f32; 2],
    pub feet: f32,
    pub facing: f32,
    pub speed: f32,
    pub phase: f32,
    pub action: NetAction,
    pub mounted: bool,
    #[serde(default)]
    pub horse_pos: [f32; 2],
    #[serde(default)]
    pub horse_heading: f32,
}

/// Occupied boats use their rower's live pose. Parked boats retain this last pose.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct ParkedBoat {
    pub index: u8,
    pub pos: [f32; 2],
    pub facing: f32,
}

/// Pack the town's windows into words to keep a fully open town within one Welcome frame.
#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
pub struct WindowMask(Vec<u32>);

impl WindowMask {
    #[must_use]
    pub fn is_open(&self, index: usize) -> bool {
        self.0
            .get(index / 32)
            .is_some_and(|word| word & (1 << (index % 32)) != 0)
    }

    pub fn toggle(&mut self, index: u16) -> bool {
        let index = usize::from(index);
        let word = index / 32;
        if word >= self.0.len() {
            self.0.resize(word + 1, 0);
        }
        self.0[word] ^= 1 << (index % 32);
        self.is_open(index)
    }
}

/// Replicated state of an active Knight <-> Princess duo interaction.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct ActiveInteraction {
    pub seq: u32,
    pub initiator: CharacterRole,
    pub target: CharacterRole,
    pub kind: InteractionKind,
    pub elapsed_secs: f32,
    pub duration_secs: f32,
    pub anchor_pos: [f32; 2],
    pub anchor_yaw: f32,
}

/// Messages sent from client to server.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ClientMsg {
    Hello {
        protocol_version: u32,
        client_name: String,
        preferred_role: Option<CharacterRole>,
    },
    PoseUpdate {
        seq: u32,
        pos: [f32; 2],
        feet: f32,
        facing: f32,
        speed: f32,
        phase: f32,
        action: NetAction,
        mounted: bool,
        #[serde(default)]
        horse_pos: [f32; 2],
        #[serde(default)]
        horse_heading: f32,
    },
    DoorToggle {
        door_index: u16,
    },
    WindowToggle {
        window_index: u16,
    },
    InteractionRequest {
        seq: u32,
        kind: InteractionKind,
    },
    InteractionAccept {
        seq: u32,
    },
    InteractionCancel {
        seq: u32,
    },
    RoleSwitchRequest {
        target_role: CharacterRole,
    },
    Ping {
        nonce: u64,
    },
}

/// Messages sent from server to client.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "type")]
pub enum ServerMsg {
    Welcome {
        protocol_version: u32,
        client_id: u32,
        assigned_role: CharacterRole,
        initial_pos: [f32; 2],
        open_doors: Vec<u16>,
        open_windows: WindowMask,
        parked_boats: Vec<ParkedBoat>,
        players: Vec<PlayerState>,
        active_interaction: Option<ActiveInteraction>,
    },
    HelloReject {
        reason: String,
    },
    Snapshot {
        server_tick: u64,
        players: Vec<PlayerState>,
        active_interaction: Option<ActiveInteraction>,
    },
    DoorState {
        door_index: u16,
        open: bool,
    },
    WindowState {
        window_index: u16,
        open: bool,
    },
    BoatParked {
        boat: ParkedBoat,
    },
    InteractionProposed {
        seq: u32,
        initiator: CharacterRole,
        kind: InteractionKind,
    },
    InteractionStarted {
        seq: u32,
        initiator: CharacterRole,
        target: CharacterRole,
        kind: InteractionKind,
        duration_secs: f32,
        anchor_pos: [f32; 2],
        anchor_yaw: f32,
    },
    InteractionEnded {
        seq: u32,
        reason: InteractionEndReason,
    },
    RoleAssigned {
        client_id: u32,
        role: CharacterRole,
    },
    Pong {
        nonce: u64,
    },
}

/// Errors produced by NDJSON framing and serialization.
#[derive(Debug)]
pub enum ProtoError {
    Io(io::Error),
    Json(serde_json::Error),
    LineTooLarge { size: usize, max: usize },
    EmptyLine,
    UnexpectedEof,
}

impl fmt::Display for ProtoError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Io(err) => write!(f, "protocol i/o error: {err}"),
            Self::Json(err) => write!(f, "invalid protocol json: {err}"),
            Self::LineTooLarge { size, max } => {
                write!(f, "protocol line exceeds {max} bytes ({size} bytes)")
            }
            Self::EmptyLine => f.write_str("empty protocol line"),
            Self::UnexpectedEof => f.write_str("unexpected eof before newline terminator"),
        }
    }
}

impl Error for ProtoError {
    fn source(&self) -> Option<&(dyn Error + 'static)> {
        match self {
            Self::Io(err) => Some(err),
            Self::Json(err) => Some(err),
            Self::LineTooLarge { .. } | Self::EmptyLine | Self::UnexpectedEof => None,
        }
    }
}

impl From<io::Error> for ProtoError {
    fn from(err: io::Error) -> Self {
        Self::Io(err)
    }
}

impl From<serde_json::Error> for ProtoError {
    fn from(err: serde_json::Error) -> Self {
        Self::Json(err)
    }
}

/// Serializes `msg` as a single NDJSON line ending with `\n` and validates [`MAX_LINE_BYTES`].
///
/// # Errors
///
/// Returns [`ProtoError::Json`] if serialization fails or [`ProtoError::LineTooLarge`]
/// if the framed line exceeds [`MAX_LINE_BYTES`].
pub fn encode_line<T: Serialize>(msg: &T) -> Result<Vec<u8>, ProtoError> {
    let mut out = serde_json::to_vec(msg)?;
    out.push(b'\n');
    if out.len() > MAX_LINE_BYTES {
        return Err(ProtoError::LineTooLarge {
            size: out.len(),
            max: MAX_LINE_BYTES,
        });
    }
    Ok(out)
}

/// Writes a framed NDJSON line for `msg` to `writer` and flushes it.
///
/// # Errors
///
/// Returns serialization, framing-size, or underlying [`io::Error`] failures.
pub fn write_line<W: Write, T: Serialize>(writer: &mut W, msg: &T) -> Result<(), ProtoError> {
    let frame = encode_line(msg)?;
    writer.write_all(&frame)?;
    writer.flush()?;
    Ok(())
}

/// Decodes a single NDJSON line (with optional trailing `\r\n` or `\n`).
///
/// # Errors
///
/// Rejects oversize lines (`> MAX_LINE_BYTES`), empty lines, and malformed JSON.
pub fn decode_line<T: DeserializeOwned>(line: &[u8]) -> Result<T, ProtoError> {
    if line.len() > MAX_LINE_BYTES {
        return Err(ProtoError::LineTooLarge {
            size: line.len(),
            max: MAX_LINE_BYTES,
        });
    }
    let trimmed = trim_line_end(line);
    if trimmed.is_empty() || trimmed.iter().all(u8::is_ascii_whitespace) {
        return Err(ProtoError::EmptyLine);
    }
    Ok(serde_json::from_slice(trimmed)?)
}

/// Reads a single newline-delimited frame from `reader` into `buf` without
/// allowing unbounded memory growth beyond [`MAX_LINE_BYTES`].
///
/// Returns `Ok(None)` on clean EOF at a frame boundary.
///
/// # Errors
///
/// Returns [`ProtoError::LineTooLarge`] if a frame exceeds [`MAX_LINE_BYTES`],
/// [`ProtoError::UnexpectedEof`] if EOF occurs mid-frame without `\n`, or
/// [`ProtoError::Io`] on underlying read errors.
pub fn read_line_bounded<R: BufRead>(
    reader: &mut R,
    buf: &mut Vec<u8>,
) -> Result<Option<usize>, ProtoError> {
    buf.clear();
    loop {
        let available = reader.fill_buf()?;
        if available.is_empty() {
            if buf.is_empty() {
                return Ok(None);
            }
            return Err(ProtoError::UnexpectedEof);
        }
        if let Some(pos) = available.iter().position(|&b| b == b'\n') {
            let take = pos + 1;
            if buf.len() + take > MAX_LINE_BYTES {
                return Err(ProtoError::LineTooLarge {
                    size: buf.len() + take,
                    max: MAX_LINE_BYTES,
                });
            }
            buf.extend_from_slice(&available[..take]);
            reader.consume(take);
            return Ok(Some(buf.len()));
        }
        if buf.len() + available.len() > MAX_LINE_BYTES {
            return Err(ProtoError::LineTooLarge {
                size: buf.len() + available.len(),
                max: MAX_LINE_BYTES,
            });
        }
        let len = available.len();
        buf.extend_from_slice(available);
        reader.consume(len);
    }
}

/// Reads and decodes one message from `reader` using `buf` as scratch storage.
///
/// Returns `Ok(None)` on clean EOF at a frame boundary.
///
/// # Errors
///
/// Returns framing, size-cap, I/O, or JSON decoding errors.
pub fn read_msg_bounded<R: BufRead, T: DeserializeOwned>(
    reader: &mut R,
    buf: &mut Vec<u8>,
) -> Result<Option<T>, ProtoError> {
    match read_line_bounded(reader, buf)? {
        Some(_) => decode_line(buf).map(Some),
        None => Ok(None),
    }
}

fn trim_line_end(mut bytes: &[u8]) -> &[u8] {
    if let Some(stripped) = bytes.strip_suffix(b"\n") {
        bytes = stripped;
    }
    if let Some(stripped) = bytes.strip_suffix(b"\r") {
        bytes = stripped;
    }
    bytes
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::Cursor;

    #[test]
    fn role_and_interaction_helpers() {
        assert_eq!(CharacterRole::Knight.other(), CharacterRole::Princess);
        assert_eq!(CharacterRole::Princess.other(), CharacterRole::Knight);
        assert_eq!("KNIGHT".parse::<CharacterRole>(), Ok(CharacterRole::Knight));
        assert_eq!(
            "princess".parse::<CharacterRole>(),
            Ok(CharacterRole::Princess)
        );
        assert!("dragon".parse::<CharacterRole>().is_err());

        assert!(NetAction::Idle.is_grounded());
        assert!(NetAction::Walk.is_grounded());
        assert!(NetAction::Run.is_grounded());
        assert!(!NetAction::Jump.is_grounded());
        assert!(!NetAction::Swim.is_grounded());
        assert!(!NetAction::Mount.is_grounded());
        assert!(!NetAction::Row(0).is_grounded());

        assert_eq!(InteractionKind::Greet.duration_secs(), 2.4);
        assert_eq!(InteractionKind::Gift.duration_secs(), 2.6);
        assert_eq!(InteractionKind::Dance.duration_secs(), 3.2);
        assert_eq!(InteractionKind::Protect.duration_secs(), 2.4);
    }

    #[test]
    fn client_messages_roundtrip_all_variants() {
        let samples = vec![
            ClientMsg::Hello {
                protocol_version: PROTOCOL_VERSION,
                client_name: "mac-client".into(),
                preferred_role: Some(CharacterRole::Princess),
            },
            ClientMsg::PoseUpdate {
                seq: 42,
                pos: [1.5, -60.0],
                feet: 0.25,
                facing: 1.57,
                speed: 3.1,
                phase: 0.75,
                action: NetAction::Run,
                mounted: false,
                horse_pos: [2.5375, -61.25],
                horse_heading: -0.45,
            },
            ClientMsg::DoorToggle { door_index: 12 },
            ClientMsg::WindowToggle { window_index: 900 },
            ClientMsg::InteractionRequest {
                seq: 7,
                kind: InteractionKind::Gift,
            },
            ClientMsg::InteractionAccept { seq: 7 },
            ClientMsg::InteractionCancel { seq: 7 },
            ClientMsg::RoleSwitchRequest {
                target_role: CharacterRole::Knight,
            },
            ClientMsg::Ping { nonce: 999_999 },
        ];

        for msg in samples {
            let line = encode_line(&msg).expect("encode client msg");
            assert!(line.ends_with(b"\n"));
            let decoded: ClientMsg = decode_line(&line).expect("decode client msg");
            assert_eq!(decoded, msg);
        }
    }

    #[test]
    fn server_messages_roundtrip_all_variants() {
        let player = PlayerState {
            client_id: 1,
            role: CharacterRole::Knight,
            name: "Sir Auremont".into(),
            pos: [0.0, -60.0],
            feet: 0.0,
            facing: 0.0,
            speed: 0.0,
            phase: 0.0,
            action: NetAction::Idle,
            mounted: false,
            horse_pos: [2.5375, -61.25],
            horse_heading: 0.35,
        };
        let active = ActiveInteraction {
            seq: 3,
            initiator: CharacterRole::Knight,
            target: CharacterRole::Princess,
            kind: InteractionKind::Dance,
            elapsed_secs: 0.5,
            duration_secs: 3.2,
            anchor_pos: [1.1, -60.0],
            anchor_yaw: 0.2,
        };
        let samples = vec![
            ServerMsg::Welcome {
                protocol_version: PROTOCOL_VERSION,
                client_id: 1,
                assigned_role: CharacterRole::Knight,
                initial_pos: [0.0, -60.0],
                open_doors: vec![4, 19],
                open_windows: WindowMask::default(),
                parked_boats: Vec::new(),
                players: vec![player.clone()],
                active_interaction: Some(active.clone()),
            },
            ServerMsg::HelloReject {
                reason: "room_full".into(),
            },
            ServerMsg::Snapshot {
                server_tick: 120,
                players: vec![player],
                active_interaction: Some(active),
            },
            ServerMsg::DoorState {
                door_index: 4,
                open: true,
            },
            ServerMsg::WindowState {
                window_index: 900,
                open: true,
            },
            ServerMsg::BoatParked {
                boat: ParkedBoat {
                    index: 1,
                    pos: [70.0, -55.0],
                    facing: 1.2,
                },
            },
            ServerMsg::InteractionProposed {
                seq: 3,
                initiator: CharacterRole::Knight,
                kind: InteractionKind::Greet,
            },
            ServerMsg::InteractionStarted {
                seq: 3,
                initiator: CharacterRole::Knight,
                target: CharacterRole::Princess,
                kind: InteractionKind::Dance,
                duration_secs: 3.2,
                anchor_pos: [1.1, -60.0],
                anchor_yaw: 0.2,
            },
            ServerMsg::InteractionEnded {
                seq: 3,
                reason: InteractionEndReason::OutOfRange,
            },
            ServerMsg::RoleAssigned {
                client_id: 2,
                role: CharacterRole::Princess,
            },
            ServerMsg::Pong { nonce: 12345 },
        ];

        for msg in samples {
            let line = encode_line(&msg).expect("encode server msg");
            let decoded: ServerMsg = decode_line(&line).expect("decode server msg");
            assert_eq!(decoded, msg);
        }
    }

    #[test]
    fn ndjson_stream_framing_and_crlf() {
        let m1 = ClientMsg::Ping { nonce: 1 };
        let m2 = ClientMsg::DoorToggle { door_index: 5 };
        let mut wire = Vec::new();
        write_line(&mut wire, &m1).expect("write m1");
        let mut raw_m2 = encode_line(&m2).expect("encode m2");
        raw_m2.pop();
        raw_m2.extend_from_slice(b"\r\n");
        wire.extend_from_slice(&raw_m2);

        let mut cursor = Cursor::new(wire);
        let mut buf = Vec::new();
        assert_eq!(
            read_msg_bounded::<_, ClientMsg>(&mut cursor, &mut buf).expect("read m1"),
            Some(m1)
        );
        assert_eq!(
            read_msg_bounded::<_, ClientMsg>(&mut cursor, &mut buf).expect("read m2"),
            Some(m2)
        );
        assert_eq!(
            read_msg_bounded::<_, ClientMsg>(&mut cursor, &mut buf).expect("eof"),
            None
        );
    }

    #[test]
    fn rejects_oversize_lines_on_encode_decode_and_stream() {
        let oversized = ClientMsg::Hello {
            protocol_version: PROTOCOL_VERSION,
            client_name: "a".repeat(MAX_LINE_BYTES),
            preferred_role: None,
        };
        assert!(matches!(
            encode_line(&oversized),
            Err(ProtoError::LineTooLarge { .. })
        ));

        let mut too_long = vec![b'x'; MAX_LINE_BYTES + 1];
        too_long.push(b'\n');
        assert!(matches!(
            decode_line::<ClientMsg>(&too_long),
            Err(ProtoError::LineTooLarge { .. })
        ));

        let mut cursor = Cursor::new(too_long);
        let mut buf = Vec::new();
        assert!(matches!(
            read_line_bounded(&mut cursor, &mut buf),
            Err(ProtoError::LineTooLarge { .. })
        ));
    }

    #[test]
    fn rejects_malformed_json_empty_and_unterminated_eof() {
        assert!(matches!(
            decode_line::<ClientMsg>(b"{not-valid-json}\n"),
            Err(ProtoError::Json(_))
        ));
        assert!(matches!(
            decode_line::<ClientMsg>(b"   \r\n"),
            Err(ProtoError::EmptyLine)
        ));

        let mut cursor = Cursor::new(b"{\"type\":\"Ping\",\"nonce\":1}".to_vec());
        let mut buf = Vec::new();
        assert!(matches!(
            read_line_bounded(&mut cursor, &mut buf),
            Err(ProtoError::UnexpectedEof)
        ));
    }

    #[test]
    fn protocol_version_and_horse_field_serde_defaults() {
        assert_eq!(PROTOCOL_VERSION, 3);

        let pose_json = br#"{"type":"PoseUpdate","seq":5,"pos":[1.0,-58.0],"feet":0.0,"facing":0.5,"speed":1.8,"phase":0.2,"action":"Walk","mounted":false}"#;
        let pose: ClientMsg =
            decode_line(pose_json).expect("decode PoseUpdate without horse fields");
        assert_eq!(
            pose,
            ClientMsg::PoseUpdate {
                seq: 5,
                pos: [1.0, -58.0],
                feet: 0.0,
                facing: 0.5,
                speed: 1.8,
                phase: 0.2,
                action: NetAction::Walk,
                mounted: false,
                horse_pos: [0.0, 0.0],
                horse_heading: 0.0,
            }
        );

        let snap_json = br#"{"type":"Snapshot","server_tick":9,"players":[{"client_id":1,"role":"Princess","name":"Elara","pos":[-2.0,-60.0],"feet":0.0,"facing":0.0,"speed":0.0,"phase":0.0,"action":"Idle","mounted":false}],"active_interaction":null}"#;
        let snap: ServerMsg = decode_line(snap_json).expect("decode Snapshot without horse fields");
        let ServerMsg::Snapshot { players, .. } = snap else {
            panic!("expected Snapshot");
        };
        assert_eq!(players[0].horse_pos, [0.0, 0.0]);
        assert_eq!(players[0].horse_heading, 0.0);
    }
}
