# CarFor

Сравнение разгона автомобиля с места до 100 км/ч в заводской конфигурации и после доработок.
На главной странице выберите Mazda → MX-5 Miata → модификацию. В каталоге две версии Sport 2021 года для США с мягкой крышей, двигателем Skyactiv-G 2.0 и задним приводом. Карточка показывает массу и мощность выбранной машины.

Данные взяты из [брошюры Mazda USA, раздел MX-5 Miata Sport](https://www.mazdausa.com/siteassets/pdf/brochures/2021/mx-5-miata/2021-mx-5-miata-brochure.pdf#page=21). Для обеих версий указано 181 hp на двигателе. Масса с механикой — 2341 lb, с автоматом — 2403 lb. При переводе использованы 0,745699872 кВт/hp и 0,45359237 кг/lb. Передаточные числа и главные пары взяты из той же таблицы. КПД, обороты трогания и время переключения — предварительные оценки для будущего симулятора.

## Запуск в Windows

Установите Python 3.12 с Python Launcher и Git. В PowerShell выполните:

```powershell
git clone https://github.com/Klaus-Klinghammer/CarFor.git
cd CarFor
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn carfor.main:app --reload
```

Команды запуска выполняются из корня репозитория. При установленном Python 3.9 можно заменить `py -3.12` на `py -3.9`.

Откройте [главную страницу](http://127.0.0.1:8000/) или [документацию API](http://127.0.0.1:8000/docs).
Для остановки нажмите Ctrl+C. Файл `carfor.db` создаётся в текущей папке. Переменная среды `CARFOR_DB_PATH` позволяет выбрать другой путь.

## Проверка

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

После миграции `/health` возвращает HTTP 200, статус `ok` и ревизию базы. Если база недоступна или миграция ещё не применена, ответ имеет код 503. Тесты используют временную базу SQLite. GitHub Actions запускает их на Windows для PR в `develop`.

### Если pip сообщает об ошибке пути к сертификатам

Если в Windows задан путь к отсутствующему файлу CA и pip сообщает `invalid path`, в текущем сеансе PowerShell можно использовать сертификаты из созданного окружения. Выполните команды после создания `.venv`, затем повторите установку зависимостей.

```powershell
$env:REQUESTS_CA_BUNDLE = (Resolve-Path .venv\Lib\site-packages\pip\_vendor\certifi\cacert.pem).Path
$env:PIP_CERT = $env:REQUESTS_CA_BUNDLE
```
