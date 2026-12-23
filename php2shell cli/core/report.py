import csv, io
from .assess import LABEL

DISCLAIMER = ("본 결과는 공식 버전 기준과 입력된 구성 정보를 바탕으로 한 점검 보조 결과입니다. "
              "버전 비교만으로 침해 여부를 판정할 수 없으며, 입력되지 않은 정보는 추측하지 않았습니다.")


def to_csv(results):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["구분", "항목", "입력 버전/상태", "공식 수정 기준", "자동 판정", "상세"])
    for r in results:
        w.writerow([r.category, r.item, r.installed, r.required, LABEL[r.status], r.detail])
    return "\ufeff" + buf.getvalue()  # Excel 한글 호환 BOM


def to_markdown(d, results, overall_msg, checks, source_note):
    m = d["meta"]
    L = ["# PHP2Shell 점검 보고서", ""]
    if m.get("sample"):
        L += ["> ⚠️ 가상 샘플 데이터 기반 보고서입니다.", ""]
    L += ["## 1. 점검 개요", f"- 점검자: {m.get('inspector') or '(미입력)'}", f"- 점검 일시: {m.get('datetime') or '(미입력)'}",
          f"- 비고: {m.get('note') or '-'}", f"- 기준 출처: {source_note}", "",
          "## 2. 자산 및 소프트웨어 정보 (입력값)",
          f"- 모델: {d['model'] or '(미입력)'}", f"- DSM: {d['dsm'] or '(미입력)'}", f"- 외부 접근: {d['exposure']}",
          f"- Web Station 사용: {d['web_station']}", f"- 웹 서버/PHP 정보: {d['webserver'] or '(미입력)'}", ""]
    groups = [("3. 패키지별 버전 비교 결과 (자동 판정)", None),
              ("4. 조치 필요 항목", {"action"}),
              ("5. 추가 확인이 필요한 항목", {"manual", "noinfo", "noimpact"})]
    for title, flt in groups:
        L += [f"## {title}"]
        rows = [r for r in results if flt is None or r.status in flt]
        if not rows:
            L.append("- 해당 없음")
        elif flt is None:
            L += ["| 구분 | 항목 | 입력 | 기준 | 판정 | 상세 |", "|---|---|---|---|---|---|"]
            L += [f"| {r.category} | {r.item} | {r.installed} | {r.required} | {LABEL[r.status]} | {r.detail} |" for r in rows]
        else:
            L += [f"- {r.item}: {r.detail}" for r in rows]
        L.append("")
    total = sum(len(v) for v in checks.values())
    done = sum(sum(v.values()) for v in checks.values())
    L += ["## 6. 사후 검증 결과 (체크리스트)", f"- 진행률: {done}/{total} (완료 표시가 취약점 해결을 확정하지 않음)"]
    for g, items in checks.items():
        L += [f"- **{g}**"] + [f"  - [{'x' if ok else ' '}] {t}" for t, ok in items.items()]
    L += ["", "## 7. 미조치 사유 및 후속 작업", m.get("note") or "(미입력)", "",
          "## 8. 전체 판정 및 점검자 의견", f"- 자동 판정: {overall_msg}", f"- 점검자 의견: {m.get('opinion') or '(미입력)'}", "",
          "---", DISCLAIMER]
    return "\n".join(L)
