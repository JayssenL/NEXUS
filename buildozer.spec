[app]
title = NEXUS
package.name = nexus
package.domain = org.nexus
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = __pycache__,bin,.buildozer
version = 1.0.5
requirements = python3,kivy==2.3.1
p4a.branch = develop
p4a.commit = 5865575d81d53617784428ee29f57be2716311ea
icon.filename = %(source.dir)s/icon.png
orientation = portrait
fullscreen = 0
android.archs = arm64-v8a, armeabi-v7a
android.minapi = 24
android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
