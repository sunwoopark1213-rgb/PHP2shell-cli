import pandas as pd
import streamlit as st
from core import assess, guide, report, sample, versions as V

st.set_page_config(page_title="PHP2Shell 점검 시뮬레이터", layout="wide")
ss = st.session_state
if "data" not in ss:
    ss.data, ss.rev, ss.checks = sample.get("혼합 (샘플)"), 0, {}
d, rev = ss.data, ss.rev
k = lambda n: f"{n}_{rev}"  # 샘플 불러올 때 위젯 초기화용 키
INST = ["설치됨", "미설치", "미확인"]

st.title("🛡️ PHP2Shell 취약점 점검 시뮬레이터")
st.caption("CVE-2026-109618 / CVE-2026-109619 · 로컬 전용 · NAS 접속·공격·설정 변경 기능 없음")
top = st.container()
if d["meta"].get("sample"):
    st.warning("현재 **가상 샘플 데이터**입니다. 실제 장비 정보를 입력하면 샘플 표시가 해제됩니다.")

t1, t2, t3, t4, t5 = st.tabs(["자산 입력", "버전 비교", "CLI/DSM 가이드", "체크리스트", "보고서"])

with t1:
    c = st.columns([2, 1])
    sc = c[0].selectbox("샘플 시나리오", list(sample.SCENARIOS))
    if c[1].button("샘플 불러오기", use_container_width=True):
        ss.data, ss.rev, ss.checks = sample.get(sc), rev + 1, {}
        st.rerun()
    m = d["meta"]
    a, b, e = st.columns(3)
    d["model"] = a.text_input("NAS 모델명", d["model"], key=k("model"))
    d["dsm"] = b.text_input("DSM 버전", d["dsm"], key=k("dsm"))
    d["exposure"] = e.selectbox("외부 접근 여부", ["공개", "내부 전용", "미확인"],
                                ["공개", "내부 전용", "미확인"].index(d["exposure"]), key=k("exp"))
    a, b, e = st.columns(3)
    d["web_station"] = a.selectbox("Web Station 사용", ["사용", "미사용", "미확인"],
                                   ["사용", "미사용", "미확인"].index(d["web_station"]), key=k("ws"))
    d["webserver"] = b.text_input("웹 서버/PHP 실행 방식", d["webserver"], key=k("wsv"))
    m["inspector"] = e.text_input("점검자", m["inspector"], key=k("insp"))
    a, b = st.columns(2)
    m["datetime"] = a.text_input("점검 일시", m["datetime"], key=k("dt"))
    m["note"] = b.text_input("비고 / 미조치 사유", m["note"], key=k("note"))

    st.subheader("설치된 PHP 패키지 (행 추가/삭제 가능)")
    st.caption("버전은 패키지 센터의 **전체 빌드 번호**(예: 8.2.35-0171)를 입력하세요.")
    df = st.data_editor(pd.DataFrame(d["php"], columns=["series", "version"]), num_rows="dynamic", key=k("php"),
                        column_config={"series": st.column_config.SelectboxColumn("PHP 계열", options=V.PHP_SERIES),
                                       "version": st.column_config.TextColumn("버전-빌드")})
    d["php"] = df.fillna("").to_dict("records")

    st.subheader("Calendar / Mail Station")
    for key, label in (("calendar", "Synology Calendar"), ("mailstation", "Mail Station")):
        a, b = st.columns(2)
        d[key]["status"] = a.selectbox(f"{label} 설치 여부", INST, INST.index(d[key]["status"]), key=k(key + "s"))
        d[key]["version"] = b.text_input(f"{label} 버전", d[key]["version"], key=k(key + "v"))

    st.subheader("기타 PHP 의존 패키지")
    for n in assess.OTHER_PKGS:
        o = d["others"][n]
        a, b = st.columns(2)
        o["status"] = a.selectbox(f"{n} 설치 여부", INST, INST.index(o["status"]), key=k(n + "s"))
        o["profile"] = b.selectbox(f"{n} 연결 PHP", assess.PROFILE_OPTIONS,
                                   assess.PROFILE_OPTIONS.index(o["profile"]), key=k(n + "p"))
    if any([d["model"], m["inspector"]]) and not d["model"].startswith("가상"):
        m["sample"] = False

results = assess.assess_all(d)
overall = assess.overall(results, d)

with top:
    s = st.columns(4)
    s[0].metric("대상", d["model"] or "(미입력)")
    s[1].metric("DSM", d["dsm"] or "(미입력)")
    s[2].metric("외부 접근", d["exposure"])
    s[3].metric("🔴 조치 필요", sum(r.status == assess.ACTION for r in results))
    st.info(f"**전체 판정:** {overall}")

with t2:
    st.caption(f"기준 출처: {V.SOURCE_NOTE}  \n{V.SOURCE_URL}")
    st.dataframe(pd.DataFrame([{"구분": r.category, "항목": r.item, "입력": r.installed, "공식 기준": r.required,
                                "판정": assess.LABEL[r.status], "상세": r.detail} for r in results]),
                 use_container_width=True, hide_index=True)
    st.caption("수정 기준 충족은 NAS 전체의 안전을 뜻하지 않습니다. 침해 여부는 로그·프로세스·파일 조사로 별도 판단합니다.")

with t3:
    st.info(guide.CMD_WARN)
    for g in guide.GUIDE:
        with st.expander(g["title"]):
            st.markdown(f"**확인 목적:** {g['purpose']}  \n**권장 인터페이스:** {g['iface']}")
            st.markdown("**절차**\n" + "\n".join(f"{i}. {x}" for i, x in enumerate(g["steps"], 1)))
            if g["cmd"]:
                st.code(g["cmd"], language="bash")
            st.markdown(f"**정상 상태:** {g['normal']}  \n**이상 시 조치:** {g['fail']}  \n**주의:** {g['caution']}")

with t4:
    checks = {}
    for grp, items in guide.CHECKLIST.items():
        st.markdown(f"**{grp}**")
        checks[grp] = {t: st.checkbox(t, key=k(f"{grp}{t}")) for t in items}
    tot = sum(len(v) for v in checks.values()); done = sum(sum(v.values()) for v in checks.values())
    st.progress(done / tot, text=f"진행률 {done}/{tot}")
    st.caption("체크 완료가 취약점 해결을 자동 확정하지 않습니다.")

with t5:
    d["meta"]["opinion"] = st.text_area("점검자 의견", d["meta"]["opinion"], key=k("op"))
    md = report.to_markdown(d, results, overall, checks, V.SOURCE_NOTE)
    c = st.columns(2)
    c[0].download_button("Markdown 저장", md, "php2shell_report.md", "text/markdown", use_container_width=True)
    c[1].download_button("CSV 저장", report.to_csv(results), "php2shell_report.csv", "text/csv", use_container_width=True)
    st.markdown(md)
