# Инструкции по запуску микросервиса

Выполнение инструкций осуществляется в корневой директории проекта, если не указано иное.

Для доступа к портам, которые открыты на ВМ и подключены к контейнерам необходимо убедиться что включен Port Forwarding (или вручную подключить) в VS Code.

## 1. FastAPI микросервис в виртуальном окружение

Используемая модель для предсказаний представляет собой финальный пайплайн (включающий трансформацию данных и саму модель), собранный по итогу выполнения проекта 2-ого спринта.

Все артефакты модели находятся в MLflow, откуда их надо будет забрать скриптами ниже.
Запуск MLflow сервера осуществляется предварительно согласно инструкциям (и bash-команде) проекта 2-ого спринта - здесь предполоагается, что mlflow-сервер уже запущен.

```yaml
# информация об эксперименте и запуске, в котором сохранена модель
MLFlow experiment:
  - ID: 15
  - name: sprint-2-project-alex-khromenko
  - Artifact Location: s3://s3-student-mle-20260306-f5465b0629-freetrack/Sprint-2/Project/15
  - Run:
    - name: final-pipeline-predictor 
    - ID: baa0c5c830bd45bf8d7587564d3bfe1d
```

### Подготовка окружения
1. Загружаем (вручную) из MLflow (или из S3) в директорию сервиса (./services) файл с python-окружением модели - делаем вручную, т.к. mlflow еще не установлен и окружение (venv) пока не создано.

    - источник: 
    
    <pre>s3://s3-student-mle-20260306-f5465b0629-freetrack/Sprint-2/Project/15/baa0c5c830bd45bf8d7587564d3bfe1d/artifacts/models/requirements.txt</pre>
    
    - назначение: 
    
    <pre>./services/requirements_model_mlflow.txt</pre>

2. Настраиваем python virtual env для рабочей директории проекта (корневая директория репозитория)

    ```bash
    # команды создания виртуального окружения
    python3 -m venv .venv-mle-project-sprint-3
    source .venv-mle-project-sprint-3/bin/activate

    # и установки необходимых библиотек в него 
    # 1 - окружение модели, взятому из MLflow в п.1
    pip install -r ./services/requirements_model_mlflow.txt
    
    # 2 - зависимости для запуска FastApi приложения
    pip install -r ./services/requirements_app.txt
    ```


3. Загрузка модели из MLflow.

    MLflow установле в п.2, поэтому выполняем скриптом.  
    Предварительно прописываем переменные окружения для доступа к S3 в ```.env``` файле (см. также ```Readme.md```)

    ```bash
    export $(cat .env | xargs)
    export MLFLOW_TRACKING_URI='http://localhost:5000'
    export S3_BUCKET_NAME=${S3_BUCKET_NAME}
    export MLFLOW_S3_ENDPOINT_URL=${MLFLOW_S3_ENDPOINT_URL}
    export AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
    export AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}

    mlflow artifacts download \
      --artifact-uri 'runs:/baa0c5c830bd45bf8d7587564d3bfe1d/models' \
      --dst-path ./services/models/sprint-2
    ```

### Запуск сервиса

  ```bash
  # команда перехода в директорию
  cd services

  # команда запуска сервиса с помощью uvicorn
  # TODO ${MAIN_APP_PORT}
  uvicorn ml_service.main:app --reload --port 8081 --host 0.0.0.0
  ```

### Пример запроса к микросервису

  - Вариант 1 - через swagger на странице http://localhost:8081/docs вызвать эндпойнт - /api/predict
  
  - Вариант 2 - через curl

    ```bash
    curl -X 'POST' \
        'http://localhost:8081/api/predict?user_id=123' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{"is_apartment": false, "building_type_int": 4, "flats_count": 431, "build_year": 1974, "floors_total": 9, "rooms": 2, "floor": 1, "kitchen_area": 6.300000190734863, "living_area": 30.39999961853028, "total_area": 46.79999923706055, "latitude": 55.60599899291992, "longitude": 37.70668411254883, "ceiling_height": 2.640000104904175}'
    ```

## 2. FastAPI микросервис в Docker-контейнере

- Docker-файл для создания контейнера - ./services/Dockerfile_ml_service
- ./services/.env - переменные окружения для запуска контейнера (настройки порта)

```bash
# переход в директорию сервиса
cd services

# сборка образа микросервиса 
docker image build . -f Dockerfile_ml_service -t my_app:1

# запуска контейнера с микросервисом
# --it - для интерактивного терминала (возможность CTRL+C для остановки терминала)
# --rm - дл удаления/очистки контейенар после остановки, и повторного запуска с тем же именем
# -p 8080:8081 - сервис будет доступен на порту 8080 внутр ВМ
docker container run -it --rm --name my_app -p 8080:8081 --env-file .env my_app:1 

# принудительная остановка (и удаления контейнера благодаря --rm при запуске)
docker container stop my_app
```

### Пример запроса к микросервису

Варианты запуска тестового запроса остались прежними как и в инструкции к Этапу 1, кроме порта для ВМ - теперь запросы надо отправлять на localhost:8080

  - Вариант 1 - через swagger на странице http://localhost:8080/docs вызвать эндпойнт - /api/predict
  
  - Вариант 2 - через curl

    ```bash
    curl -X 'POST' \
        'http://localhost:8080/api/predict?user_id=123' \
        -H 'accept: application/json' \
        -H 'Content-Type: application/json' \
        -d '{"is_apartment": false, "building_type_int": 4, "flats_count": 431, "build_year": 1974, "floors_total": 9, "rooms": 2, "floor": 1, "kitchen_area": 6.300000190734863, "living_area": 30.39999961853028, "total_area": 46.79999923706055, "latitude": 55.60599899291992, "longitude": 37.70668411254883, "ceiling_height": 2.640000104904175}'
    ```
## 3. Docker compose для микросервиса и системы мониторинга

1. Добавлен инструментатор для FastApi, который предоставляет метрики основного приложения по эндпойнту приложения - /metrics

2. Настроены сервисы в docker compose (docker-compose.yaml):
    - основное приложение - ```main_app```
      - доступно по адресу ```http://localhost:${MAIN_APP_PORT_VM}``` (port 8080 - см. .env)
    - сервис мониторинга - ```prometheus```
      - доступен по адресу ```http://localhost:${PROMETHEUS_PORT_VM}``` (port 9090 - см. .env)
    - сервис дашбордов и просмотра метрик - ```grafana```
      - для того чтобы Grafana получила метрики из Prometheus необходимо добавить data source через административный web ui (```http://localhost:${GRAFANA_PORT_VM}/connections/datasources```) (порт 3000 - см. .env)
        - тип: ```Prometheus```
        - connection: ```http://prometheus:${PROMETHEUS_PORT_VM}``` (9090 - см. .env)



3. Команды сборки и запуска сервисов

    ```bash
    # перехода в директорию сервисов
    cd services

    # cборка и запуска микросервиса в режиме docker compose
    docker compose up --build # с пересборкой образов
    docker compose up # без пересборки образов

    # остановка сервиса
    docker compose stop # без удаления контейнеров
    docker compose down # с удалением контейнеров
    ```

### Пример curl-запроса к микросервису

Запрос сервиса предсказаний (main-app) - полностью аналогичен Этапу 2:

```bash
curl -X 'POST' \
      'http://localhost:8080/api/predict?user_id=123' \
      -H 'accept: application/json' \
      -H 'Content-Type: application/json' \
      -d '{"is_apartment": false, "building_type_int": 4, "flats_count": 431, "build_year": 1974, "floors_total": 9, "rooms": 2, "floor": 1, "kitchen_area": 6.300000190734863, "living_area": 30.39999961853028, "total_area": 46.79999923706055, "latitude": 55.60599899291992, "longitude": 37.70668411254883, "ceiling_height": 2.640000104904175}'
```
Дополнительно появился endpoint для получения метрик - ```/metrics```

```bash
curl -X 'GET' 'http://localhost:8080/metrics'       
```

## 4. Скрипт симуляции нагрузки
Скрипт ```./services/simulate_app_service_requests.py``` генерирует ```100``` запросов со случайной задержкой в интервале (0,1) секунды

```bash
# запуска скрипта генерации запросов
cd services

python simulate_app_service_requests.py
```

Адреса сервисов:
- микросервис: http://localhost:8080
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

### Дашборд мониторинга
Построенный дашборд в Grafana сохранен в dashboard.json, также сделан скриншот - dashboard.jpg, и полное описание панелей мониторинга и метрик в Monitoring.md
