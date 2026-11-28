# Dirtshot – apps (iPhone/iPad and Android)

Temporary app setup copied from Stable (stable-src) until the shared Studio.grane kit is ready.

| | |
|---|---|
| App id / bundle id | `app.grane.dirtshot` (Android package and iOS bundle) |
| App icon | `app/store/icon-1024.png` (source `icon.svg`), Android set in `app/android/native/res` |
| Store texts | `app/store/listing.json` (7 languages, made by `make_texts.py`, which also checks the length limits) |
| Privacy policy | `privacy.html` in the repo root (GitHub Pages) |
| App build of the game | `node app/build.mjs` → `app/dist/index.html` (fonts built in, stats on inside the app) |
| Android build | Actions → "Android app" → `.aab` + `.apk` (artifact and branch `ci-builds`), emulator screenshots on branch `ci-logs` |

Android signing: repo secrets `DIRTSHOT_KEYSTORE_B64`, `DIRTSHOT_KEYSTORE_PASSWORD`, `DIRTSHOT_KEY_PASSWORD` (key alias `upload`).
Without them the `.aab` is unsigned. The keystore itself is never committed.
