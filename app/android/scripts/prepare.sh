#!/usr/bin/env bash
# Builds the native Android project from scratch (GitHub Actions, ubuntu). Nothing under app/android/android is committed.
#   node app/build.mjs  (first, makes app/dist/index.html)
#   VERSION_CODE=1 VERSION_NAME=1.0 bash app/android/scripts/prepare.sh
# Copied from stable-src/android-app/scripts/prepare.sh (Stable) and trimmed: no purchases/ads yet, no old-app hand-over.
set -euo pipefail
cd "$(dirname "$0")/.."
VC=${VERSION_CODE:?set VERSION_CODE}
VN=${VERSION_NAME:?set VERSION_NAME}
echo "Dirtshot Android: $VN ($VC)"

# 1. The game is built into the app.
[ -f ../dist/index.html ] || { echo "Missing app/dist/index.html – run node app/build.mjs first" >&2; exit 1; }
rm -rf www && mkdir -p www
cp ../dist/index.html www/index.html
echo "::notice::Game built in: Dirtshot $(cat ../dist/version.txt)"

# 2. Fresh native project.
rm -rf android
npx cap add android
npx cap sync android

APP=android/app
MAIN=$APP/src/main
# 3. Package id and version.
sed -i -E "s/applicationId \"[^\"]+\"/applicationId \"app.grane.dirtshot\"/; s/versionCode [0-9]+/versionCode $VC/; s/versionName \"[^\"]+\"/versionName \"$VN\"/" $APP/build.gradle
grep -nE "applicationId|versionCode|versionName|targetSdk|compileSdk" $APP/build.gradle android/variables.gradle || true

# 4. Portrait on phones (the game is made for portrait). Android 16 ignores the lock on screens >= 600 dp (tablets, Fold inner).
sed -i -E 's#(<activity[^>]*android:name="\.MainActivity")#\1 android:screenOrientation="portrait"#' $MAIN/AndroidManifest.xml

# 4b. Vibration (navigator.vibrate needs this permission in the WebView).
grep -q "android.permission.VIBRATE" $MAIN/AndroidManifest.xml || \
  sed -i -E 's#(<application)#<uses-permission android:name="android.permission.VIBRATE" />\n    \1#' $MAIN/AndroidManifest.xml
grep -n "uses-permission\|screenOrientation" $MAIN/AndroidManifest.xml

# 5. Full screen activity, icons, splash.
mkdir -p $MAIN/java/app/grane/dirtshot
cp native/MainActivity.java $MAIN/java/app/grane/dirtshot/MainActivity.java
cp -r native/res/. $MAIN/res/
find $MAIN/res -name 'splash.png' -exec cp native/splash.png {} \;
echo "Android project ready"
