"""가상 샘플 데이터 (실제 장비 아님)."""
import copy

NAMES = ["IDrive", "Joomla", "KodExplorer", "MediaWiki", "phpMyAdmin", "vtigerCRM", "Web Station", "WordPress"]


def _others(**kw):
    base = {n: {"status": "미설치", "profile": "미확인"} for n in NAMES}
    for k, v in kw.items():
        base[k.replace("_", " ")] = {"status": "설치됨", "profile": v}
    return base


def _base(**over):
    d = {"meta": {"inspector": "", "datetime": "", "note": "", "opinion": "", "sample": True},
         "model": "가상-NAS-01", "dsm": "DSM 7.3 (가상)", "exposure": "공개",
         "web_station": "사용", "webserver": "Nginx + PHP-FPM (가상)",
         "php": [], "calendar": {"status": "미설치", "version": ""},
         "mailstation": {"status": "미설치", "version": ""}, "others": _others()}
    d.update(over)
    return d


SCENARIOS = {
    "혼합 (샘플)": _base(
        php=[{"series": "PHP 8.2", "version": "8.2.34-0150"}, {"series": "PHP 8.3", "version": "8.3.36-0051"},
             {"series": "PHP 8.4", "version": "8.4.27"}],
        calendar={"status": "설치됨", "version": "3.0.4-21435"},
        mailstation={"status": "미확인", "version": ""},
        others=_others(WordPress="PHP 8.2", phpMyAdmin="미확인", **{"Web_Station": "PHP 8.3"})),
    "정상 버전 (샘플)": _base(
        php=[{"series": "PHP 8.3", "version": "8.3.36-0051"}, {"series": "PHP 8.4", "version": "8.4.27-0051"}],
        calendar={"status": "설치됨", "version": "3.0.4-21435"},
        mailstation={"status": "설치됨", "version": "30000002.3.19-20333"},
        others=_others(WordPress="PHP 8.3", **{"Web_Station": "PHP 8.4"})),
    "취약 버전 (샘플)": _base(
        php=[{"series": "PHP 7.3", "version": "7.3.33-0100"}, {"series": "PHP 8.2", "version": "8.2.30-0134"}],
        calendar={"status": "설치됨", "version": "3.0.3-21000"},
        mailstation={"status": "설치됨", "version": "30000002.3.18-20000"},
        others=_others(WordPress="PHP 8.2", Joomla="PHP 7.3")),
    "미확인 (샘플)": _base(
        exposure="미확인", web_station="미확인", php=[],
        calendar={"status": "미확인", "version": ""}, mailstation={"status": "미확인", "version": ""},
        others={n: {"status": "미확인", "profile": "미확인"} for n in NAMES}),
}


def get(name):
    return copy.deepcopy(SCENARIOS[name])
