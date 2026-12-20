# 전자날씨알림

reTerminal E1002 컬러 전자잉크(800x480) 날씨 대시보드.

GitHub Actions가 1시간마다 `generate.py`를 실행해 `weather.png`를 갱신합니다.
기기는 이 이미지를 받아 표시하고 딥슬립합니다.

- 구성: 어제/오늘 최고·최저 비교 + 옷차림 한 줄 + 7일 예보
- 데이터: Open-Meteo (API 키 불필요)
- 위치 좌표는 저장소 Secrets의 `LAT`, `LON`으로 설정합니다.
