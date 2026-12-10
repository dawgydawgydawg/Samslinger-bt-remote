<img src="fastlane/metadata/android/en-US/images/icon.png" alt="Samslinger icon" width="96">

# Samslinger

**A Bluetooth remote for Samsung TVs, on your Android phone.**

Samslinger is purpose-built for Samsung Tizen TVs and was designed around the 2023 **S90C**. The phone pairs with the TV as a Bluetooth keyboard and mouse and then works like a Samsung remote. It needs no Wi-Fi, no account and no app on the TV.

<p align="center"><img src="fastlane/metadata/android/en-US/images/phoneScreenshots/1.png" alt="Samslinger's remote screen, connected to a Samsung S90C" width="300"></p>

It is not a general-purpose remote. If you want to control a PC, a Mac, an Android TV or another device, use one of the projects it is built on, listed under [Credits](#credits).

[![license](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![build](https://img.shields.io/github/actions/workflow/status/dawgydawgydawg/Samslinger-bt-remote/check.yml?label=build)](https://github.com/dawgydawgydawg/Samslinger-bt-remote/actions/workflows/check.yml)

## Why a Samsung-only remote

Bluetooth remote apps usually send the button codes that Android TV understands. Samsung's Tizen ignores most of those (the D-pad, Home and Back codes in particular), so those apps pair with a Samsung TV and then do very little.

Samsung TVs do respond to a fixed set of keyboard keys, which [Samsung documents](https://developer.samsung.com/smarttv/develop/faq/user-interaction.html). Samslinger sends those keys instead:

| Remote button | Sent as | TV action |
|---|---|---|
| D-pad / OK | Arrow keys / Enter | Navigate / select |
| Back | Esc | Return (hold to leave an app on recent firmware) |
| Home | F5 | Home / Smart Hub |
| Source | F6 | Source list |
| Channel list | F7 | Channel list |
| Mute / Vol- / Vol+ | F8 / F9 / F10 | Volume |
| Ch- / Ch+ | F11 / F12 | Channel |
| Settings | F2 | Quick menu with settings and guides (S90C) |
| 0-9 | Digit keys (Menus) or number pad keys (Live TV) | Menus, Developer Mode, channel number |
| A / B / C / D | F1–F4 | Colour keys on older models; on the S90C: Power off, quick menu, Play/Pause, Picture settings |
| Play/Pause | F3 | Play/Pause (S90C) |
| Rewind, Forward | Media keys | Media apps |

The same mapping is used by the remote screen, the notification buttons, the home-screen widget and the phone's volume buttons.

## What else is built for Samsung

- **Layout:** modelled on the Samsung Smart Remote, with Power, Source, Settings, the number pad and More on top, volume and channel rockers at the sides, Back, Home, Mute, Channel list and Play/Pause in the middle, and media keys at the bottom.
- **Reconnect:** when the TV drops the Bluetooth link, the app retries on its own, and it accepts connections the TV opens itself, for example when it wakes up.
- **Device type:** the TV sees the phone as a keyboard and pointer. The app opens on the D-pad, because the TV only shows a pointer in its Internet app.
- **Pairing help:** the pairing screen shows where to find Bluetooth pairing in the TV's menus.
- **Screen stays on:** the phone does not lock while the remote is open (Settings › Remote › Keep the screen on, on by default).
- **Number pad:** a Menus / Live TV switch picks the digit keys. Menus sends the normal digit keys, which settings, apps and Developer Mode (12345) need. Live TV sends number pad keys, which Samsung's live TV uses for channel entry. The number pad also has a D-pad with OK for the menu the TV pops up.

## Pairing with the TV

1. On the TV, open Settings › All Settings › Connection › External Device Manager › Input Device Manager › Bluetooth Device List.
2. Open Samslinger on the phone and follow the pairing screen.
3. Pick the phone in the TV's list and confirm on both sides.

The phone needs Android 9 or later with Bluetooth.

## Limits

- Bluetooth cannot turn the TV on from standby, because the TV's Bluetooth is asleep.
- Samsung's manuals disagree by model year on F1–F4. They are colour keys on older models; on the 2023 S90C they are Power off, a quick menu, Play/Pause and Picture settings, which is why Settings and Play/Pause use them.
- Media keys depend on the app that is playing.
- The key mapping follows Samsung's documentation and the app is new. If a button does nothing on your model, please [open an issue](https://github.com/dawgydawgydawg/Samslinger-bt-remote/issues) with the TV model and year.

Samsung TV mode is on by default. It can be turned off under Settings › Remote, which gives the behaviour of the app Samslinger is forked from.

## Reporting a problem

If something does not work on your TV, the app can record what happens so you can send it along:

1. In the app, open Settings › Troubleshooting and turn on **Diagnostic logging**. It is off by default.
2. Repeat the thing that fails: pair, connect, press the buttons that do nothing.
3. Go back to Settings › Troubleshooting and tap **Share log**. Android's share sheet opens, so you choose where the text goes.
4. Tap **Report a problem**, or [open an issue](https://github.com/dawgydawgydawg/Samslinger-bt-remote/issues) yourself, and paste the log with your TV model and year.

The log holds connection events and the remote buttons pressed, plus the app version, phone model and Android version. Typed text is never recorded, and Bluetooth addresses are cut down to their last two bytes. It is kept in memory only, the app never sends it on its own, and the log is erased when you turn logging off or the app closes. The F-Droid build has no internet permission at all; the GitHub build uses the internet only to check for updates (see below).

## Getting it

There are two builds of the same app. Pick one and stay with it: Android only installs an update signed with the same key, so neither can update the other. To switch, uninstall first.

- **F-Droid** (once it is accepted): built and signed by F-Droid, which also keeps it updated. This build has no internet permission.
- **GitHub releases:** download `samslinger-X.Y.Z.apk` from the [latest release](https://github.com/dawgydawgydawg/Samslinger-bt-remote/releases/latest). Android asks once to allow installs from your browser.

### Updates in the GitHub build

The GitHub build keeps itself up to date:

1. About twice a day, while the app is open, it asks GitHub for the latest Samslinger release. Nothing about you or your TV is sent; GitHub sees an ordinary request from your phone's IP address.
2. If there is a newer version, it downloads the APK in the background and checks it: GitHub's checksum, the package name, a higher version number, and Samslinger's signing key. A file that fails any check is deleted.
3. It then asks **Install** or **Later**. Install opens Android's own installer. The first time, Android asks you to allow Samslinger to install apps.

Turn it off under Settings › Updates › **Check for updates**. **Check now** checks right away, even when the switch is off.

Every run of the [build check](https://github.com/dawgydawgydawg/Samslinger-bt-remote/actions/workflows/check.yml) also attaches debug APKs (you need to be signed in to GitHub to download them).

## Building

The original app is a git submodule in [`src`](src). The changes are patches in [`patches`](patches), applied by [`build.sh`](build.sh), which also sets the app name and package ID (`io.github.dawgydawgydawg.samslinger`).

```shell
git submodule update --init --recursive
./build.sh
cd src
./gradlew assembleDefaultDebug      # the F-Droid build; assembleGithubDebug for the build with the updater
```

The Samsung work is in [`patches/0004-samsung-tizen.patch`](patches/0004-samsung-tizen.patch). The diagnostic log is [`patches/0005-diagnostic-log.patch`](patches/0005-diagnostic-log.patch). Keep-screen-on and the number pad keys are [`patches/0006-keep-screen-on-keypad-digits.patch`](patches/0006-keep-screen-on-keypad-digits.patch). The S90C function-key mapping is [`patches/0007-s90c-function-keys.patch`](patches/0007-s90c-function-keys.patch). The updater, which only the `github` flavor contains, is [`patches/0008-self-update-github-flavor.patch`](patches/0008-self-update-github-flavor.patch). The number pad with the Menus / Live TV switch and D-pad is [`patches/0009-samsung-number-pad-dpad.patch`](patches/0009-samsung-number-pad-dpad.patch); tags are built and signed by [`release.yml`](.github/workflows/release.yml). The icon is drawn by [`icon/make_icon.py`](icon/make_icon.py), which writes the launcher, notification and splash drawables in [`res`](res) and the store images.

## Credits

Samslinger exists because of two projects, and nearly all of its code is theirs:

- **[BT Remote](https://gitlab.com/Atharok/BtRemote) by Atharok** is the original app: the Bluetooth HID engine, the remote, keyboard and touchpad screens, the widget and the translations. It is made for Android TV and is [on F-Droid](https://f-droid.org/packages/com.atharok.btremote).
- **[Universal Bluetooth HID Remote](https://github.com/jqssun/android-bt-remote) by jqssun** builds on BT Remote to work with PCs, Macs, iPhones and other Bluetooth hosts, and set up the submodule-and-patches build that this repository uses. It is [on F-Droid](https://f-droid.org/packages/io.github.jqssun.btremote) too.

Samslinger adds the Samsung key mapping, the Samsung-style layout, the reconnect handling and its own name and icon on top of their work. Thank you to both authors.

## License

GPL-3.0, the same as the projects it is built on. See [LICENSE](LICENSE).

Samslinger is an independent project. It is not affiliated with or endorsed by Samsung.
