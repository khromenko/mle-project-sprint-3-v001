"""FastAPI-приложение для модели предсказания стоимости квартиры."""

from fastapi import FastAPI, Body
from ml_service.model_handler import ModelHandler

"""
Пример запуска из директории ./services:
uvicorn ml_service.main:app --reload --port 8081 --host 0.0.0.0

Для просмотра документации API и совершения тестовых запросов зайти на http://127.0.0.1:8081/docs

Если используется другой порт, то заменить 8081 на этот порт
"""

# создаём FastAPI-приложение 
app = FastAPI()

# создаём обработчик запросов для API
app.handler = ModelHandler()

@app.post('/api/predict')
def get_prediction_for_item(user_id: str, model_params: dict):
    """Функция для получения предсказания стоимости квартиры по пользователю

    Args:
        \nuser_id (str): Идентификатор пользователя.
        \nmodel_params (dict): Параметры квартиры для предсказания

    Returns:
        dict: Предсказание стоимости квартиры или описание ошибки
    """
        
    params = {
        'user_id': user_id,
        'model_params': model_params
    }
    result = app.handler.handle_prediction(params)
    return result
