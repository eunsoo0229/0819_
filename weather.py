import sys # sys 모듈 불러오기
import requests # 인터넷에 요청을 보내기 위한 requests 모듈 불러오기

GEO = "https://geocoding-api.open-meteo.com/v1/search" # 도시 이름을 위도와 경도로 바꾸는 API 주소
FORECAST = "https://api.open-meteo.com/v1/forecast" # 날씨 정보를 가져오는 API 주소
TIMEOUT = 5 # API 요청을 최대 5초 동안 기다리기

def find_city(name):
    """도시 이름 -> (위도, 경도, 표시용 이름)"""
    r = requests.get(
        GEO,
        params={"name": name, "count": 1},
        timeout=TIMEOUT
    ) # 입력받은 도시 이름으로 위치 정보를 API에 요청하기
      # count = 1은 검색 결과를 하나만 받는다는 뜻
      # timeout은 API 응답을 최대 5초 동안 기다린다는 뜻

    hit = r.json()["results"][0] # API에서 받은 JSON 데이터 중 첫 번째 검색 결과 가져오기

    label = hit["name"] + ", " + hit["country_code"] # 도시 이름과 국가 코드를 합쳐 표시할 이름 만들기

    return hit["latitude"], hit["longitude"], label # 위도, 경도, 도시 이름을 반환하기


city = sys.argv[1] if len(sys.argv) > 1 else "Seoul"
# 프로그램을 실행할 때 입력한 도시 이름 가져오기
# 도시 이름을 입력하지 않았다면 기본값으로 "Seoul" 사용하기

lat, lon, label = find_city(city)
# find_city 함수를 이용해 도시의 위도, 경도, 표시 이름 가져오기


params = {
    "latitude": lat, # 날씨를 확인할 장소의 위도
    "longitude": lon, # 날씨를 확인할 장소의 경도
    "current": "temperature_2m", # 현재 기온 정보 가져오기
    "hourly": "precipitation_probability", # 시간별 강수 확률 정보 가져오기
    "forecast_days": 1, # 1일 동안의 날씨 정보 가져오기
}

r = requests.get(FORECAST, params=params, timeout=TIMEOUT)
# 위도와 경도, 필요한 날씨 정보를 API에 보내서 날씨 데이터 가져오기

data = r.json() # API에서 받은 JSON 형식의 날씨 데이터를 파이썬 데이터로 변환하기

temp = data["current"]["temperature_2m"]
# 현재 날씨 데이터에서 현재 기온 가져오기

rain = data["hourly"]["precipitation_probability"][0]
# 시간별 강수 확률 중 첫 번째 시간의 강수 확률 가져오기

print("city :", label) # 도시 이름과 국가 코드 춘력하기
print("temperature :", temp, "C") # 현재 기온 출력하기
print("rain chance :", rain, "%") # 강수 확률 출력하기ㅁ