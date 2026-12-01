[app]

# (str) Title of your application
title = Nondi

# (str) Package name
package.name = nondi

# (str) Package domain (needed for android/ios packaging)
package.domain = org.tamilheritage

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,kv,atlas,wav,ogg,mp3,ttf,otf

# (list) Source files to exclude (let empty to not exclude anything)
source.exclude_exts = html,css,js,bat,md,spec,yml

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = tests,bin,.git,.github,.buildozer,__pycache__,screens/__pycache__

# (list) List of exclusions using pattern matching
source.exclude_patterns = test_gameplay.py

# (str) Application versioning
version = 1.0.0

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,pygame

# (str) Presplash of the application
presplash.filename = %(source.dir)s/assets/images/menu_banner.jpg

# (str) Icon of the application
icon.filename = %(source.dir)s/assets/images/icon.png

# (list) Supported orientations
# Valid options are: landscape, portrait, portrait-reverse or landscape-reverse
orientation = landscape

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 1

#
# Android specific
#

# (list) Permissions (Offline game requires no special permissions)
android.permissions =

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK / AAB will support.
android.minapi = 21

# (str) Android NDK version to use
android.ndk = 25b

# (bool) If True, then automatically accept SDK license agreements
android.accept_sdk_license = True

# (list) The Android archs to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a,armeabi-v7a

# (str) python-for-android branch to use, defaults to master
# Pinned to v2023.09.16 (Python 3.10.10) for Pygame 2.1.0 compatibility (longintrepr.h)
p4a.branch = v2023.09.16

# (str) python-for-android bootstrap to use for android builds
p4a.bootstrap = sdl2

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 0
