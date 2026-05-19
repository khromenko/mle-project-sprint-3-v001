"""Класс ModelHandler - обрабатывает API-запросы на предсказание модели стоимости квартир"""

import mlflow.pyfunc
import os
import traceback
import pandas as pd

class ModelHandler:
    """Класс ModelHandler - обрабатывает запрос к модели и возвращает предсказание стоимости квартир."""

    def __init__(self):
        """Инициализация обработчика."""

        # working directory must be must be inside ./services
        print(f'__init__() - current working directory = {os.getcwd()}')

        self.errors = []

        # типы параметров запроса для проверки
        self.param_types = {
            "user_id": str,
            "model_params": dict
        }

        # необходимые параметры для предсказаний модели
        self.required_model_params = [
            {"name": "is_apartment", "type": bool}, 
            {"name": "building_type_int", "type": int}, 
            {"name": "flats_count", "type": int}, 
            {"name": "build_year", "type": int}, 
            {"name": "floors_total", "type": int}, 
            {"name": "rooms", "type": int}, 
            {"name": "floor", "type": int}, 
            {"name": "kitchen_area", "type": float}, 
            {"name": "living_area", "type": float}, 
            {"name": "total_area", "type": float}, 
            {"name": "latitude", "type": float}, 
            {"name": "longitude", "type": float}, 
            {"name": "ceiling_height", "type": float}
        ]        

        try:
            # TODO: REVIEW - жесткий путь к модели
            #              - рекоммендую выносить пути в переменные окружения

            self.model_path = "./models/sprint-2/models"
            self.__load_model(model_path=self.model_path)
    
        except Exception as e:
            self.__add_error(f'Load model failed: {e}')        
            self.__print_exception(e)

            raise e

    def __add_error(self, err: str):
        self.errors.append(err)
        print('ERROR:', err)

    def __print_exception(self, exc: Exception):
        print(f"error_details :\n{traceback.format_exc()}")

    def __load_model(self, model_path: str):
        """Загрузка обученной модель из проекта Спринта 2.
        Args:
            model_path (str): Путь до модели.
        """
        
        print('__load_model() loading model from:', model_path)

        # Load model as a PyFuncModel.
        loaded_model = mlflow.pyfunc.load_model(model_path)
        self.model = loaded_model            

        print(f'model loaded = {self.model}')
        

    def _predict(self, model_input: pd.DataFrame) -> float:
        """Предсказание стоимости квартиры.

        Args:
            model_input (pd.DataFrame): Параметры для модели.

        Returns:
            float - вероятность оттока от 0 до 1
        """
        print(f'\n-> _predict() model_input:\n{model_input}')

        try:
            y_pred = self.model.predict(model_input)[0].round(2)
        except Exception as e:
            self.__add_error(f'Model failed to predict: {e}')  
            self.__print_exception(e)
        else:
            return y_pred
        
        #TODO: REVIEW - Рекомендую либо выбрасывать исключение, либо явно возвращать None и проверять на None в handle_prediction.
        
    def _check_required_query_params(self, query_params: dict) -> bool:
        """Проверка параметров запроса на наличие обязательного набора параметров.
        
        Args:
            query_params (dict): Параметры запроса.
        Returns:
            bool: True - если есть нужные параметры, False - иначе
        """

        #TODO: REVIEW - нужно использовать модуль logging 
        print(f'\n-> check_required_query_params() query_params={query_params}')

        # ваш код здесь
        if "user_id" not in query_params:
            self.__add_error(f'query params validation failed: "user_id" is missing')
            return False
        if "model_params" not in query_params:
            self.__add_error(f'query params validation failed: "model_params" is missing')
            return False
        
        if not isinstance(query_params['user_id'], self.param_types['user_id']):
            self.__add_error(f'query params validation failed: "user_id" type mismatch (expected - {self.param_types["user_id"]}, received - {type(query_params["user_id"])})')
            return False
        
        if not isinstance(query_params['model_params'], self.param_types['model_params']):
            self.__add_error(f'query params validation failed: "model_params" type mismatch (expected - {self.param_types["model_params"]}, received - {type(query_params["model_params"])})')
            return False
        
        return True
    
    def _check_required_model_params(self, model_params: dict) -> bool:
        """Проверка параметров модели на наличие обязательного набора и их типов.
        
        Args:
        model_params (dict): Параметры квартиры для предсказания.
        
        Returns:
            - bool: True - если есть нужные параметры, False - иначе
        """
        
        print(f'\n-> _check_required_model_params() model_params: {model_params}')
        
        validation_failed = False
        for model_param in self.required_model_params:
            param_name = model_param['name']
            param_value = model_params.get(param_name)
            
            print(f'check model param: {param_name} - {param_value}')
                  
            if param_value is None:
                validation_failed = True
                self.__add_error(f"validation model params failed: required param [{param_name}] is missing")
            else:
                param_type = model_param['type']
                if not isinstance(param_value, param_type):
                    validation_failed = True
                    self.__add_error(f"validation model params failed: required param [{param_name}] type mismatch (expected {param_type}, received: {type(param_value)})")
           
        return not validation_failed
    
    def validate_params(self, params: dict) -> bool:
        """Валидация запроса.

        Args:
        params (dict): Словарь параметров запроса.

        Returns:
            - bool: True - если есть нужные параметры, False - иначе
        """
        print(f'\n-> validate_params() params: {params}')

        if self._check_required_query_params(params):
            print("_check_required_query_params() - ok")
        else:
            print("_check_required_query_params() - fail")
            return False
    
        if self._check_required_model_params(params["model_params"]):
            print("_check_required_model_params() - ok")
        else:
            print("_check_required_model_params() - fail")
            return False
        return True
        
    def handle_prediction(self, params: dict) -> dict:
        """Главная точка входа для обработка API-запросов выполнения предсказания стоимости квартиры.

        Args:
            **params** (dict): Словарь параметров запроса.
            params = {
                "user_id": str,
                "model_params": dict
            }           
            **model_params** = [
                {"name": "is_apartment", "type": bool}, 
                {"name": "building_type_int", "type": int}, 
                {"name": "flats_count", "type": int}, 
                {"name": "build_year", "type": int}, 
                {"name": "floors_total", "type": int}, 
                {"name": "rooms", "type": int}, 
                {"name": "floor", "type": int}, 
                {"name": "kitchen_area", "type": float}, 
                {"name": "living_area", "type": float}, 
                {"name": "total_area", "type": float}, 
                {"name": "latitude", "type": float}, 
                {"name": "longitude", "type": float}, 
                {"name": "ceiling_height", "type": float}
            ]

        Returns:
            dict: Словарь, содержащий результат выполнения запроса 
            {
                "user_id": user_id, 
                "prediction": y_pred # float                
            }
            или ошибку 
            {
                "error": "error info"
            }
        """
        print('\n-> handle_prediction()')

        self.errors = []

        print(f"query params:\n{params}")

        try:       
            if self.validate_params(params):
                model_params = params["model_params"]
                user_id = params["user_id"]
                
                input = pd.DataFrame.from_dict([model_params]) # [] to prevent index error for one object
                predicted_price  = self._predict(input)
                response = {
                    "user_id": user_id, 
                    "prediction": predicted_price                    
                }
        except Exception as e:
            self.__add_error(f"Error while handling request: {e}")
            self.__print_exception(e)
            
        if len(self.errors) > 0:
            response = {"Error": f"got errors in request processing: {self.errors}"}

        # TODO: REVIEW - есть риск неопределенной переменной response
        #              - рекомендую явно инициализировать Response = None в начале метода

        print(f"response: {response}")
        return response

### ---------- Проверка

if __name__ == "__main__":

    # создаём тестовый запрос
    features = [
        "is_apartment",
        "building_type_int",
        "flats_count",
        "build_year",
        "floors_total",
        "rooms",
        "floor",
        "kitchen_area",
        "living_area",
        "total_area",
        "latitude",
        "longitude",
        "ceiling_height"
    ]
    values = [
        False,
        4,
        431,
        1974,
        9,
        2,
        1,
        6.300000190734863,
        30.39999961853028,
        46.79999923706055,
        55.60599899291992,
        37.70668411254883,
        2.640000104904175
    ]
    model_params = dict(zip(features,values))

    handler = ModelHandler()

    params = {
        "user_id": '122',
        "model_params": model_params        
    }    

    # делаем тестовый запрос
    response = handler.handle_prediction(params)
