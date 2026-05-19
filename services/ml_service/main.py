"""FastAPI-приложение для модели предсказания стоимости квартиры."""

from fastapi import FastAPI, Body
from ml_service.model_handler import ModelHandler
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Histogram, Counter
import math

"""
Пример запуска из директории ./services:
uvicorn ml_service.main:app --reload --port 8081 --host 0.0.0.0

Для просмотра документации API и совершения тестовых запросов зайти на http://127.0.0.1:8081/docs
"""

# создаём FastAPI-приложение 
app = FastAPI()

# создаём обработчик запросов для API

# TODO: REVIEW - не самое очевидное присвоение обработчика атрибуту приложения
#              - лучше использовать глобальную переменную или внедрение зависимости.

app.handler = ModelHandler()

# metrics
instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)

predictions = Histogram(
    name="main-app-predictions", 
    documentation="predictions value for flat price histogram",
    buckets=(1e6, 10e6, 20e6, 30e6, 50e6, 100e6, 200e6, math.inf)
    )
prediction_errors = Counter(
    name="main-app-prediction-errors", 
    documentation="prediction errors histogram")

@app.post('/api/predict')
def get_prediction_for_item(user_id: str, model_params: dict):
    """Функция для получения предсказания стоимости квартиры по пользователю.

    Args:

        user_id (str): Идентификатор пользователя.
        model_params (dict): Параметры квартиры для предсказания
        
    Пример запроса
    
        curl -X 'POST' 
            'http://localhost:8081/api/predict?user_id=123' 
            -H 'accept: application/json' 
            -H 'Content-Type: application/json' 
            -d '{"is_apartment": false, "building_type_int": 4, "flats_count": 431, "build_year": 1974, "floors_total": 9, 
                "rooms": 2, "floor": 1, "kitchen_area": 6.300000190734863, "living_area": 30.39999961853028, "total_area": 46.79999923706055, "latitude": 55.60599899291992, 
                "longitude": 37.70668411254883, "ceiling_height": 2.640000104904175}'
    

    Returns:

        dict: Предсказание стоимости квартиры или описание ошибки
        {
            "user_id": user_id, 
            "prediction": y_pred # float                
        }

        или ошибку 

        {
            "error": "error info"
        }
    """
        
    params = {
        'user_id': user_id,
        'model_params': model_params
    }
    result = app.handler.handle_prediction(params)
    
    if result.get('Error'):
        prediction_errors.inc()
    else:
        predictions.observe(result['prediction'])

    # TODO: REVIEW - всегда возвращается HTTP-статус 200 даже при ошибках
    #              - рекоммендую использовать HTTPException 

    return result
        
