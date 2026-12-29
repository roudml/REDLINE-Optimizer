REDLINE OPTIMIZER — BUILD PACKAGE
Автор проекта: ROUD
Платформа: Windows 10/11

ЧТО ВНУТРИ
- redline_optimizer.py — исходный код оптимизатора.
- .github/workflows/build.yml — автоматическая сборка EXE на GitHub Actions (Windows runner).
- BUILD_EXE.bat — локальная сборка на Windows (требует Python только на этапе сборки).

ВАЖНО
Этот архив НЕ является готовым EXE. В текущей среде нельзя собрать и проверить Windows EXE.
Само приложение после успешной сборки запускается без установленного Python.
Системные действия выполняйте осознанно. Перед изменениями создайте точку восстановления.
Программа не отключает Defender, брандмауэр или Windows Update.

КАК ПОЛУЧИТЬ EXE БЕЗ УСТАНОВКИ PYTHON НА СВОЙ ПК
1. Создайте аккаунт на https://github.com/ (если его ещё нет).
2. Создайте новый репозиторий, например REDLINE-Optimizer.
3. Распакуйте этот ZIP на компьютере.
4. Загрузите ВСЕ файлы и папку .github в репозиторий GitHub. Важно сохранить путь:
   .github/workflows/build.yml
5. Откройте вкладку Actions в репозитории.
6. Выберите workflow "Build REDLINE EXE".
7. Нажмите Run workflow -> Run workflow.
8. Дождитесь зелёного статуса завершения.
9. Откройте выполненный запуск и скачайте artifact REDLINE_Optimizer_Windows.
10. Внутри будет REDLINE_Optimizer.zip с REDLINE_Optimizer.exe.

КАК ПОДКЛЮЧИТЬ К САЙТУ
1. Распакуйте artifact REDLINE_Optimizer_Windows.
2. Возьмите REDLINE_Optimizer.zip из него.
3. В файлах сайта REDLINE создайте/откройте папку downloads.
4. Поместите туда REDLINE_Optimizer.zip.
5. Перезагрузите папку сайта на Netlify.

ФУНКЦИИ ПРИЛОЖЕНИЯ
- Очистка временных файлов (занятые файлы пропускаются).
- Сброс DNS-кэша.
- Переключение Game DVR для текущего пользователя.
- Переключение прозрачности интерфейса.
- Открытие Game Mode и графических настроек.
- Открытие папок и настроек автозагрузки.
- Мониторинг CPU, RAM, свободного места и GPU.

Примечание: некоторые действия Windows могут требовать запуск от имени администратора.


Version 2 UI additions: smooth button hover animations, saved interface accent color and density settings, and a REDLINE PREMIUM preview tab. Premium licensing is not connected yet; no payment or activation is processed by this build.


НОВОЕ В ЭТОЙ ВЕРСИИ
- Добавлена вкладка «Игровые профили»: Fortnite, Counter-Strike 2, Roblox и Dota 2.
- Добавлены рекомендации для ПК AMD FX-6300 / GTX 1050 Ti / 16 GB RAM.
- Добавлен быстрый переход к графическим настройкам Windows и Game Mode.
- Добавлено открытие папки конфигурации Fortnite.
- Добавлена иконка REDLINE.ico на основе предоставленной эмблемы R.

Профили показывают безопасные рекомендации и открывают системные настройки.
Они не гарантируют определённый прирост FPS и не меняют игровые конфиги автоматически.
