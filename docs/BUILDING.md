# Building Rayman Legends

You need Linux x86_64, `clang`, Python 3 (with Pillow, NumPy and fontTools), `ffmpeg`, and the Android SDK, NDK and a JDK.
`tools/setup-android-toolchain.sh` links the project to them and builds SDL3, zlib and FFmpeg for arm64.

## The game

1. Put your decrypted dump in `dump-original/app/PCSE00277`.
2. `cd nativ && ./vitarecomp add ../dump-original/app/PCSE00277` imports it, analyses it and recompiles it to C.

## The launcher's art

It comes from your copy and stays in `private/` (git-ignored).

1. `tools/ipkall.py` lists and extracts `Bundle_VITA.ipk`; `tools/gxt.py`, `tools/raki.py` and `tools/font_ttf.py` turn its textures, sounds and font into PNG, WAV and TTF.
2. `tools/launcher_assets.py <captures> <parts>` cuts the logo and the panel from frames of your own game.
3. `tools/launcher.sh <parts>` puts the launcher together in `private/launcher/`.

## The APK

`tools/build-apk.sh` makes `apk/dev/RaymanLegends-dev.apk` (without the game's files: the app asks for your copy) and installs it on the phone connected by USB.
Arguments are settings for the game: `tools/build-apk.sh RECOMP_PERF_LOG=1`.

`tools/lim.sh` runs the build with at most 3 GB of memory, so it does not take the computer down (`LIM_MEM` changes it).

## Measuring on the phone

`tools/phone.sh start`, `press`, `fps`, `shot` and `stop` drive the game over adb (port in `ANDROID_ADB_SERVER_PORT`, 5038 by default).

## Never commit

`dump-original/`, `private/`, `work/` and `apk/` hold the game or what is made from it. They are in `.gitignore`: keep them there.
