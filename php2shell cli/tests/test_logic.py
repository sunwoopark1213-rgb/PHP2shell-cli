import unittest
from core import assess as A, report, sample
from core import versions as V


def one(name, ver, st="설치됨"):
    return A.check_version(name, ver, st)


class VersionTests(unittest.TestCase):
    def test_numeric_not_string_compare(self):
        self.assertEqual(V.compare("8.2.100-0171", "8.2.35-0171"), 1)  # 문자열 비교면 오답
        self.assertEqual(V.compare("8.2.35-0099", "8.2.35-0171"), -1)

    def test_php(self):
        self.assertEqual(one("PHP 8.2", "8.2.35-0171").status, A.OK)
        self.assertEqual(one("PHP 8.2", "8.2.35-0172").status, A.OK)
        self.assertEqual(one("PHP 8.2", "8.2.35-0134").status, A.ACTION)
        self.assertEqual(one("PHP 8.4", "8.4.19-0050").status, A.ACTION)

    def test_upstream_not_mixed(self):
        self.assertEqual(one("PHP 8.2", "8.2.35").status, A.MANUAL)
        self.assertEqual(one("PHP 8.2", "8.3.36-0051").status, A.MANUAL)

    def test_php73_and_unknown_series(self):
        self.assertEqual(one("PHP 7.3", "7.3.33-0100").status, A.ACTION)
        self.assertEqual(one("PHP 8.5", "8.5.12").status, A.MANUAL)

    def test_missing_not_ok(self):
        self.assertEqual(one("PHP 8.3", "").status, A.NOINFO)
        self.assertEqual(one("Mail Station", "", "미확인").status, A.NOINFO)
        self.assertEqual(one("Mail Station", "", "미설치").status, A.NA)

    def test_packages(self):
        self.assertEqual(one("Synology Calendar", "3.0.4-21435").status, A.OK)
        self.assertEqual(one("Synology Calendar", "3.0.3-21000").status, A.ACTION)
        self.assertEqual(one("Mail Station", "30000002.3.19-20333").status, A.OK)
        self.assertEqual(one("Mail Station", "30000002.3.18-20000").status, A.ACTION)


class ScenarioTests(unittest.TestCase):
    def run_s(self, name):
        d = sample.get(name)
        r = A.assess_all(d)
        return d, r, A.overall(r, d)

    def test_good(self):
        d, r, o = self.run_s("정상 버전 (샘플)")
        self.assertFalse({x.status for x in r} & {A.ACTION, A.NOINFO, A.MANUAL, A.NOIMPACT})
        self.assertIn("침해 여부는 별도", o)

    def test_vulnerable(self):
        _, r, o = self.run_s("취약 버전 (샘플)")
        self.assertIn("조치 필요", o)
        self.assertEqual({x.item: x.status for x in r}["WordPress"], A.ACTION)

    def test_unknown_never_ok(self):
        _, r, o = self.run_s("미확인 (샘플)")
        self.assertNotIn(A.OK, {x.status for x in r})
        self.assertIn("추가 확인", o)

    def test_mixed_inherit_and_noimpact(self):
        _, r, _ = self.run_s("혼합 (샘플)")
        s = {x.item: x.status for x in r}
        self.assertEqual(s["phpMyAdmin"], A.NOIMPACT)
        self.assertEqual(s["WordPress"], A.ACTION)
        self.assertEqual(s["Web Station"], A.OK)

    def test_report_export(self):
        d, r, o = self.run_s("혼합 (샘플)")
        md = report.to_markdown(d, r, o, {"g": {"x": True}}, "src")
        self.assertIn("가상 샘플", md)
        self.assertIn("조치 필요", report.to_csv(r))


if __name__ == "__main__":
    unittest.main()
