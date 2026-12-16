# Учебный комплект CI/CD — Jenkins, .NET, NUnit, Docker Engine

Только изолированная учебная Linux-VM. Не использовать для реальной эксплуатации.
Нужны .NET 10 SDK, Python 3, Git, Docker Engine и настроенный Jenkins с Linux-агентом
ci-lab-linux. Jenkins не поставляется и не настраивается автоматически.
Не подключайте docker.sock недоверенным заданиям и не запускайте такой код на
контроллере. Docker-доступ даёт широкие права на узле.

## Первый запуск
1. python3 scripts/lock.py (сеть NuGet необходима).
2. Создайте global.json через dotnet new globaljson --sdk-version ТОЧНАЯ_ВЕРСИЯ.
3. Сохраните исходники, global.json и все packages.lock.json в Git.
4. Создайте Multibranch Pipeline. Основная ветка называется main.
5. Укажите уникальные LAB_ID и порты. Не разделяйте ID/порты между ветками
   и заданиями, которые могут выполняться одновременно.
6. Запустите сборку повторно после появления параметров первого запуска.

Ожидаемый поток: checkout -> restore -> build -> NUnit -> package -> staging
-> input на main -> production. Poll SCM раз в две минуты иллюстрирует
автоматический запуск; для постоянной работы предпочтителен настроенный webhook.
После первого локального восстановления CI использует restore --locked-mode.

## Локальная проверка без Jenkins
export LAB_ID=student01 STAGE_PORT=18080 PROD_PORT=18081
export BUILD_NUMBER=local
python3 scripts/lock.py
dotnet build Web/Web.csproj -c Release --no-restore
dotnet build Tests/Tests.csproj -c Release --no-restore
dotnet test Tests/Tests.csproj -c Release --no-build --no-restore
python3 scripts/package.py
export REVISION=$(git rev-parse HEAD)
docker build --label org.opencontainers.image.revision="$REVISION" -t ci-lab-local .
export IMAGE_ID=$(docker image inspect ci-lab-local --format '{{.Id}}')
python3 scripts/deploy.py stage "$IMAGE_ID" "$REVISION"
python3 scripts/deploy.py production "$IMAGE_ID" "$REVISION"

## Опыт отказа и отката
Сначала успешно поставьте A. Затем создайте исправную по тестам версию B
(например измените текст главной страницы) и новый коммит.
На main запустите B с INJECT_PROD_FAILURE=true и подтвердите поставку.
Stage проходит, production readiness падает; при штатном выполнении скрипт
возвращает A, но сам запуск остаётся FAILED. Проверьте deployment.json,
/version и image ID контейнера. При первой поставке откатываться не к чему.
Ручной возврат после успешного обновления:
python3 scripts/deploy.py rollback

## Ограничения
Это замена контейнера с кратким простоем, не zero-downtime deployment.
Один Docker daemon, один узел, без БД и миграций, без внешнего реестра.
Сохраняется один предыдущий контейнер. Жёсткое завершение процесса/агента
может прервать откат; предусмотрен ручной разбор. Пока /version подтверждает
коммит, полный бинарный состав требует также image ID и манифеста.
TRX архивируется как файл. Он НЕ передаётся в Jenkins junit без конвертации.
Selenium из прошлого практикума можно подключить дополнительным набором,
но он не включён в базовую заготовку CI/CD.
Тег базового образа 10.0 меняется. Перед занятием закрепите одобренный digest
в Dockerfile и сохраните версию SDK, плагины Jenkins и lock-файлы.
Сам по себе lock-файл не обеспечивает побитовую воспроизводимость.

## Очистка
Выполняет преподаватель после проверки LAB_ID. Удаляйте только контейнеры
с меткой ci-lab.owner, относящейся к вашему стенду. Не используйте system prune -a
на общем узле. Сначала сохраните отчёты и предыдущую версию.

## Статус проверки заготовки
В среде подготовки проверен синтаксис Python и выполнены автономные тесты
логики оркестрации с заменой Docker/HTTP. Сборка .NET, Jenkins и Docker
не запускались. Перед занятием обязателен контрольный прогон преподавателя.
