# NEXUS — Character Management System

NEXUS is a tool for creating characters, organizing them by category, and adding a backstory and abilities to each character. Group characters by the anime, book, or other story project you are developing.

## Features

- Create and manage characters.
- Create categories for stories or projects.
- Assign characters to categories.
- Add and edit character backstories and abilities within each category.
- Remove characters, categories, or a character's assignment to a category.
- Save data locally on the device.

## Platforms

NEXUS uses Python and Kivy and is designed to share one codebase between desktop and Android. The app has desktop and phone layouts. Android packaging is configured with Buildozer.

The source files pass Python syntax compilation. The desktop UI has not been fully exercised in this environment, and an Android APK has not yet been built and tested on a device. Treat Android support as configured, pending a successful build and device check.

## Run on desktop

Use Python 3.11 and install Kivy:

```bash
python -m pip install kivy==2.3.1
python main.py
```

On Windows, to preview the phone-sized layout:

```powershell
$env:NEXUS_MOVIL = "1"
python main.py
```

## Build for Android

Android builds use Buildozer on Linux or WSL. Install Buildozer and its system dependencies, then run from the project directory:

```bash
buildozer -v android debug
```

The APK is written to `bin/`. The first build downloads the Android SDK and NDK and can take a while.

A GitHub Actions workflow at `.github/workflows/build.yml` can build and publish an APK when a version tag such as `v1.0` is pushed. Configure these repository Actions secrets before using that signed release workflow:

- `KEYSTORE_B64`
- `KEYSTORE_PASSWORD`
- `KEY_ALIAS`
- `KEY_PASSWORD`

Keep the signing keystore and its passwords private. Do not commit them.

## Data and privacy

Character data is stored locally. On desktop, the app uses `nexus_datos.json` in the working directory. On Android, it uses the app's private data directory. The `.gitignore` excludes `nexus_datos.json` so personal or story data is not included when committing the project.

## License

All rights reserved. This repository is public for viewing and is not open-source software. See [LICENSE](LICENSE) for the usage terms. The rights holder named in the LICENSE is JayssenL.

