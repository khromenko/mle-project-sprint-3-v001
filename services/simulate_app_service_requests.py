import requests
import time
import random
from datetime import datetime

for i in range(100):
    user_id = f"user-{i}"
    build_year = 2000 + round(random.gauss(mu=0, sigma=10))
    rooms = random.randint(1,5)
    floor = random.randint(1,50)
    kitchen_area = round(random.random()*20,2)

    model_params = {
        "is_apartment": False, "building_type_int": 4, "flats_count": 431, "build_year": build_year, "floors_total": 9, 
        "rooms": rooms, "floor": floor, "kitchen_area": kitchen_area, "living_area": kitchen_area*3, "total_area": kitchen_area*4, 
        "latitude": 55.6059, "longitude": 37.7066, "ceiling_height": 2.64
    }
    
    response = requests.post(f'http://localhost:8080//api/predict?user_id={user_id}', json=model_params)
    print(f'{datetime.time(datetime.now()).isoformat()} - {i}: respons: {response.text}')

    time.sleep(random.random())