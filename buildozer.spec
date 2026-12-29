[app]

title = DiskAnalyzer Pro
package.name = diskanalyzerpro
package.domain = com.diskanalyzer
version = 1.0

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,MANAGE_EXTERNAL_STORAGE

android.api = 35
android.minapi = 23
android.ndk = 27c
android.archs = arm64-v8a

android.accept_sdk_license = False

[buildozer]

log_level = 2
warn_on_root = 1
