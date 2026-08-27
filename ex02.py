import requests

API_KEY = '79491c17bb16cd3bf02098fa958bae4b'  # 상수(constant)

# url = 'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API key}'

# geo_url = f'http://api.openweathermap.org/geo/1.0/direct?q={city name},{state code},{country code}&limit={limit}&appid={API key}'

# 한국 도시명을 주면 위도, 경도를 반환하는 함수
def get_city_geocode(city):
  geo_url = f'http://api.openweathermap.org/geo/1.0/direct?q={city},kr&appid={API_KEY}'
  res = requests.get(geo_url)
  res.raise_for_status()  # 응답코드가 200이 아니면 이 지점에서 Exception(Error)를 강제로 유발시킨다!!!
  # 이와같이 받으면 data는 list이다!!
  data = res.json()
  return data[0]['lat'], data[0]['lon']


# lat, lon을 주어 해당 지역의 날씨 정보를 반환하는 함수
def get_city_weather(lat, lon):
  url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={API_KEY}'
  res = requests.get(url)
  print(url)
  res.raise_for_status()  # 응답코드가 200이 아니면 이 지점에서 Exception(Error)를 강제로 유발시킨다!!!
  
  data = res.json()
  print(data.keys())
  weather = data['weather'][0]  # weather 변수는 딕셔너리이다!
  print(f"날씨: {weather['main']}")
  print(f"설명: {weather['description']}")
  # 기온: xx 도 <--- try...
  # temp = 


city = input('도시명을 입력하세요 >>> ')
lat, lon = get_city_geocode(city)
print(lat, lon)
get_city_weather(lat, lon)