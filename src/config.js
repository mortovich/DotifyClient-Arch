// Dotify Client для Arch Linux. После правок перезапустите dotify-client.
// Размеры и отступы заданы в пикселях. Строки пишите в двойных кавычках.
const config = {
  "backend": "auto",     // auto, x11 или wayland
  "mode": "normal",      // normal, maximized или minimized
  "width": 1280,
  "height": 800,
  "center": true,        // false — использовать x и y от края рабочей области
  "x": 40,
  "y": 40,
  "alwaysOnTop": false,  // true — поверх остальных окон
  "startDelayMs": 0      // задержка запуска в миллисекундах (0–60000)
};
