#!/usr/bin/env bash
# Lädt die Exporte aus builds/<plattform>/ per butler auf itch.io hoch.
# Aufruf: tools/itch_release.sh [version]
# API-Key: BUTLER_API_KEY oder ~/.config/itch/butler_creds (niemals ins Repo!)

set -euo pipefail

ROOT="${ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
BUTLER="${BUTLER:-$HOME/tools/butler/butler}"
TARGET="${ITCH_TARGET:-armanneysi/morilla-rumble}"
V="${1:-$(git -C "$ROOT" log -1 --format=%s | grep -oP 'Release \K[0-9.]+' || echo dev)}"
B="$ROOT/builds"

if [[ ! -x "$BUTLER" ]]; then
    echo "ERROR: butler nicht gefunden: $BUTLER"
    exit 1
fi

push() {
    local src="$1" channel="$2"
    if [[ -e "$src" ]]; then
        echo "==> $channel ($src)"
        "$BUTLER" push "$src" "$TARGET:$channel" --userversion "$V" --if-changed
    else
        echo "SKIP: $src fehlt"
    fi
}

push "$B/linux/MorillaRumble.x86_64" linux
push "$B/linux-arm64/MorillaRumble.arm64" linux-arm64
push "$B/windows/MorillaRumble.exe" windows
push "$B/windows-arm64/MorillaRumble.exe" windows-arm64
push "$B/macos/MorillaRumble.zip" osx
push "$B/web" html5
push "$B/android/MorillaRumble.apk" android

"$BUTLER" status "$TARGET"
