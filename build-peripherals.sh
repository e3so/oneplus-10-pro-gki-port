#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 ]]; then
    echo "Usage: $0 KERNEL_PLATFORM STOCK_GKI_OUTPUT" >&2
    exit 2
fi
PORT_SOURCE_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
platform=$(cd -- "$1" && pwd)
PORT_BASELINE=$(cd -- "$2" && pwd)
expected=e0e7c434bc44681d775bec0dfefa8297e76c0d12
[[ "$(git -C "$platform/common" rev-parse HEAD)" == "$expected" ]] || {
    echo "Use the OnePlus common kernel commit documented in README.md." >&2
    exit 1
}
test -s "$PORT_BASELINE/common/.config"
test -s "$PORT_BASELINE/dist/vmlinux.symvers"
test -f "$platform/build.config.host"

if ! git -C "$platform/common" diff HEAD --quiet -- net/mac80211 net/wireless; then
    echo "Use OnePlus stock Wi-Fi sources." >&2
    exit 1
fi
if ! git -C "$platform/common" apply --reverse --check "$PORT_SOURCE_DIR/btusb-ub500.patch" 2>/dev/null; then
    echo "Apply btusb-ub500.patch before building, as documented." >&2
    exit 1
fi
output=$(mktemp -d "$(dirname -- "$PORT_BASELINE")/oneplus-port.XXXXXXXX")
mkdir "$output/common"
cp "$PORT_BASELINE/common/.config" "$output/common/.config"

PORT_ABI_RELATIVE_PATH=$(realpath --relative-to="$platform/common" "$PORT_SOURCE_DIR/abi_mt7612u")
fragment=$(realpath --relative-to="$platform" "$PORT_SOURCE_DIR/build.config.port")
export PORT_SOURCE_DIR PORT_BASELINE PORT_ABI_RELATIVE_PATH
cd "$platform"
printf 'Build output: %s\n' "$output"
BUILD_CONFIG=common/build.config.gki.aarch64 \
BUILD_CONFIG_FRAGMENTS="build.config.host $fragment" \
OUT_DIR="$output" SKIP_MRPROPER=1 LTO=full HERMETIC_TOOLCHAIN=0 \
bash build/build.sh "-j${JOBS:-8}"
