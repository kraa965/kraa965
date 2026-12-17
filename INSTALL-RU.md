# WOLF 965 — Cyber Executive profile

## В комплекте

- `README.md` — новая двуязычная структура профиля.
- `assets/wolf965-banner.svg` — фирменный баннер 1280×390.
- `assets/cards/*.svg` — 6 карточек инженерных направлений и 6 карточек публичных проектов.
- `.github/workflows/metrics.yml` — автоматическая генерация расширенной статистики.
- `.github/workflows/snake.yml` — ежедневная анимация contribution graph.

## Установка через VS Code

1. Скачай и распакуй архив.
2. В VS Code открой именно локальный репозиторий `kraa965` — каталог, внутри которого находится `.git`.
3. Сохрани резервную копию старых `README.md`, `assets` и `.github/workflows`.
4. Скопируй содержимое распакованного каталога `kraa965-cyber-executive` в корень репозитория `kraa965`, разрешив замену файлов.
5. Проверь структуру:

```text
kraa965/
├── .github/
│   └── workflows/
│       ├── metrics.yml
│       └── snake.yml
├── assets/
│   ├── wolf965-banner.svg
│   └── cards/
├── README.md
└── ...
```

6. В терминале VS Code выполни:

```bash
git status
git add README.md assets .github/workflows
git commit -m "Build cyber executive GitHub profile"
git push origin main
```

## Включение статистики

Для `metrics.yml` нужен Personal Access Token GitHub.

1. Создай fine-grained token в GitHub Settings → Developer settings → Personal access tokens.
2. Выбери владельца `kraa965` и доступ к репозиторию `kraa965`.
3. Дай разрешение **Contents: Read and write**. Для расширенных данных по публичным репозиториям можно включить доступ чтения Metadata; если нужны приватные метрики — предоставь соответствующий доступ осознанно.
4. В репозитории открой Settings → Secrets and variables → Actions → New repository secret.
5. Имя секрета: `METRICS_TOKEN`; значение — созданный токен.
6. Открой Actions и вручную запусти `GitHub Metrics`.

Для contribution snake отдельный PAT не нужен: workflow использует `GITHUB_TOKEN`. Если GitHub запретит запись, проверь Settings → Actions → General → Workflow permissions → Read and write permissions.

## Важные замечания

- GitHub Actions могут быть отключены в настройках репозитория или организацией.
- `github-metrics.svg` появится после успешного запуска Metrics. До этого в README блок статистики будет пустым.
- Snake SVG публикуется в ветку `output`; картинка появится после первого успешного запуска workflow.
- Карточки проектов основаны на шести публичных репозиториях, видимых на присланном скриншоте. Проверь актуальность ссылок и замени подборку на сильнейшие проекты, когда выберешь их.
- `Europe/Stockholm` задан как часовой пояс статистики; его можно поменять в workflow.

## Почему это работает в GitHub

README использует поддерживаемый GitHub Markdown и ограниченный HTML: изображения, таблицы, ссылки и раскрывающиеся блоки. Графический стиль вынесен в локальные SVG, поэтому он не зависит от CSS, который GitHub удаляет из README.
