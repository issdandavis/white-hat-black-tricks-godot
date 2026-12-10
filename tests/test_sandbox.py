import unittest
from campus_os import sandbox
from campus_os.vfs import FakeFS, ConsentError


class SandboxTests(unittest.TestCase):
    def test_runs_allowed_code(self):
        r = sandbox.run_code("import math\ndef f(x):\n    return math.sqrt(x)", "f", [81])
        self.assertTrue(r["ok"]); self.assertEqual(r["result"], 9.0)

    def test_blocks_forbidden_imports(self):
        for src in ["import os", "import subprocess", "import socket", "from os import path",
                    "import sys", "import importlib", "import ctypes", "import io", "import os.path"]:
            r = sandbox.run_code(src)
            self.assertFalse(r["ok"], src); self.assertEqual(r["error"], "policy")

    def test_blocks_open_exec_eval_and_dunders(self):
        for src in ["open('/etc/passwd')", "exec('1')", "eval('1')", "x = ().__class__",
                    "__import__('os')", "getattr(1,'real')", "'{0.__class__}'.format(1)",
                    "class A: pass", "type(1)"]:
            self.assertFalse(sandbox.run_code(src)["ok"], src)

    def test_module_proxy_hides_submodules(self):
        r = sandbox.run_code("import collections\ndef f():\n    return collections.sys", "f")
        self.assertFalse(r["ok"])

    def test_timeout(self):
        r = sandbox.run_code("while True:\n    pass", timeout=1)
        self.assertEqual(r["error"], "timeout")

    def test_runtime_error_reported(self):
        r = sandbox.run_code("def f():\n    return 1/0", "f")
        self.assertEqual(r["error"], "runtime")

    def test_missing_entry_and_nonjson(self):
        self.assertFalse(sandbox.run_code("x = 1", "f")["ok"])
        self.assertFalse(sandbox.run_code("def f():\n    return {1,2}", "f")["ok"])

    def test_stdout_captured(self):
        r = sandbox.run_code("print('hi')")
        self.assertEqual(r["stdout"], "hi\n")


class VfsTests(unittest.TestCase):
    def test_consent_token_required_and_logged(self):
        fs = FakeFS({"/a/b.txt": "x", "/c/d.txt": "y"})
        with self.assertRaises(ConsentError):
            fs.read("/a/b.txt", None)
        t = fs.grant("/a")
        self.assertEqual(fs.read("/a/b.txt", t), "x")
        with self.assertRaises(ConsentError):
            fs.read("/c/d.txt", t)
        with self.assertRaises(ConsentError):
            fs.read("/a/../c/d.txt", t)
        with self.assertRaises(ConsentError):
            fs.write("/a/b.txt", "z", t)  # read-only
        fs.revoke(t)
        with self.assertRaises(ConsentError):
            fs.read("/a/b.txt", t)
        self.assertEqual(fs.receipt()["entries"], len(fs.log))
        self.assertTrue(any(not e["ok"] for e in fs.log))


if __name__ == "__main__":
    unittest.main()
