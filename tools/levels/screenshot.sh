#!/bin/bash
# Opens a level in the game's level editor and takes a picture of the window (macOS, the terminal needs the
# Screen Recording permission). Runs in an app folder of its own: the player's settings and levels stay as they are.
# Usage: screenshot.sh <level.json> <out.png> [seconds to wait, 25]
# The game: build-cmake/BM64Recompiled.app, or BM64_APP=<path of the .app>.
set -e
root=$(cd "$(dirname "$0")/../.." && pwd)
app=${BM64_APP:-$root/build-cmake/BM64Recompiled.app}
own="$HOME/Library/Application Support/BM64Recompiled"
file=$(basename "$1")
work=$(mktemp -d)
mkdir -p "$work/levels"
cp "$own/bm64_us.z64" "$work/"
cp "$own"/{general,graphics,controls,sound}.json "$work/" 2>/dev/null || true
cp "$1" "$work/levels/$file"
cd "$work"
APP_FOLDER_PATH="$work" BM64_RESTART=1 BM64_LEVEL_EDIT="$file" "$app/Contents/MacOS/BM64Recompiled" > "$work/log.txt" 2>&1 &
pid=$!
trap 'kill -9 $pid 2>/dev/null; rm -rf "$work"' EXIT   # it does not quit on a plain kill
cd - > /dev/null
sleep "${3:-25}"
grep "LEVEL" "$work/log.txt" || echo "no LEVEL line in the log: the level was not loaded (yet)"
# The game has more than one window: the biggest is the picture.
window=$(swift -e '
import CoreGraphics
let pid = Int(CommandLine.arguments.last!)!
var best = (0.0, 0)
for w in CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as! [[String: Any]] where w["kCGWindowOwnerPID"] as! Int == pid {
    let b = w["kCGWindowBounds"] as! [String: Any]
    best = max(best, ((b["Width"] as! Double) * (b["Height"] as! Double), w["kCGWindowNumber"] as! Int), by: { $0.0 < $1.0 })
}
print(best.1)
func max(_ a: (Double, Int), _ b: (Double, Int), by less: ((Double, Int), (Double, Int)) -> Bool) -> (Double, Int) { less(a, b) ? b : a }
' $pid)
screencapture -x -o -l"$window" "$2"
