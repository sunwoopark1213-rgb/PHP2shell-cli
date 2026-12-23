# PHP2Shell 점검 시뮬레이터

**Python 3.10+ · Streamlit · 로컬 실습**　·　[상세 설명서](php2shell%20cli/README.md)　·　[실습 폴더](php2shell%20cli/)

가상 Synology NAS의 패키지 정보를 입력하고 **버전 비교에서 점검 보고서 작성까지** 연습합니다. 실제 NAS에 접속하거나 설정을 바꾸지 않고 입력값을 저장소에 포함된 기준과 비교합니다.

## 빠른 시작

Windows에서 저장소를 내려받고 최상위 폴더에서 PowerShell을 엽니다. Python이 설치되어 있다면 아래 명령을 한 줄씩 실행하세요.

```powershell
cd "php2shell cli"
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

브라우저에 앱이 열리면 **혼합 (샘플)** 데이터로 시작하세요. 다시 실행할 때는 실습 폴더에서 마지막 줄만 실행하면 됩니다.

## 첫 실습 · 버전이 비어 있는 자산은 어떻게 기록할까요?

| 화면 | 할 일 |
| --- | --- |
| **01 · 자산 입력** | 샘플 시나리오에서 혼합 데이터를 불러오고 버전이 있는 항목과 비어 있는 항목을 구분합니다. |
| **02 · 버전 비교** | 설치 버전과 수정 기준을 대조하고 판정 근거를 읽습니다. |
| **03 · CLI/DSM 가이드** | 추가 정보가 필요할 때 어디에서 확인할지 찾습니다. |
| **04 · 체크리스트** | 확인한 항목만 표시하고 남은 작업을 검토합니다. |
| **05 · 보고서** | Markdown 또는 CSV로 저장하고 미확인 항목이 어떻게 기록됐는지 확인합니다. |

**복습 과제**　정상 샘플과 미확인 샘플로 보고서를 한 번씩 만드세요. 두 결과를 비교하며 어떤 근거가 있어야 점검을 마칠 수 있는지 설명해 보세요.

> [!IMPORTANT]
> 값이 없거나 버전 형식이 달라 비교할 수 없다면 추가 확인이 필요합니다. 수정 기준을 충족해도 침해 여부는 별도로 조사해야 합니다. 실제 점검 전에는 Synology의 최신 보안 공지와 비교 기준을 대조하세요.

## 판정 근거 찾아보기

[가상 데이터](php2shell%20cli/core/sample.py) · [버전 기준](php2shell%20cli/core/versions.py) · [판정 로직](php2shell%20cli/core/assess.py) · [보고서 형식](php2shell%20cli/core/report.py)

---

**실습 시리즈**　 [Nutanix CLI](https://github.com/sunwoopark1213-rgb/nutanix-cli) · [ONTAP CLI](https://github.com/sunwoopark1213-rgb/netapp-cli) · **PHP2Shell** · [인프라 현장 작업](https://github.com/sunwoopark1213-rgb/infra-NOP-cli)
