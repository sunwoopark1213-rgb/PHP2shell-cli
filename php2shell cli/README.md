# PHP2Shell 점검 시뮬레이터

Synology NAS의 PHP2Shell 취약점(CVE-2026-109618, CVE-2026-109619) 점검 절차를 현장 방문 전에 연습하는 **로컬 전용** 도구입니다.
실제 NAS에 접속하지 않고, 공격·설정 변경 기능도 없습니다. 입력한 정보와 공식 수정 버전 기준만 비교합니다.

## 설치 (Windows)
1. Python 3.10 이상 설치 (설치 시 "Add Python to PATH" 체크)
2. VS Code에서 이 폴더를 열고 터미널에서:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 실행
```
streamlit run app.py
```
브라우저가 열리면 샘플 시나리오(혼합/정상/취약/미확인)를 불러와 시험할 수 있습니다.

## 테스트 (Streamlit 없이도 실행 가능)
```
python -m unittest discover -s tests -v
```

## 구성
- `app.py` 화면(탭 5개) / `core/versions.py` 공식 기준·버전 비교 / `core/assess.py` 판정 / `core/guide.py` 가이드·체크리스트 / `core/report.py` Markdown·CSV / `core/sample.py` 가상 데이터

## 판정 원칙
- 버전은 숫자·빌드 단위로 비교(문자열 비교 안 함). 형식이 다르면(예: upstream `8.2.35`) "수동 확인 필요".
- 입력 안 한 값은 정상으로 처리하지 않음.
- 수정 기준 충족 ≠ 안전. 침해 여부는 로그·프로세스·파일 조사로 별도 판단.
- 공식 기준은 `core/versions.py`의 `BASELINES`에 있으며, **사용 전 Synology-SA-26:14 원문과 재대조**하세요.

## 알려진 제한
- 명령어는 `cat /etc.defaults/VERSION`, `synopkg list` 두 개만 포함(환경별 지원 확인 필요). 나머지는 DSM 웹 화면 절차입니다.
- 패키지 → PHP 연결은 사용자가 고른 PHP 계열로 판정합니다(실제 연결 자동 탐지 없음).
