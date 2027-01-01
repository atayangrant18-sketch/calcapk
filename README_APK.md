# Калькулятор (Android APK)

Мобильная версия с поддержкой **русского, армянского (Հայերեն) и английского** языков,
**алгебры** (уравнения, производные, интегралы, упрощение, разложение) и **геометрии** (12 2D/3D фигур).

## Как получить `.apk` (самый простой способ с Windows 11)
1. Создай новый репозиторий на GitHub.
2. Загрузи в него всё содержимое этой папки (включая скрытую папку `.github/workflows/build_apk.yml`).
3. Открой вкладку **Actions** → выбери **Build Android APK** → дождись зелёной галочки (~10 минут).
4. Скачай готовый `.apk` из раздела **Artifacts → calculator-apk** и установи на телефон.

## Альтернатива через WSL2 (Ubuntu на Windows)
```bash
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip install buildozer cython==0.29.36
buildozer -v android debug
```
Готовый файл появится в папке `bin/`.
