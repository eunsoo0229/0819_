import requests

URL = "https://open-meteo.com"

# Open-Meteo 예측 API에 보낼 파라미터(위도, 경도, 현재 기온 및 강수량) 설정
params = {
    "latitude": 37.55,  # 서울 인근 위도 좌표
    "longitude": 127.0,  # 서울 인근 경도 좌표
    "current": "temperature_2m,precipitation",  # 현재 기온과 강수량 데이터 요청
}

# 설정한 주소와 파라미터로 최대 5초간 대기하며 GET 요청 보내기
r = requests.get(URL, params=params, timeout=5)

# 서버 응답 상태 코드 출력 (정상 작동 시 200)
print("status code:", r.status_code)

# 요청 성공 여부를 True/False로 출력 (200번대 표준 성공 응답이면 True)
print("ok?     :", r.ok)

# 서버 응답 텍스트(JSON) 중 앞의 60글자만 잘라서 출력
print("first 60ch :", r.text[:60])

