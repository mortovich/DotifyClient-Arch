# DotifyClient-Arch

Неофициальная сборка для Arch Linux и CachyOS на x86_64. В репозитории есть весь код лаунчера, локальных исправлений, тестов и упаковки. Сам Dotify 2.4.1 распространяется разработчиком в закрытом виде.

[Скачать релиз](https://github.com/mortovich/DotifyClient-Arch/releases/latest)

## Установка

Выберите один вариант. Перед запуском закройте другие экземпляры Dotify. Все варианты используют общий профиль приложения.

### Установка через терминал с нуля

На компьютере с Arch Linux, CachyOS или EndeavourOS (x86_64) выполните команды по порядку. Предварительно устанавливать Dotify не нужно.

```sh
sudo pacman -S --needed curl
curl -fL https://github.com/mortovich/DotifyClient-Arch/releases/download/v2.4.1-1/dotify-arch-2.4.1-1-x86_64.pkg.tar.zst -o dotify-arch-2.4.1-1-x86_64.pkg.tar.zst
sudo pacman -U ./dotify-arch-2.4.1-1-x86_64.pkg.tar.zst
dotify-arch
```

Pacman предложит установить зависимости. При первом запуске лаунчер скачает оригинальный клиент, проверит его и применит исправления. Для этого нужен интернет.

### Установка из скачанного пакета

Если вы уже скачали файл с расширением `.pkg.tar.zst`, откройте терминал в папке загрузки и выполните

```sh
sudo pacman -U ./dotify-arch-2.4.1-1-x86_64.pkg.tar.zst
dotify-arch
```

В меню появится **Dotify Arch (Community)**. Удаление пакета — `sudo pacman -R dotify-arch`.

### AppImage и переносной архив

Обе версии используют системные библиотеки. Установите зависимости один раз

```sh
sudo pacman -S --needed python curl libarchive brotli wmctrl xdotool webkit2gtk-4.1 gtk3 libsoup3 libayatana-appindicator gst-plugins-base gst-plugins-good gst-plugins-bad gst-plugins-ugly gst-libav
```

Запуск AppImage

```sh
chmod +x dotify-arch-2.4.1-x86_64.AppImage
./dotify-arch-2.4.1-x86_64.AppImage
```

Если FUSE недоступен, добавьте параметр `--appimage-extract-and-run`.

Запуск архива

```sh
tar -xzf dotify-arch-2.4.1.tar.gz
./dotify-arch-2.4.1/AppRun
```

## Первый запуск

Лаунчер ищет оригинальный бинарник в `/usr/lib/dotify-client/dotify`, затем пробует получить Dotify.deb с dotify.icu и dotify.fun. Он сверяет SHA-256 пакета и исполняемого файла с зафиксированными значениями, применяет исправления и сохраняет результат в `~/.cache/dotify-arch`. Это занимает время только при первой подготовке версии. Для автономной установки задайте `DOTIFY_BINARY=/путь/к/оригиналу`. При замене пакета на сервере понадобится оригинал версии 2.4.1.

Для диагностики запустите выбранный вариант из терминала с параметром `--check`. Настройки окна хранятся в `~/.config/dotify-client/config.js`. Режим auto использует X11 при доступном DISPLAY. Для управления окном в Wayland нужен XWayland. Шаблон находится в src/config.js.

## Изменения

- Меню аватарки открывает «Мой профиль» и «Социальное».
- Обложки подборок загружаются напрямую с запасными источниками. Устаревшие запросы изображений отбрасываются.
- Нативная прокрутка, пауза анимации при прокрутке и статичные фоновые обои.
- Для WebKit включён режим SHM, устраняющий серое окно на протестированной системе с NVIDIA.
- Повторное использование загружаемого следующего трека, ранний запуск прямых потоков и фильтрация запоздавших событий паузы. Скорость старта зависит от сервера и сети.

## Сборка из исходников

Понадобятся зависимости выше, base-devel, Node.js, [appimagetool](https://github.com/AppImage/appimagetool/releases) и [runtime-x86_64](https://github.com/AppImage/type2-runtime/releases). Укажите абсолютные пути к исполняемому appimagetool и файлу runtime.

```sh
python -B tests/check.py
export APPIMAGETOOL=/path/to/appimagetool
export APPIMAGE_RUNTIME=/path/to/runtime-x86_64
./build.sh
cd dist
sha256sum -c SHA256SUMS
```

Скрипт собирает переносной архив из текущих исходников, передаёт его в локальный PKGBUILD и создаёт AppImage. Для проверки загруженных файлов положите SHA256SUMS рядом с ними и выполните `sha256sum -c --ignore-missing SHA256SUMS`. Сборки не подписаны.
