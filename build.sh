#!/usr/bin/env bash

VERSION_CODE="1"
VERSION_NAME="0.1.0"

set -euo pipefail
rm -rf .git/modules/src/rebase-apply
cd src
git am --whitespace=nowarn --keep-non-patch ../patches/*.patch

cp -R ../res/. app/src/main/res/
sed -i 's|applicationId = "[^"]*"|applicationId = "io.github.dawgydawgydawg.samslinger"|' app/build.gradle.kts
sed -i "s|versionCode = [0-9]\+|versionCode = $VERSION_CODE|" app/build.gradle.kts
sed -i 's|versionName = "[^"]*"|versionName = "'"$VERSION_NAME"'"|' app/build.gradle.kts
sed -i 's|Android TV|Samsung TV|' app/src/main/res/values*/strings.xml
sed -i 's|<string name="app_name">[^<]*</string>|<string name="app_name">Samslinger</string>|' app/src/main/res/values*/strings.xml
sed -i 's|<color name="ic_launcher_background">[^<]*</color>|<color name="ic_launcher_background">#FF7A4AE3</color>|' app/src/main/res/values/colors.xml
sed -i 's|const val SOURCE_CODE_LINK = "[^"]*"|const val SOURCE_CODE_LINK = "https://github.com/dawgydawgydawg/Samslinger-bt-remote"|' app/src/main/java/com/atharok/btremote/common/utils/Constants.kt
sed -i 's|const val WEB_SITE_LINK = "[^"]*"|const val WEB_SITE_LINK = "https://github.com/dawgydawgydawg/Samslinger-bt-remote"|' app/src/main/java/com/atharok/btremote/common/utils/Constants.kt

# git reset --hard origin/HEAD && git clean -fdx