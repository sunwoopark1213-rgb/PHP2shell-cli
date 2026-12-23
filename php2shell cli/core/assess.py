"""판정 로직. 입력되지 않은 값은 절대 정상으로 처리하지 않는다."""
from dataclasses import dataclass
from . import versions as V

OK, ACTION, MANUAL, NOINFO, NOIMPACT, NA = "ok", "action", "manual", "noinfo", "noimpact", "na"
LABEL = {
    OK: "🟢 수정 기준 충족", ACTION: "🔴 조치 필요", MANUAL: "🟡 수동 확인 필요",
    NOINFO: "⚪ 정보 미확인", NOIMPACT: "🔵 영향 대상 미확인", NA: "➖ 해당 없음(미설치)",
}
OTHER_PKGS = ["IDrive", "Joomla", "KodExplorer", "MediaWiki", "phpMyAdmin", "vtigerCRM", "Web Station", "WordPress"]
PROFILE_OPTIONS = ["미확인", "PHP 미사용"] + V.PHP_SERIES


@dataclass
class Result:
    category: str
    item: str
    installed: str
    required: str
    status: str
    detail: str


def check_version(name, installed, status_in="설치됨"):
    req = V.BASELINES.get(name)
    req_txt = "수정 버전 없음(EOL)" if (name in V.BASELINES and req is None) else (req or "공식 기준 없음")
    cat = "PHP" if name.startswith("PHP") else "패키지"
    inst = (installed or "").strip()
    if status_in == "미설치":
        return Result(cat, name, "-", req_txt, NA, "미설치로 입력됨")
    if status_in != "설치됨":
        return Result(cat, name, inst or "-", req_txt, NOINFO, "설치 여부를 확인하지 못함")
    if name not in V.BASELINES:
        return Result(cat, name, inst or "-", req_txt, MANUAL, "공식 기준에 없는 항목입니다. 추측으로 기준을 추가하지 않습니다.")
    if req is None:
        return Result(cat, name, inst or "-", req_txt, ACTION, "수정 버전이 없습니다. 지원되는 PHP로 전환 필요")
    if not inst:
        return Result(cat, name, "-", req_txt, NOINFO, "설치 버전이 입력되지 않음")
    if V.parse(inst) is None:
        return Result(cat, name, inst, req_txt, MANUAL,
                      "'버전-빌드' 형식이 아닙니다. PHP upstream 버전(예: 8.2.35)과 Synology 빌드 번호를 혼용하지 마세요.")
    if name.startswith("PHP") and V.series_of(inst) != name:
        return Result(cat, name, inst, req_txt, MANUAL, f"계열 불일치: 입력 버전은 {V.series_of(inst)} 계열입니다.")
    c = V.compare(inst, req)
    if c is None:
        return Result(cat, name, inst, req_txt, MANUAL, "버전 구성요소 수가 달라 자동 비교 불가")
    if c >= 0:
        return Result(cat, name, inst, req_txt, OK, "공식 수정 기준 이상 (실제 서비스 연결·침해 여부는 별도 확인)")
    return Result(cat, name, inst, req_txt, ACTION, "공식 수정 기준 미만")


def assess_all(d):
    res, php_by_series = [], {}
    for row in d.get("php", []):
        series = (row.get("series") or "").strip()
        if not series:
            continue
        r = check_version(series, row.get("version", ""))
        php_by_series[series] = r
        res.append(r)
    if not php_by_series:
        res.append(Result("PHP", "PHP 패키지", "-", "-", NOINFO, "설치된 PHP 패키지가 입력되지 않음"))
    for key, name in (("calendar", "Synology Calendar"), ("mailstation", "Mail Station")):
        e = d.get(key, {})
        res.append(check_version(name, e.get("version", ""), e.get("status", "미확인")))
    for name in OTHER_PKGS:
        e = d.get("others", {}).get(name, {"status": "미확인", "profile": "미확인"})
        st_in, prof = e.get("status", "미확인"), e.get("profile", "미확인")
        C = "PHP 의존 패키지"
        if st_in == "미설치":
            res.append(Result(C, name, "-", "-", NA, "미설치로 입력됨")); continue
        if st_in != "설치됨":
            res.append(Result(C, name, "-", "-", NOINFO, "설치 여부를 확인하지 못함")); continue
        if prof == "미확인":
            res.append(Result(C, name, "설치됨", "-", NOIMPACT, "연결된 PHP 프로파일/런타임을 확인하지 못함")); continue
        if prof == "PHP 미사용":
            res.append(Result(C, name, "설치됨", "-", MANUAL, "PHP 미사용으로 입력됨. 컨테이너·별도 런타임 여부 재확인")); continue
        base = php_by_series.get(prof)
        if base is None:
            res.append(Result(C, name, f"{prof} 연결", "-", NOINFO, f"{prof} 설치 정보가 PHP 목록에 없음")); continue
        res.append(Result(C, name, f"{prof} 연결", base.required, base.status, f"연결 PHP 판정 상속: {base.detail}"))
    return res


def overall(res, d):
    sts = {r.status for r in res}
    exposed = d.get("exposure") == "공개"
    if ACTION in sts:
        msg = "🔴 조치 필요" + (" — 외부 공개 장비이므로 우선 처리 권장" if exposed else "")
    elif sts & {MANUAL, NOINFO, NOIMPACT}:
        msg = "🟡 추가 확인 필요 (확정 불가)"
    else:
        msg = "🟢 입력된 항목은 수정 기준 충족 (침해 여부는 별도 조사 필요)"
    if d.get("exposure") == "미확인":
        msg += " · 외부 접근 여부 미확인"
    return msg
