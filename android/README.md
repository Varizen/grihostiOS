# GrihostiOS Android app

A thin native WebView shell around the live [grihosti.xyz](https://grihosti.xyz/)
site. The site is static and bilingual (Bangla-first), so the app keeps a stable
`https://grihosti.xyz` origin and lets the WebView render the real pages — no
bundled copy of the site to drift out of date.

## What the shell adds

- Pull-to-refresh and a thin progress bar.
- Same-site links stay in the app; external links, `mailto:`, `tel:` and
  `intent:` open in the user's own apps.
- Downloads (the RFQ ZIP packages) go through Android's `DownloadManager`.
- A branded offline page with a retry button when the network drops.
- System Back walks the WebView history before leaving the app.
- File chooser support for any future `<input type="file">` on the site.

## Layout

```
android/
  settings.gradle, build.gradle, gradle.properties
  app/
    build.gradle
    src/main/
      AndroidManifest.xml
      java/xyz/grihosti/app/MainActivity.java
      assets/offline.html, emblem.png
      res/… (icons, splash, theme)
  tools/make_icons.py      # regenerates launcher icons from assets/brand
```

## Build

Requirements: JDK 17, Android SDK platform 34 + build-tools 34.0.0, Gradle 8.9.

```powershell
# 1. Point Gradle at the SDK (machine-specific, git-ignored)
"android/local.properties" -> sdk.dir=C\:\\Users\\<you>\\AppData\\Local\\Android\\Sdk

# 2. Create a signing keystore (git-ignored)
keytool -genkeypair -v -keystore android/keystore/grihosti-beta.jks `
  -alias grihosti -keyalg RSA -keysize 2048 -validity 10000 `
  -dname "CN=GrihostiOS, OU=Mobile, O=SohaelTasneem Foundation, L=Dhaka, ST=Dhaka, C=BD"

# 3. Write android/keystore.properties
storeFile=keystore/grihosti-beta.jks
storePassword=…
keyAlias=grihosti
keyPassword=…

# 4. Build
cd android
gradle assembleRelease

# 5. Publish the APK to the site
copy app\build\outputs\apk\release\app-release.apk `
  ..\downloads\grihosti-android-1.0.0-beta.apk
```

`android/tools/make_icons.py` regenerates the launcher icons and splash emblem
from `assets/brand/grihosti-emblem-clean.png` (run with the global Python that
has Pillow).

## Signing

The keystore and `keystore.properties` are git-ignored. Without them the release
build is unsigned — fine for a compile check, but it cannot be installed on a
phone. Keep the keystore safe: every future update must be signed with the same
key or Android will refuse to install it over the beta.

## Versioning

Bump `versionCode` and `versionName` in `app/build.gradle`, rebuild, and copy the
APK to `downloads/grihosti-android-<version>.apk`. Update the version, size and
SHA-256 on `app/index.html` to match.
