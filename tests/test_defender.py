import json, os, random, tempfile, unittest
from defender import events, gate
from defender.nlms import nlms_step, lms_step, predict, train
from defender.pipeline import Defender
from defender.receipts import Ledger


def mse(w, samples):
    return sum((y - predict(w, x)) ** 2 for x, y in samples) / len(samples)


class NLMSTests(unittest.TestCase):
    def test_formula_exact(self):
        w, x, y, mu, eps = [1.0, 2.0], [3.0, 4.0], 5.0, 0.5, 0.1
        new, e = nlms_step(w, x, y, mu, eps)
        e_exp = 5 - 11
        self.assertEqual(e, e_exp)
        k = mu * e_exp / (eps + 25)
        self.assertAlmostEqual(new[0], 1 + k * 3); self.assertAlmostEqual(new[1], 2 + k * 4)

    def test_param_validation(self):
        for mu in (0, 2, -1, 2.5):
            with self.assertRaises(ValueError): nlms_step([0], [1], 1, mu)
        with self.assertRaises(ValueError): nlms_step([0], [1], 1, 1, 0)

    def test_converges(self):
        data = events.to_samples(events.generate(1, 1500))
        before = mse([0.0] * 7, data)
        w = train([0.0] * 7, data, mu=0.5, epochs=3)
        self.assertLess(mse(w, data), before * 0.5)

    def test_noise_free_convergence_to_truth(self):
        rng = random.Random(3); true = [1.5, -2.0, 0.5]
        data = [([a, b, c], sum(t * v for t, v in zip(true, [a, b, c])))
                for a, b, c in ((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(800))]
        w = train([0, 0, 0], data, mu=1.0, epochs=2)
        for a, b in zip(w, true): self.assertAlmostEqual(a, b, places=3)

    def test_feature_rescaling_stability(self):
        base = events.to_samples(events.generate(2, 800))
        scaled = [([v * 100 if i == 1 else v for i, v in enumerate(x)], y) for x, y in base]
        w = train([0.0] * 7, scaled, mu=0.5, epochs=2)
        self.assertLess(mse(w, scaled), 1.0)  # NLMS stays stable
        wl = [0.0] * 7
        for _ in range(2):
            for x, y in scaled:
                wl, _ = lms_step(wl, x, y, 0.1)  # fixed step beyond 2/lambda_max
        self.assertFalse(mse(wl, scaled) < 1e6)  # plain LMS blows up (or goes NaN)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.held = events.generate(11, 1000)
        self.good = train([0.0] * 7, events.to_samples(events.generate(10, 2000)), epochs=3)

    def test_f2_math(self):
        m = gate.metrics(self.good, self.held)
        p, r = m["precision"], m["recall"]
        self.assertAlmostEqual(m["f2"], 5 * p * r / (4 * p + r), places=5)

    def test_rejects_precision_only_regression(self):
        champ = gate.metrics(self.good, self.held)
        m = None
        for shift in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8):  # nudge the bias until precision rises, recall falls
            bad = list(self.good); bad[-1] -= shift
            m = gate.metrics(bad, self.held)
            if m["precision"] >= champ["precision"] and m["recall"] < champ["recall"]:
                break
        self.assertGreaterEqual(m["precision"], max(champ["precision"], 0.6))  # a precision-only gate would approve this
        self.assertLess(m["recall"], champ["recall"])
        ship, reason = gate.decide(m, champ, 0.6)
        self.assertFalse(ship); self.assertIn("recall dropped", reason)

    def test_rejects_low_precision_even_if_recall_holds(self):
        champ = gate.metrics(self.good, self.held)
        loose = list(self.good); loose[-1] += 5
        m = gate.metrics(loose, self.held)
        self.assertGreaterEqual(m["recall"], champ["recall"])
        self.assertFalse(gate.decide(m, champ, 0.9)[0])

    def test_promotes_equal_or_better(self):
        champ = gate.metrics(self.good, self.held)
        self.assertTrue(gate.decide(champ, champ, 0.6)[0])


class LedgerTests(unittest.TestCase):
    def test_pipeline_logs_every_candidate_and_chain(self):
        path = os.path.join(tempfile.mkdtemp(), "ledger.jsonl")
        held = events.generate(21, 800)
        d = Defender(Ledger(path), held)
        good = train([0.0] * 7, events.to_samples(events.generate(20, 1500)), epochs=3)
        bad = list(good); bad[-1] -= 1.2
        e1, e2 = d.consider(good), d.consider(bad)
        self.assertEqual((e1["status"], e2["status"]), ("promoted", "rejected"))
        self.assertEqual(d.champion, good)  # champion preserved
        self.assertEqual(e2["champion_hash"], e1["hash"])
        self.assertEqual(len(d.ledger.entries), 3)
        self.assertTrue(d.ledger.verify())
        again = Ledger(path)  # additive file reload
        self.assertEqual(again.entries, d.ledger.entries); self.assertTrue(again.verify())

    def test_tamper_detected(self):
        l = Ledger()
        l.append("baseline", [0.0], {}, "a"); l.append("rejected", [1.0], {}, "b")
        l.entries[0]["reason"] = "edited"
        self.assertFalse(l.verify())
        l2 = Ledger(); l2.append("baseline", [0.0], {}, "a"); l2.append("rejected", [1.0], {}, "b")
        del l2.entries[0]
        self.assertFalse(l2.verify())

    def test_deterministic_events(self):
        self.assertEqual(events.generate(5, 50), events.generate(5, 50))
        self.assertNotEqual(events.generate(5, 50), events.generate(6, 50))
        classes = {c for _, c, _ in events.generate(5, 500)}
        self.assertEqual(classes, {0, 1, 2})


if __name__ == "__main__":
    unittest.main()
