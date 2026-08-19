import json
import requests

URL = "https://api.open-meteo.com/v1/forecast"

# Open-Meteo 예측 API에 보낼 파라미터(위도, 경도, 현재 기온 및 강수량) 설정
params = {
    "latitude": 37.55,  # 서울 인근 위도 좌표
    "longitude": 127.0,  # 서울 인근 경도 좌표
    "current": "temperature_2m,precipitation",  # 현재 기온과 강수량 데이터 요청
}

# 설정한 주소와 파라미터로 최대 5초간 대기하며 겟 요청 보내기
r = requests.get(URL, params=params, timeout=5)
# 서버가 보내온 JSON 응답을 파이썬 딕셔너리로 변환하기
data = r.json()

# 응답 데이터(딕셔너리)의 최상위 키(Key) 목록 출력하기
print("key   :", list(data.keys()))
print("current box:")
# 'current' 키에 해당하는 내부 데이터를 들여쓰기 2칸의 JSON 포맷 문자열로 예쁘게 출력하기
print(json.dumps(data["current"], indent=2))
# 'current' 데이터 안에서 현재 기온 수치만 꺼내와 단위(C)와 함께 출력하기
print("temperature :", data["current"]["temperature_2m"], "C")
