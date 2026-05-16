# Цель проекта
Вывести готовую модель для оценки цен на недвижимость в продакшен. 

## Окружение
- Адрес репозитория GitHub
<pre>
    - https://github.com/khromenko/mle-project-sprint-3-v001
</pre>
- Персональная БД (в том числе хранилище MLflow)

В этом проекте не используется, приводится справочно, если например потребуется запускать MLflow-сервер отсюда.

<pre>
    - host=rc1b-uh7kdmcx67eomesf.mdb.yandexcloud.net
    - port=6432
    - name=playground_mle_20260306_f5465b0629
    - user=mle_20260306_f5465b0629_freetrack
    - password=<...>
</pre>    
- S3-хранилище

Отсюда загружаем артефакты (обученную модель) проекта 2-ого спринта
<pre>
    - MLFLOW_S3_ENDPOINT_URL=https://storage.yandexcloud.net
    - S3_BUCKET_NAME=/s3-student-mle-20260306-f5465b0629-freetrack/Sprint-2/Project
</pre>

## Инициализация проекта и python-venv

```bash
git clone https://github.com/khromenko/mle-project-sprint-3-v001.git
cd mle-project-sprint-3-v001
```

## Дальнешие инструкции
Дальнейшие инструеции по этапам реализации проекта описаны в файле ```./Instructions.md```
