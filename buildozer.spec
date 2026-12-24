[app]

title = NEXUS
package.name = nexus
package.domain = org.nexusassistant

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,ttf,json,atlas

version = 1.0.0

requirements = python3,kivy,arabic-reshaper,python-bidi

orientation = portrait
fullscreen = 0

android.archs = arm64-v8a
android.minapi = 23
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
