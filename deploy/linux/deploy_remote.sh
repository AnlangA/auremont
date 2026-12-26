#!/usr/bin/env bash
set -euo pipefail

# Deploys auremont-server to a remote Linux host using a user-supplied
# connect.sh wrapper and sudo key file inside AUREMONT_DEPLOY_DIR.
# Never prints, logs, or echoes the contents of the key file.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
DEPLOY_DIR="${AUREMONT_DEPLOY_DIR:-${AUREMONT_UBUNTU_DIR:-}}"
if [[ -z "${DEPLOY_DIR}" ]]; then
    echo "error: set AUREMONT_DEPLOY_DIR to the directory containing connect.sh and key" >&2
    exit 1
fi
CONNECT_SH="${DEPLOY_DIR}/connect.sh"
KEY_FILE="${DEPLOY_DIR}/key"
REMOTE_USER="${AUREMONT_REMOTE_USER:-auremont}"
PORT="${AUREMONT_PORT:-7878}"

if [[ ! -x "${CONNECT_SH}" ]]; then
    echo "error: connect script not found or not executable: ${CONNECT_SH}" >&2
    exit 1
fi
if [[ ! -r "${KEY_FILE}" ]]; then
    echo "error: key file not found or unreadable: ${KEY_FILE}" >&2
    exit 1
fi

echo "[deploy] Probing remote Linux host via connect.sh (6s timeout)..."
REMOTE_ARCH="$(
    python3 - "${CONNECT_SH}" <<'PY'
import subprocess, sys
connect_sh = sys.argv[1]
try:
    res = subprocess.run(
        [connect_sh, "uname -m"],
        capture_output=True,
        text=True,
        timeout=6,
        check=True,
    )
    print(res.stdout.strip())
except subprocess.TimeoutExpired:
    print("TIMEOUT", file=sys.stderr)
    sys.exit(124)
except subprocess.CalledProcessError as exc:
    if exc.stderr:
        sys.stderr.write(exc.stderr)
    sys.exit(exc.returncode or 1)
PY
)" || {
    echo "[deploy] Remote Linux host unreachable via ${CONNECT_SH}." >&2
    exit 2
}
echo "[deploy] Connected to remote host (arch: ${REMOTE_ARCH})"

STAGE_DIR="$(mktemp -d)"
cleanup() {
    rm -rf "${STAGE_DIR}"
}
trap cleanup EXIT

mkdir -p "${STAGE_DIR}/crates" "${STAGE_DIR}/assets"
cp "${REPO_ROOT}/assets/town.json" "${STAGE_DIR}/assets/town.json"
cp "${SCRIPT_DIR}/Cargo.server.toml" "${STAGE_DIR}/Cargo.toml"
cp -R "${REPO_ROOT}/crates/auremont_proto" "${STAGE_DIR}/crates/auremont_proto"
cp -R "${REPO_ROOT}/crates/auremont_server" "${STAGE_DIR}/crates/auremont_server"
cp "${SCRIPT_DIR}/auremont-server.service" "${STAGE_DIR}/auremont-server.service"
rm -rf "${STAGE_DIR}/crates/auremont_proto/target" "${STAGE_DIR}/crates/auremont_server/target"

REMOTE_HAS_CARGO="$("${CONNECT_SH}" 'command -v cargo >/dev/null 2>&1 && echo yes || echo no')"

if [[ "${REMOTE_HAS_CARGO}" == "yes" ]]; then
    echo "[deploy] Building auremont-server natively on remote Linux host..."
    "${CONNECT_SH}" "rm -rf /tmp/auremont-build && mkdir -p /tmp/auremont-build"
    tar -C "${STAGE_DIR}" -czf - . | "${CONNECT_SH}" "tar -C /tmp/auremont-build -xzf -"
    "${CONNECT_SH}" "cd /tmp/auremont-build && cargo build --release && cp target/release/auremont-server /tmp/auremont-server.new && chmod 0755 /tmp/auremont-server.new"
elif command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
    DOCKER_PLATFORM="linux/arm64"
    if [[ "${REMOTE_ARCH}" == "x86_64" || "${REMOTE_ARCH}" == "amd64" ]]; then
        DOCKER_PLATFORM="linux/amd64"
    fi
    echo "[deploy] Remote host lacks cargo; building ${DOCKER_PLATFORM} binary locally via Docker..."
    docker run --rm --platform "${DOCKER_PLATFORM}" \
        -v "${STAGE_DIR}:/src" -w /src rust:1-bookworm \
        cargo build --release
    cat "${STAGE_DIR}/target/release/auremont-server" | "${CONNECT_SH}" \
        "cat > /tmp/auremont-server.new && chmod 0755 /tmp/auremont-server.new"
else
    RUST_LLD_PATH=""
    HAS_MUSL_TARGET="no"
    if [[ "${REMOTE_ARCH}" == "x86_64" || "${REMOTE_ARCH}" == "amd64" ]] \
        && command -v cargo >/dev/null 2>&1 \
        && command -v rustc >/dev/null 2>&1 \
        && rustc +stable --version >/dev/null 2>&1; then
        STABLE_SYSROOT="$(rustc +stable --print sysroot 2>/dev/null || true)"
        if command -v rustup >/dev/null 2>&1 \
            && rustup +stable target list --installed 2>/dev/null | grep -qx 'x86_64-unknown-linux-musl'; then
            HAS_MUSL_TARGET="yes"
        elif [[ -n "${STABLE_SYSROOT}" && -d "${STABLE_SYSROOT}/lib/rustlib/x86_64-unknown-linux-musl" ]]; then
            HAS_MUSL_TARGET="yes"
        fi
        if command -v rust-lld >/dev/null 2>&1; then
            RUST_LLD_PATH="$(command -v rust-lld)"
        elif [[ -n "${STABLE_SYSROOT}" ]]; then
            for candidate in "${STABLE_SYSROOT}"/lib/rustlib/*/bin/rust-lld; do
                if [[ -x "${candidate}" ]]; then
                    RUST_LLD_PATH="${candidate}"
                    break
                fi
            done
        fi
    fi

    if [[ "${HAS_MUSL_TARGET}" == "yes" && -n "${RUST_LLD_PATH}" ]]; then
        echo "[deploy] Remote host lacks cargo and Docker is unavailable; cross-compiling x86_64-unknown-linux-musl binary locally with rust-lld..."
        (
            cd "${REPO_ROOT}"
            CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER="${RUST_LLD_PATH}" \
                cargo +stable build --release --target x86_64-unknown-linux-musl -p auremont-server --locked --offline
        )
        TARGET_DIR="${CARGO_TARGET_DIR:-${REPO_ROOT}/target}"
        if [[ "${TARGET_DIR}" != /* ]]; then
            TARGET_DIR="${REPO_ROOT}/${TARGET_DIR}"
        fi
        cat "${TARGET_DIR}/x86_64-unknown-linux-musl/release/auremont-server" | "${CONNECT_SH}" \
            "cat > /tmp/auremont-server.new && chmod 0755 /tmp/auremont-server.new"
    else
        echo "error: neither remote cargo nor local docker is available" >&2
        exit 1
    fi
fi

sed "s|^User=.*|User=${REMOTE_USER}|" "${SCRIPT_DIR}/auremont-server.service" \
    | "${CONNECT_SH}" "cat > /tmp/auremont-server.service.new"

"${CONNECT_SH}" "cat > /tmp/install_auremont.sh" <<REMOTE_INSTALL
#!/usr/bin/env bash
set -euo pipefail
mkdir -p /opt/auremont
systemctl stop auremont-server >/dev/null 2>&1 || true
install -m 0755 -o ${REMOTE_USER} -g ${REMOTE_USER} /tmp/auremont-server.new /opt/auremont/auremont-server
chown -R ${REMOTE_USER}:${REMOTE_USER} /opt/auremont
install -m 0644 /tmp/auremont-server.service.new /etc/systemd/system/auremont-server.service
rm -f /tmp/auremont-server.new /tmp/auremont-server.service.new
systemctl daemon-reload
systemctl enable auremont-server
systemctl restart auremont-server
if command -v ufw >/dev/null 2>&1 && ufw status | grep -q "Status: active"; then
    ufw allow "${PORT}/tcp" >/dev/null
fi
REMOTE_INSTALL

echo "[deploy] Installing binary and systemd service with sudo..."
cat "${KEY_FILE}" | "${CONNECT_SH}" "sudo -S -p '' bash /tmp/install_auremont.sh && rm -f /tmp/install_auremont.sh"

echo "[deploy] Verifying service status and listening socket..."
"${CONNECT_SH}" "systemctl is-active auremont-server && (ss -tlnp | grep ':${PORT} ' || ss -tln | grep ':${PORT} ')"
echo "[deploy] Deployment succeeded on port ${PORT}/tcp."
