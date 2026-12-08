[app]

# (str) Title of your application
title = Pulse AI

# (str) Package name
package.name = pulseai

# (str) Package domain (needed for android/ios packaging)
package.domain = org.pulseai.app

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py,png,jpg,jpeg,webp,kv,json,ttf

# (list) List of inclusions using pattern matching
#source.include_patterns = assets/*,images/*.png

# (list) Source files to exclude (let empty to not exclude anything)
source.exclude_exts = spec

# (list) List of directory to exclude (let empty to not exclude anything)
source.exclude_dirs = .venv,venv,__pycache__,.git,.github,bin,.buildozer

# (list) List of exclusions using pattern matching
#source.exclude_patterns = license,images/*/*.jpg

# (str) Application versioning (method 1)
version = 0.1

# (list) Application requirements
# comma separated e.g. requirements = sqlite3,kivy
requirements = python3,kivy,google-genai,certifi,urllib3,idna,charset-normalizer,requests,pyjnius,android

# (str) Presplash of the application
presplash.filename = %(source.dir)s/icon.png

# (str) Icon of the application
icon.filename = %(source.dir)s/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) List of service to declare
#services = NAME:ENTRYPOINT_TO_PY,NAME2:ENTRYPOINT_TO_PY

#
# OSX Specific
#

#
# Android specific
#

# (bool) Indicate if the application should be fullscreen or not
fullscreen = 0

# (string) Presplash background color (for android presplash)
# presplash.color = #000000

# (string) Window background color (for android)
# android.window_background_color = #000000

# (list) Permissions
android.permissions = INTERNET,CAMERA,RECORD_AUDIO,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# (int) Target Android API, should be as high as possible.
android.api = 33

# (int) Minimum API your APK will support.
android.minapi = 24

# (str) Android NDK version to use
android.ndk = 25b

# (str) Android SDK build tools version to use
android.build_tools_version = 33.0.2

# (bool) Use --private data storage (True) or --dir public storage (False)
#android.private_storage = True

# (str) Android entry point, default is ok for Kivy-based app
#android.entrypoint = org.kivy.android.PythonActivity

# (list) Full names of android permissions to add
#android.permissions =

# (list) features (adds uses-feature -android:name attribute to manifest)
#android.features =

# (int) overrides automatic versionCode computation (used in build.gradle)
# this is not the same as app version and should only be edited if you know what you're doing
# android.numeric_version = 1

# (list) XML files to include as an extra manifest xml file
#android.extra_manifest_xml = ./src/android/extra_manifest.xml

# (list) XML files to include as an extra gradle dependencies xml file
#android.extra_gradle_dependencies =

# (list) Java classes to add to the android project (can be jar files or a directory containing .jar files)
#android.add_jars = foo.jar,bar/path/*.jar

# (list) Gradle dependencies to add (see https://developer.android.com/studio/build/dependencies#dependency_verification)
#android.gradle_dependencies =

# (list) Java files to add to the android project (can be jni source files or directories containing .c or .cpp files)
#android.add_src =

# (list) Android AAR libraries to add
#android.add_aars =

# (list) Put these files into the app's assets folder instead of res/raw
#android.add_assets =

# (list) Put these files into the app's res/raw folder instead of res/raw
#android.add_res =

# (list) custom source folders for mjni
#android.custom_mjni =

# (bool) Indicate whether the game should leave screen unlocked
#android.wakelock = False

# (str) Android app theme (default is Theme.DeviceDefault.NoActionBar.Fullscreen)
# android.theme = @android:style/Theme.Translucent.NoTitleBar

# (str)押/Release mode key aliases and passwords
#android.release_keystore =

# (bool) Whether to sign the release APK or not (debug is always signed with debug key)
#android.sign_release = True

# (list) The Android archs to build for, choices: armeabi-v7a, arm64-v8a, x86, x86_64
android.archs = arm64-v8a

# (bool) enables Android auto backup feature (Android API >=23)
android.allow_backup = True

# (str) XML file for custom backup rules (see android.allow_backup)
#android.backup_rules =

# (str) If you need to supply your own keys.properties file
#android.keys_properties_for_release =

# (str) location of the keystore for release builds
#android.keystore =

# (str) password of the keystore for release builds
#android.keystore_passwd =

# (str) alias of the keystore for release builds
#android.keyalias =

# (str) password of the keyalias for release builds
#android.keyalias_passwd =

# (bool) Skip button pressing when prompt is asking for accepting SDK licenses
android.accept_sdk_license = True

# (str) python-for-android branch to use, default is master
p4a.branch = master

# (str) python-for-android specific commit to use, default is HEAD
#p4a.commit = HEAD

# (str) python-for-android git clone directory (if empty, it will be automatically cloned from github)
#p4a.source_dir =

# (str) The directory in which python-for-android should look for your own build recipes (if empty)
#p4a.local_recipes =

# (str) Filename to the hook for p4a
#p4a.hook =

# (str) Bootstrap to use for android builds
# p4a.bootstrap = sdl2

# (int) port number to specify an explicit port to send logs to
#android.log_port = 5555

# (str) Specify any custom environment variables, separated by spaces
#android.env =

# (bool) If True, then skip trying to update the Android sdk
#android.no_sdk_update = False

# (bool) If True, then skip trying to update the Android ndk
#android.no_ndk_update = False

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if run as root (only usefull when running on Linux)
warn_on_root = 1

# (str) Path to build artifact storage, relative to spec file
#bin_dir = ./bin

# (str) Path to build directory (storage of internal files, but not artifacts)
#build_dir = ./.buildozer
