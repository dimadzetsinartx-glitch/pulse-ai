[app]
title = Pulse AI
package.name = pulseai
package.domain = org.pulseai.app
source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,kv,json,ttf
version = 0.1
requirements = python3,kivy,google-genai,certifi,urllib3,idna,charset-normalizer,requests,pyjnius,android
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,CAMERA,RECORD_AUDIO,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
p4a.branch = master