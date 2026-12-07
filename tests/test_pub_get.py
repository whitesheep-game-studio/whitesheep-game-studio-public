import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pub_get.sh"
FAKE_FLUTTER = """#!/usr/bin/env bash
{
  echo "args=$*"
  echo "key=${FLUTTER_SHARED_DEPLOY_KEY:-}"
  echo "socket=${SSH_AUTH_SOCK:-}"
  echo "pid=${SSH_AGENT_PID:-}"
  echo "rewrite=${GIT_CONFIG_VALUE_0:-}"
  if [[ -n "${SSH_AUTH_SOCK:-}" ]]; then ssh-add -l >/dev/null && echo loaded=yes; fi
} > "$RECORD"
exit "${FAKE_EXIT:-0}"
"""


@unittest.skipUnless(shutil.which("ssh-agent") and shutil.which("bash"), "needs OpenSSH and bash")
class PubGetTests(unittest.TestCase):
    def run_script(self, key, exit_code=0):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            flutter = root / "flutter"
            flutter.write_text(FAKE_FLUTTER)
            flutter.chmod(0o755)
            env = {
                "PATH": f"{root}{os.pathsep}{os.environ['PATH']}",
                "RECORD": str(root / "record"),
                "FAKE_EXIT": str(exit_code),
                "FLUTTER_SHARED_DEPLOY_KEY": key,
            }
            result = subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True, timeout=60)
            record = root / "record"
            lines = record.read_text().splitlines() if record.exists() else []
            return result, dict(line.split("=", 1) for line in lines)

    def throwaway_key(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "key"
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(path)], check=True)
            return path.read_text().strip()

    def assert_agent_stopped(self, record):
        with self.assertRaises(ProcessLookupError):
            os.kill(int(record["pid"]), 0)

    def test_without_key_runs_plain_pub_get(self):
        result, record = self.run_script("")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record["args"], "pub get --enforce-lockfile")
        self.assertEqual((record["socket"], record["rewrite"]), ("", ""))

    def test_key_is_loaded_only_in_agent_and_removed(self):
        key = self.throwaway_key()
        result, record = self.run_script(key)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(record["key"], "")
        self.assertEqual(record["loaded"], "yes")
        self.assertEqual(record["rewrite"], "https://github.com/whitesheep-game-studio/flutter-shared.git")
        self.assertNotIn(key.splitlines()[1], result.stdout + result.stderr)
        self.assert_agent_stopped(record)
        self.assertFalse(Path(record["socket"]).exists())

    def test_failure_keeps_exit_code_and_stops_agent(self):
        result, record = self.run_script(self.throwaway_key(), exit_code=65)
        self.assertEqual(result.returncode, 65, result.stderr)
        self.assert_agent_stopped(record)

    def test_malformed_key_fails_before_pub_get(self):
        result, record = self.run_script("not a key")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(record, {})


if __name__ == "__main__":
    unittest.main()
