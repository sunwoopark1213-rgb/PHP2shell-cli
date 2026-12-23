"""공식 수정 기준과 버전 비교. Synology 패키지 빌드 번호 기준이며 PHP upstream 버전과 혼용하지 않는다."""
import re

SOURCE_URL = "https://www.synology.com/ko-kr/security/advisory/Synology_SA_26_14"
SOURCE_NOTE = "Synology-SA-26:14 (통합 보고서 기준 2026-10-27). 배포/현장 사용 전 공식 권고문과 재대조하세요."

# None = 수정 버전 없음(EOL)
BASELINES = {
    "Synology Calendar": "3.0.4-21435",
    "Mail Station": "30000002.3.19-20333",
    "PHP 7.3": None,
    "PHP 7.4": "7.4.33-0131",
    "PHP 8.0": "8.0.30-0122",
    "PHP 8.1": "8.1.34-0120",
    "PHP 8.2": "8.2.35-0171",
    "PHP 8.3": "8.3.36-0051",
    "PHP 8.4": "8.4.27-0051",
}
PHP_SERIES = [k for k in BASELINES if k.startswith("PHP")]

_RE = re.compile(r"(\d+(?:\.\d+)+)-(\d+)")


def parse(v):
    """'8.2.35-0171' -> ((8,2,35), 171). 형식이 다르면 None (예: upstream '8.2.35')."""
    m = _RE.fullmatch((v or "").strip())
    if not m:
        return None
    return tuple(int(x) for x in m.group(1).split(".")), int(m.group(2))


def compare(installed, required):
    """-1/0/1, 비교 불가 시 None. 문자열 비교는 쓰지 않는다."""
    a, b = parse(installed), parse(required)
    if a is None or b is None or len(a[0]) != len(b[0]):
        return None
    return (a > b) - (a < b)


def series_of(version):
    p = parse(version)
    return f"PHP {p[0][0]}.{p[0][1]}" if p and len(p[0]) >= 2 else None
