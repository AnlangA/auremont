#!/bin/bash
# Build a relocatable, locally signed application for the current Mac.
set -eu
cd "$(dirname "$0")"

# Ensure both dual-mount assets exist and old test_swap is absent.
test -f assets/mounts/registry.json
test -f assets/mounts/warhorse/warhorse.glb
test -f assets/mounts/princess_horse/princess_horse.glb
test ! -e assets/characters/test_swap

cargo build --locked --release
bundle="Auremont.app/Contents"
rm -rf "$bundle/Resources/assets"
mkdir -p "$bundle/MacOS" "$bundle/Resources/assets"
cp target/release/auremont "$bundle/MacOS/Auremont"
for file in assets/auremont.glb assets/town.json assets/sky.wgsl assets/lake.wgsl assets/window_light.wgsl assets/sky.hdr assets/lake.bin; do
    cp -c "$file" "$bundle/Resources/assets/" || cp "$file" "$bundle/Resources/assets/"
done
mkdir -p "$bundle/Resources/assets/audio"
cp assets/audio/*.wav "$bundle/Resources/assets/audio/"
mkdir -p "$bundle/Resources/assets/characters" "$bundle/Resources/assets/props"
cp -R assets/characters/* "$bundle/Resources/assets/characters/"
cp -R assets/props/* "$bundle/Resources/assets/props/"
mkdir -p "$bundle/Resources/assets/mounts"
cp -R assets/mounts/* "$bundle/Resources/assets/mounts/"
cat > "$bundle/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleIdentifier</key><string>local.auremont.kingdom</string>
<key>CFBundleExecutable</key><string>Auremont</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleName</key><string>Auremont</string>
<key>CFBundleDisplayName</key><string>奥雷蒙特</string>
<key>CFBundleShortVersionString</key><string>1.0</string>
<key>CFBundleVersion</key><string>1</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSPrincipalClass</key><string>NSApplication</string>
</dict></plist>
PLIST
codesign --force --sign - Auremont.app
codesign --verify --strict Auremont.app
