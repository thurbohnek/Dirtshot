# Dirtshot – apps (iPhone/iPad and Android)

Temporary app setup copied from Stable (stable-src) until the shared Studio.grane kit is ready.

| | |
|---|---|
| App id / bundle id | `app.grane.dirtshot` (Android package and iOS bundle) |
| App icon | `app/store/icon-1024.png` (source `icon.svg`), Android set in `app/android/native/res` |
| Store texts | `app/store/listing.json` (7 languages, made by `make_texts.py`, which also checks the length limits) |
| Privacy policy | `privacy.html` in the repo root (GitHub Pages) |
| App build of the game | `node app/build.mjs` (also run by `node studio-kit/build/studio-build.mjs`) → `app/dist/index.html` (fonts built in from `app/fonts-cache.css`, stats on inside the app). Committed: it is the page of both apps and the live-update page |
| Live updates | Branch `live` → `app/dist/index.html` is copied to studio.grane.app/dirtshot/ (Stable `.github/games-live.json`, `publish-games.sh`); the apps fetch it without a new store version. `main` → studio.grane.app/dirtshot/beta/ |
| Android build | Actions → "Android app" → `.aab` + `.apk` (artifact and branch `ci-builds`), emulator screenshots on branch `ci-logs` |

Android signing: repo secrets `DIRTSHOT_KEYSTORE_B64`, `DIRTSHOT_KEYSTORE_PASSWORD`, `DIRTSHOT_KEY_PASSWORD` (key alias `upload`).
Without them the `.aab` is unsigned. The keystore itself is never committed.
