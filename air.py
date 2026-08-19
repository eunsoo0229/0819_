import sys
import requests

GEO = "https://geocoding-api.open-meteo.com/v1/search"  # 도시 이름으로 위도/경도 찾는 API 주소
AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"  # 대기질 정보 가져오는 API 주소
TIMEOUT = 5  # API 응답 대기 시간 제한(5초)


def find_city(name):
    """도시 이름을 받아 위도, 경도, 표시용 이름 문자열 반환"""
    # 지오코딩 API에 도시 이름을 담아 데이터 요청
    r = requests.get(GEO, params={"name": name, "count": 1}, timeout=TIMEOUT)
    # 검색 결과 중 가장 첫 번째 도시 정보 추출
    hit = r.json()["results"][0]
    # 위도, 경도, '도시명, 국가코드' 형태의 라벨 반환
    return (
        hit["latitude"],
        hit["longitude"],
        hit["name"] + ", " + hit["country_code"],
    )


# 명령줄 인자가 있으면 해당 도시를 사용하고 없으면 기본값 "Seoul" 사용
city = sys.argv[1] if len(sys.argv) > 1 else "Seoul"
# find_city 함수를 호출하여 도시의 위치 정보와 라벨 가져오기
lat, lon, label = find_city(city)

# 대기질 API에 보낼 파라미터(위도, 경도, 현재 PM2.5 및 PM10 농도 요청) 설정
params = {"latitude": lat, "longitude": lon, "current": "pm2_5,pm10"}
# 대기질 API 호출 후 응답 데이터에서 현재(current) 시점의 수치 데이터만 추출
cur = requests.get(AIR, params=params, timeout=TIMEOUT).json()["current"]
pm25 = cur["pm2_5"]  # 현재 초미세먼지(PM2.5) 농도 저장

# PM2.5 농도에 따라 대기질 등급(GOOD / CAUTION / BAD) 판정
grade = "GOOD" if pm25 <= 15 else ("CAUTION" if pm25 <= 35 else "BAD")

# 최종 결과값들 출력
print("city :", label)  # 조회된 도시와 국가코드 출력
print("pm2.5 :", pm25, "μg/m³")  # 초미세먼지 농도 출력
print("pm10  :", cur["pm10"], "μg/m³")  # 미세먼지 농도 출력
print("grade :", grade)  # 판정된 대기질 등급 출력
