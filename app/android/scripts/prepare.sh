#!/usr/bin/env bash
# Builds the native Android project from scratch (GitHub Actions, ubuntu). Nothing under app/android/android is committed.
#   node app/build.mjs  (first, makes app/dist/index.html)
#   VERSION_CODE=1 VERSION_NAME=1.0 bash app/android/scripts/prepare.sh
# Copied from stable-src/android-app/scripts/prepare.sh (Stable) and trimmed. WITH_PURCHASES=1 adds RevenueCat, WITH_ADS=1 adds AdMob
# (+ Unity mediation) like the kit's studio-kit/apps/android/scripts/prepare.sh; the kit runtime in the page uses them.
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

# 2. Optional plugins (the kit runtime in the page finds them as Capacitor plugins).
cfg(){ node -e 'const c=require(process.argv[1]);const v=process.argv[2].split(".").reduce((o,k)=>o&&o[k],c);process.stdout.write(v==null?"":String(v))' "$(pwd)/../../studio.config.json" "$1"; }
if [ -n "${WITH_PURCHASES:-}" ]; then echo "::notice::With purchases (RevenueCat)"; npm install --no-audit --no-fund @revenuecat/purchases-capacitor; fi
if [ -n "${WITH_ADS:-}" ]; then
  ADMOB_ANDROID_APP_ID="$(cfg admob.androidAppId)"; export ADMOB_ANDROID_APP_ID
  [ -n "$ADMOB_ANDROID_APP_ID" ] || { echo "WITH_ADS needs admob.androidAppId in studio.config.json" >&2; exit 1; }
  echo "::notice::With AdMob ($ADMOB_ANDROID_APP_ID)"; npm install --no-audit --no-fund @capacitor-community/admob@^8
fi

# 2b. Fresh native project.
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

# 4c. AdMob app id, advertising id permission, Unity mediation (only with ads).
if [ -n "${WITH_ADS:-}" ]; then
  perl -0pi -e 's#(\n\s*<activity)#\n        <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="$ENV{ADMOB_ANDROID_APP_ID}"/>$1#' $MAIN/AndroidManifest.xml
  grep -q "com.google.android.gms.permission.AD_ID" $MAIN/AndroidManifest.xml || sed -i -E 's#(<application)#<uses-permission android:name="com.google.android.gms.permission.AD_ID" />\n    \1#' $MAIN/AndroidManifest.xml
  UNITY_ADAPTER="${UNITY_ADAPTER:-4.+}"; export UNITY_ADAPTER
  perl -0pi -e 's#(\ndependencies \{)#$1\n    implementation "com.google.ads.mediation:unity:$ENV{UNITY_ADAPTER}"#' $APP/build.gradle
  echo "::notice::With Unity Ads mediation adapter ($UNITY_ADAPTER)"
fi

# 5. Full screen activity, icons, splash.
mkdir -p $MAIN/java/app/grane/dirtshot
cp native/MainActivity.java $MAIN/java/app/grane/dirtshot/MainActivity.java
cp -r native/res/. $MAIN/res/
find $MAIN/res -name 'splash.png' -exec cp native/splash.png {} \;
echo "Android project ready"
