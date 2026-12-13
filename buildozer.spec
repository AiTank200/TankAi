[app]
title = Tank AI
package.name = tankai
package.domain = com.tank
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1

# Обновленные зависимости без тяжелой библиотеки openai
requirements = python3,kivy,requests,urllib3,charset-normalizer,idna,certifi

# Разрешение на выход в интернет (без него ИИ не ответит)
android.permissions = INTERNET

# Актуальные версии SDK/NDK для современных смартфонов и RuStore
android.api = 34
android.minapi = 21
android.ndk = 25b
android.build_tools_version = 34.0.0
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
