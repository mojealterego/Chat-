import unittest

from chatcore.performance import (
    BUDGETS, ThermalStatus, Workload, benchmark_smoke, check_budget,
    measure, performance_report, thermal_decision)


class TestBudzety(unittest.TestCase):
    def test_budzety_modulow_kompletne(self):
        for m in ("czat", "gamebuilder", "appbuilder", "foto",
                  "wideo", "glos", "modele", "rag"):
            self.assertIn(m, BUDGETS)
            b = BUDGETS[m]
            self.assertGreater(b.time_ms, 0)
            self.assertGreater(b.memory_mb, 0)
            self.assertGreater(b.size_mb, 0)

    def test_naruszenie_czasu_pamieci_rozmiaru(self):
        v = check_budget("czat", time_ms=999, memory_mb=999, size_mb=999)
        self.assertEqual(len(v), 3)

    def test_w_budzecie_brak_naruszen(self):
        self.assertEqual(check_budget("czat", 1, 1, 1), [])

    def test_nieznany_modul(self):
        self.assertTrue(check_budget("nie-ma", 1))


class TestTermika(unittest.TestCase):
    def test_none_pozwala_na_wszystko(self):
        for w in Workload:
            self.assertEqual(
                thermal_decision(ThermalStatus.NONE, w).action, "allow")

    def test_severe_pauzuje_ciezkie(self):
        self.assertEqual(thermal_decision(
            ThermalStatus.SEVERE, Workload.HEAVY).action, "pause")
        self.assertEqual(thermal_decision(
            ThermalStatus.SEVERE, Workload.LIGHT).action, "degrade")

    def test_emergency_pauzuje_wszystko(self):
        for w in Workload:
            d = thermal_decision(ThermalStatus.EMERGENCY, w)
            self.assertEqual(d.action, "pause")
            self.assertEqual(d.max_threads, 0)

    def test_headroom_ponad_prog_degraduje(self):
        d = thermal_decision(ThermalStatus.LIGHT, Workload.HEAVY,
                             headroom=1.2)
        self.assertEqual(d.action, "pause")

    def test_nieznany_status_failsafe(self):
        self.assertEqual(ThermalStatus.from_android(99),
                         ThermalStatus.SEVERE)
        self.assertEqual(ThermalStatus.from_android("x"),
                         ThermalStatus.SEVERE)

    def test_moderate_degraduje_inferencje(self):
        d = thermal_decision(ThermalStatus.MODERATE, Workload.HEAVY)
        self.assertEqual(d.action, "degrade")
        self.assertLessEqual(d.max_threads, 2)


class TestBenchmark(unittest.TestCase):
    def test_measure_zwraca_czas_i_pamiec(self):
        m = measure(lambda: sum(range(1000)))
        self.assertGreaterEqual(m["time_ms"], 0)
        self.assertGreaterEqual(m["memory_mb"], 0)

    def test_benchmark_smoke_w_budzetach(self):
        r = benchmark_smoke()
        self.assertEqual(set(r), {"rag", "czat", "integracja"})
        for name, row in r.items():
            self.assertTrue(row["ok"], f"{name}: {row['violations']}")

    def test_raport_wydajnosci(self):
        r = performance_report()
        self.assertTrue(r["benchmark_ok"])
        self.assertIn("SEVERE", r["thermal_policy"])
        self.assertEqual(
            r["thermal_policy"]["SHUTDOWN"]["heavy"], "pause")


if __name__ == "__main__":
    unittest.main()
