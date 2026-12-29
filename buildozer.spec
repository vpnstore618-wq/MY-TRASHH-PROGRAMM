[app]

title = DiskAnalyzer Pro
package.name = diskanalyzerpro
package.domain = com.diskanalyzer

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,ttf,json,xml,txt

version = 2.0.0

requirements = python3,kivy,pyjnius

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 24
android.ndk_api = 24
android.ndk = 27c
android.archs = arm64-v8a

android.permissions = INTERNET

p4a.bootstrap = sdl2
p4a.branch = develop

android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
