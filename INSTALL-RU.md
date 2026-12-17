# Установка профиля kraa965

## 1. Создать специальный репозиторий

1. Открой https://github.com/new
2. Repository name: `kraa965` (строго совпадает с логином).
3. Выбери `Public`.
4. Создай репозиторий. Если он уже существует — используй его, не создавай второй.
5. Склонируй его:

```bash
git clone https://github.com/kraa965/kraa965.git
cd kraa965
```

Распакуй содержимое этого набора в корень репозитория, сохранив структуру каталогов. Если README уже есть — замени его.

## 2. Добавить файлы

В репозитории должны появиться:

```text
kraa965/
├── README.md
├── github-metrics.svg          # появится после запуска workflow
├── assets/
│   └── wolf965-banner.svg
└── .github/
    └── workflows/
        ├── metrics.yml
        └── snake.yml
```

## 3. Настроить GitHub Metrics

Для полной статистики используется GitHub Action, которая генерирует SVG и сохраняет его в этот репозиторий. Это надёжнее, чем полагаться на общедоступный сервер карточек статистики.

1. GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens.
2. Создай токен с доступом только к репозиторию `kraa965`.
3. Для этого репозитория дай `Contents: Read and write` и `Metadata: Read-only`.
4. Скопируй токен один раз.
5. Открой репозиторий `kraa965` → Settings → Secrets and variables → Actions → New repository secret.
6. Имя секрета: `METRICS_TOKEN`; значение — созданный токен.
7. Не вставляй токен в README, YAML, исходный код или публичные сообщения.

Если Metrics Action сообщит о нехватке разрешений, проверь документацию lowlighter/metrics и добавляй только необходимые scopes/permissions. Не выдавай токену полный доступ ко всем репозиториям без необходимости.

## 4. Разрешить GitHub Actions

Открой Settings → Actions → General:
- Разреши запуск GitHub Actions.
- В Workflow permissions выбери `Read and write permissions`, если workflow не может опубликовать SVG.
- Сохрани изменения.

## 5. Загрузить файлы и запустить

```bash
git add README.md assets .github
git commit -m "Add cyber engineering profile"
git push
```

Затем открой вкладку Actions и вручную запусти:
- `Update GitHub Metrics`
- `Generate Contribution Snake`

После успешного запуска:
- `github-metrics.svg` появится в основной ветке;
- snake SVG-файлы появятся в ветке `output`.

Если основная ветка называется `master`, а не `main`, измени `branches: [main]` в обоих workflow на `branches: [master]` (или переименуй основную ветку в GitHub).

## 6. Настроить сам профиль

На https://github.com/settings/profile:
- Name: `Wolf 965`
- Bio: `IT Lead | Software Engineer | AI Developer`
- URL: добавь сайт или профессиональную страницу, если она есть.
- Location: указывай только если хочешь публиковать её.

В README оставь только те проекты, которые действительно готов показать публично. Проверь их README, лицензии, скриншоты, описания и отсутствие секретов.

## 7. Проверка

Открой https://github.com/kraa965 и проверь:
- баннер загружается;
- README отображается на странице профиля;
- `github-metrics.svg` появился;
- contribution snake загружается;
- карточки избранных репозиториев доступны.

## Важные замечания

- Внешние SVG/иконки зависят от сторонних сервисов и могут временно не отображаться.
- GitHub Metrics и Snake генерируются GitHub Actions; первый запуск нужно выполнить вручную.
- Статистика языков отражает содержимое репозиториев, а не объективную оценку навыков.
- В README указаны четыре репозитория, видимые на предоставленном скриншоте. Перед публикацией проверь, что все они публичны и достойны закрепления.
