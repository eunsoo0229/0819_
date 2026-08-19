import sys  # 명령줄 인자(도시 이름)를 받기 위해 사용
import requests  # 인터넷에 API 요청을 보내기 위한 모듈

GEO = "https://open-meteo.com"  # 도시 이름 -> 위도/경도 변환 API
FORECAST = "https://open-meteo.com"  # 날씨(기온, 강수확률) API
AIR = "https://open-meteo.com"  # 대기질(PM2.5) API
TIMEOUT = 5  # API 응답을 최대 5초만 기다리고, 그래도 안 오면 포기하고 계속 진행


def find_city(name):
    """도시 이름 -> (위도, 경도, 표시용 이름). 실패하면 None을 반환."""
    try:
        r = requests.get(GEO, params={"name": name, "count": 1}, timeout=TIMEOUT)
        r.raise_for_status()
        results = r.json().get("results")
        if not results:
            return None
        hit = results[0]
        label = hit["name"] + ", " + hit.get("country_code", "")
        return hit["latitude"], hit["longitude"], label
    except requests.exceptions.RequestException as e:
        # 응답이 늦거나(timeout) 실패해도 프로그램을 멈추지 않고 None으로 처리
        print(f"[경고] 위치 조회 실패({name}): {e}", file=sys.stderr)
        return None


def get_weather(lat, lon):
    """현재 기온(temp)과 강수확률(rain)을 가져온다. 실패 시 (None, None)."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",  # 현재 기온
        "hourly": "precipitation_probability",  # 시간별 강수확률 (현재는 강수확률 항목이 없어서 hourly의 0번째=현재 시각 값 사용)
        "forecast_days": 1,
    }
    try:
        r = requests.get(FORECAST, params=params, timeout=TIMEOUT)
        r.raise_for_status()
        data = r.json()
        temp = data["current"]["temperature_2m"]
        rain = data["hourly"]["precipitation_probability"][0]
        return temp, rain
    except requests.exceptions.RequestException as e:
        print(f"[경고] 날씨 조회 실패: {e}", file=sys.stderr)
        return None, None


def get_pm25(lat, lon):
    """현재 PM2.5 농도를 가져온다. 실패 시 None."""
    params = {"latitude": lat, "longitude": lon, "current": "pm2_5"}
    try:
        r = requests.get(AIR, params=params, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()["current"]["pm2_5"]
    except requests.exceptions.RequestException as e:
        print(f"[경고] 대기질 조회 실패: {e}", file=sys.stderr)
        return None


def judge(temp, rain, pm25):
    """기온/강수확률/PM2.5를 종합해서 외출 가능 여부를 한 줄로 판정."""
    bad_reasons = []  # 외출 비추천 사유
    caution_reasons = []  # 주의 사유

    if pm25 is not None:
        if pm25 > 75:
            bad_reasons.append(f"PM2.5 {pm25:.0f} (매우나쁨)")
        elif pm25 > 35:
            caution_reasons.append(f"PM2.5 {pm25:.0f} (나쁨)")

    if rain is not None:
        if rain >= 70:
            bad_reasons.append(f"강수확률 {rain:.0f}%")
        elif rain >= 40:
            caution_reasons.append(f"강수확률 {rain:.0f}%")

    if temp is not None:
        if temp >= 33 or temp <= -10:
            bad_reasons.append(f"기온 {temp:.1f}C")
        elif temp >= 30 or temp <= 0:
            caution_reasons.append(f"기온 {temp:.1f}C")

    if bad_reasons:
        verdict = "외출 비추천"
        reasons = bad_reasons
    elif caution_reasons:
        verdict = "외출 가능(주의)"
        reasons = caution_reasons
    else:
        verdict = "외출하기 좋음"
        reasons = []

    missing = [
        n for n, v in (("기온", temp), ("강수확률", rain), ("PM2.5", pm25)) if v is None
    ]

    parts = []
    if temp is not None:
        parts.append(f"기온 {temp:.1f}C")
    if rain is not None:
        parts.append(f"강수확률 {rain:.0f}%")
    if pm25 is not None:
        parts.append(f"PM2.5 {pm25:.0f}")

    line = verdict
    if parts:
        line += " (" + ", ".join(parts) + ")"
    if reasons:
        line += " - 사유: " + ", ".join(reasons)
    if missing:
        line += " [조회 실패/누락: " + ", ".join(missing) + "]"
    return line


def check_city(name):
    """도시 이름 하나에 대한 최종 한 줄 결과 문자열을 반환."""
    found = find_city(name)
    if found is None:
        return f"{name}: 도시를 찾을 수 없습니다 (또는 위치 조회 실패)"

    lat, lon, label = found

    # 날씨 API와 대기질 API 중 하나가 느리거나 실패해도 서로 영향 없이 각자 진행
    temp, rain = get_weather(lat, lon)
    pm25 = get_pm25(lat, lon)

    return f"[{label}] {judge(temp, rain, pm25)}"


def main():
    cities = sys.argv[1:]  # 명령줄에서 도시 이름들을 받음 (여러 개 가능)
    if not cities:
        cities = ["Seoul"]  # 도시 이름을 입력하지 않으면 기본값 Seoul 사용

    for city in cities:
        print(check_city(city))


if __name__ == "__main__":
    main()
