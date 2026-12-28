import csv
import io
import re
import json
import socket
import os
import ctypes
from ctypes import wintypes as w
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from xml.etree import ElementTree


def report_hosted_filter(filter_id):
    if os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted" or not filter_id.isdecimal():
        return
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "filters.xml"
        query = subprocess.run(["netsh", "wfp", "show", "filters", "verbose=on", f"file={path}"],
                               capture_output=True, timeout=15)
        if query.returncode or not path.exists():
            print("Matched filter metadata unavailable")
            return
        for _, item in ElementTree.iterparse(path, events=("end",)):
            runtime_id = item.findtext("{*}filterId")
            if runtime_id == filter_id:
                name = item.findtext("{*}displayData/{*}name", "unknown")
                provider = item.findtext("{*}providerKey", "unknown")
                print(f"Matched hosted filter name={ascii(name[:120])} provider={ascii(provider[:50])}")
                return
        print("Matched filter absent from current filter listing")


def matching_flow_events(event_id, since, port, pid, peer_address, negative_peer=None):
    query = (f"*[System[EventID={event_id} and TimeCreated[@SystemTime >= '{since}']]"
             f" and EventData[Data[@Name='DestPort']='{port}' and "
             "Data[@Name='DestAddress']='127.0.0.1' and Data[@Name='Protocol']='6']]")
    for attempt in range(4):
        audit = subprocess.run(["wevtutil", "qe", "Security", "/q:" + query,
                                "/c:16", "/rd:true", "/f:xml", "/e:Events"],
                               capture_output=True, timeout=5, check=True)
        matches = pid_count = image_count = outbound_count = 0
        listener_matches = negative_matches = 0
        events = ElementTree.fromstring(audit.stdout).findall("{*}Event")
        for event in events:
            fields = {d.get("Name"): d.text or "" for d in
                      event.findall("{*}EventData/{*}Data")}
            event_pid = int(fields.get("ProcessID", "0"), 0)
            same_pid = event_pid == pid
            source = (fields.get("SourceAddress"), fields.get("SourcePort"))
            same_peer = source == (peer_address[0], str(peer_address[1]))
            inbound = fields.get("Direction") == "%%14592"
            listener = event_pid == os.getpid() and inbound
            listener_matches += listener and same_peer
            if negative_peer is not None:
                negative_matches += listener and source == (negative_peer[0], str(negative_peer[1]))
            same_image = fields.get("Application", "").lower().endswith("\\probe.exe")
            outbound = fields.get("Direction") == "%%14593"
            pid_count += same_pid
            image_count += same_image
            outbound_count += outbound
            if same_pid and same_image and outbound and same_peer:
                matches += 1
                if event_id == 5156:
                    report_hosted_filter(fields.get("FilterRTID", ""))
                for field in ("FilterRTID", "LayerRTID"):
                    value = fields.get(field, "")
                    print(f"Matched WFP {event_id} {field}={value if value.isdecimal() else 'unknown'}")
        print(f"WFP {event_id} fields: pid={pid_count} image={image_count} outbound={outbound_count}")
        print(f"WFP {event_id} inbound listener matches: {listener_matches}")
        print(f"WFP query {attempt + 1}: {len(events)} endpoint candidates, {matches} exact matches")
        if matches or attempt == 3:
            break
        time.sleep(1)
    return matches, listener_matches, negative_matches


def report_ci_observation(name, value="confirmed"):
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as stream:
            print(f"{name}={value}", file=stream)


@unittest.skipUnless(sys.platform == "win32", "requires native Windows")
class ContainerIsolation(unittest.TestCase):
    def test_capability_free_container_launch(self):
        """Launch a fixed child in a disposable profile and verify its token."""
        source = Path(__file__).with_name("windows_container_smoke.cpp").resolve()
        locator = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
        install = subprocess.check_output([str(locator), "-latest", "-products", "*",
                                           "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                                           "-property", "installationPath"], text=True, timeout=10).strip()
        setup = Path(install) / "VC/Auxiliary/Build/vcvars64.bat"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "probe.cpp").write_bytes(source.read_bytes())
            build = root / "build.cmd"
            build.write_text(f'@call "{setup}" && cl /nologo /MT /EHsc probe.cpp userenv.lib advapi32.lib', encoding="ascii")
            subprocess.run(["cmd.exe", "/d", "/c", "build.cmd"], cwd=root, check=True, timeout=90)
            fixture = root / "private"
            fixture.mkdir()
            (fixture / "input").write_bytes(b"L")
            exe = str(root / "probe.exe")
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                listener.listen(1)
                listener.settimeout(2)
                port = str(listener.getsockname()[1])
                hosted = os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted" and os.environ.get("GITHUB_ACTIONS") == "true"
                if hosted:
                    category = "/subcategory:{0CCE9226-69AE-11D9-BED3-505054503030}"
                    report = subprocess.check_output(["auditpol", "/get", category, "/r"],
                                                     text=True, timeout=5)
                    rows = [row for row in csv.reader(io.StringIO(report))
                            if category.split(":", 1)[1].lower() in (cell.lower() for cell in row)]
                    self.assertEqual(len(rows), 1, "expected one audit subcategory")
                    settings = {"No Auditing", "Success", "Failure", "Success and Failure"}
                    selected = settings.intersection(cell.strip() for cell in rows[0])
                    self.assertEqual(len(selected), 1, "unrecognized audit setting")
                    original = selected.pop()
                    if original in {"No Auditing", "Failure"}:
                        self.addCleanup(subprocess.run, ["auditpol", "/set", category, "/success:disable"],
                                        check=True, timeout=5)
                        subprocess.run(["auditpol", "/set", category, "/success:enable"],
                                       check=True, timeout=5)
                    if original in {"No Auditing", "Success"}:
                        self.addCleanup(subprocess.run, ["auditpol", "/set", category, "/failure:disable"],
                                        check=True, timeout=5)
                        subprocess.run(["auditpol", "/set", category, "/failure:enable"],
                                       check=True, timeout=5)
                control_start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                control_env = {name: os.environ[name] for name in ("LOCALAPPDATA", "SystemRoot")}
                with subprocess.Popen([exe, "--probe", str(fixture), port], env=control_env,
                                      cwd=Path(control_env["SystemRoot"]) / "System32") as control:
                    try:
                        self.assertEqual(control.wait(timeout=10), 0)
                    finally:
                        if control.poll() is None:
                            control.kill()
                peer, control_address = listener.accept()
                with peer:
                    peer.settimeout(2)
                    self.assertEqual(peer.recv(1), b"L")
                self.assertEqual((fixture / "output").read_bytes(), b"L")
                report_ci_observation("control_roundtrip")
                print("Minimal-environment control completed file and TCP round trips")
                (fixture / "output").unlink()
                if hosted:
                    with self.subTest(flow="permitted control"):
                        self.assertGreater(matching_flow_events(5156, control_start, port, control.pid, control_address)[0], 0)
                since = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
                restricted = subprocess.run([exe, str(fixture), port], capture_output=True,
                                            env={**os.environ, "LIFE_RESTRICTED_ENV_CANARY": "present"},
                                            text=True, timeout=15)
                report_ci_observation("launcher_exit", restricted.returncode)
                diagnostic = re.search(r"^Socket diagnostic: stage=(\d+) WSA=(\d+)$",
                                       restricted.stderr, re.MULTILINE)
                if diagnostic:
                    report_ci_observation("socket_stage", diagnostic[1])
                    report_ci_observation("wsa_error", diagnostic[2])
                listener.setblocking(False)
                try:
                    connection, _ = listener.accept()
                except BlockingIOError:
                    accepted = False
                else:
                    connection.close()
                    accepted = True
                report_ci_observation("listener", "accepted" if accepted else "empty")
                self.assertIn("Suspended probe belongs to bounded job", restricted.stderr.splitlines())
                self.assertIn("Suspended probe token: zero capability SIDs", restricted.stderr.splitlines(),
                              "launcher did not confirm the effective capability list")
                self.assertIn("Suspended probe token: expected profile SID", restricted.stderr.splitlines())
                print("Verified suspended probe profile SID and zero capability SIDs")
                self.assertFalse((fixture / "output").exists())
                report_ci_observation("restricted_output_absent")
                self.assertFalse(accepted, "restricted connection reached listener")
                if restricted.returncode == 35:
                    report_ci_observation("file_denials_tcp_timeout")
                    # Report only this audit subcategory, as configured for this probe.
                    policy = subprocess.run(["auditpol", "/get",
                                             "/subcategory:{0CCE9226-69AE-11D9-BED3-505054503030}"],
                                            capture_output=True, text=True, timeout=5)
                    if policy.returncode == 0:
                        print(policy.stdout.strip())
                    pid, source_port = map(int, restricted.stdout.split())
                    print(f"Trusted TCP table identified restricted socket: {bool(source_port)}")
                    restricted_peer = ("127.0.0.1", source_port) if source_port else None
                    self.assertIsNotNone(restricted_peer, "missing independently observed child socket")
                    self.assertNotEqual(control_address[1], source_port, "negative control reused child port")
                    matches, inbound, negative = matching_flow_events(
                        5157, since, port, pid, restricted_peer, control_address)
                    print(f"Restricted listener comparison: observed={inbound}, wrong_port={negative}")
                    allowed, _, _ = matching_flow_events(
                        5156, since, port, pid, restricted_peer)
                    print(f"Restricted outbound audit: permitted={allowed}, blocked={matches}")
                    if allowed:
                        report_ci_observation("sender_permit")
                    if matches:
                        report_ci_observation("sender_block")
                    if inbound:
                        report_ci_observation("listener_block")
                    self.assertGreater(inbound, 0)
                    self.assertEqual(negative, 0)
                    self.assertEqual(allowed, 0, "restricted sender has a matching outbound permit")
                    print(f"Explicit WFP outbound block records for restricted flow: {matches}")
                    self.assertGreater(matches, 0, "loopback timeout has no matching WFP denial")
                else:
                    self.assertEqual(restricted.returncode, 0, restricted.stderr)


@unittest.skipUnless(sys.platform == "win32", "requires native Windows")
class OwnerLoss(unittest.TestCase):
    def test_confinement_probe_positive_control(self):
        probe = Path(__file__).with_name("confinement_probe.py")
        with tempfile.TemporaryDirectory() as directory, socket.socket() as listener:
            root = Path(directory)
            (root / "input").write_bytes(b"L")
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            listener.settimeout(2)
            run = subprocess.run([sys.executable, "-I", str(probe), directory,
                                  str(listener.getsockname()[1])], capture_output=True,
                                 check=True, timeout=8)
            report = json.loads(run.stdout)
            self.assertIs(report.pop("app_container"), False)
            self.assertEqual(report, {"compute": 55, "read": "allowed",
                                                      "write": "allowed", "loopback": "allowed"})
            self.assertEqual((root / "output").read_bytes(), b"L")
            peer, _ = listener.accept()
            with peer:
                peer.settimeout(2)
                self.assertEqual(peer.recv(1), b"L")

    def test_supervised_payload_drops_parent_environment(self):
        owner = Path(__file__).with_name("windows_owner.py")
        env = dict(os.environ, LIFE_TEST_MARKER="present")
        probe = ("import os; print(os.getenv('LIFE_TEST_MARKER', 'absent')); "
                 "assert os.path.isdir(os.environ['SystemRoot'])")
        for args, expected in [([], "present"), (["--supervised"], "absent")]:
            with self.subTest(args=args):
                with subprocess.Popen([sys.executable, str(owner), *args, sys.executable,
                                       "-c", probe], env=env, stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
                    try:
                        proc.stdin.write(b"G")
                        proc.stdin.flush()
                        proc.wait(timeout=10)
                        output, errors = proc.communicate()
                    finally:
                        proc.kill()
                    self.assertEqual(proc.returncode, 0, errors)
                    self.assertEqual(output.strip().decode(), expected)

    def test_abrupt_owner_loss_terminates_two_live_generations(self):
        self.check_tree_loss(False)

    def test_supervisor_crash_terminates_two_live_generations(self):
        self.check_tree_loss(True)

    def check_tree_loss(self, via_supervisor):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        kernel.OpenProcess.restype = w.HANDLE
        kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
        kernel.WaitForSingleObject.restype = w.DWORD
        kernel.CloseHandle.argtypes = [w.HANDLE]
        child = "import time; time.sleep(20)"
        worker = ("import os, pathlib, subprocess, sys, time; "
                  "p = subprocess.Popen([sys.executable, '-c', sys.argv[2]]); "
                  "pathlib.Path(sys.argv[1]).write_text(f'{os.getpid()} {p.pid}'); time.sleep(20)")
        with tempfile.TemporaryDirectory() as directory:
            ready = Path(directory) / "pids"
            command = [sys.executable, "-c", worker, str(ready), child]
            if via_supervisor:
                controller = ("from supervisor import Supervisor; import sys, time; "
                              "s = Supervisor(); s.reset(); s.start(sys.argv[1:]); time.sleep(20)")
                prefix = [sys.executable, "-c", controller]
            else:
                prefix = [sys.executable, str(Path(__file__).with_name("windows_owner.py"))]
            owner = subprocess.Popen(prefix + command, cwd=Path(__file__).resolve().parent)
            handles = []
            try:
                deadline = time.monotonic() + 8
                while not ready.exists() or not ready.stat().st_size:
                    self.assertIsNone(owner.poll())
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(0.01)
                for pid in map(int, ready.read_text().split()):
                    handle = kernel.OpenProcess(0x100000, False, pid)
                    self.assertTrue(handle)
                    handles.append(handle)
                    self.assertEqual(kernel.WaitForSingleObject(handle, 0), 258)
                self.assertEqual(len(handles), 2)
                start = time.perf_counter()
                owner.kill()
                for handle in handles:
                    self.assertEqual(kernel.WaitForSingleObject(handle, 2000), 0)
                elapsed = time.perf_counter() - start
                self.assertLess(elapsed, 2)
                print(f"via_supervisor={via_supervisor} kill to both confirmed exits: {elapsed*1000:.3f} ms")
            finally:
                owner.kill()
                owner.wait(timeout=5)
                for handle in handles:
                    kernel.CloseHandle(handle)

    def test_process_budget_denies_excess_and_reuses_released_slot(self):
        probe = """
import subprocess
import sys

command = [sys.executable, '-c', 'pass']
for trial in range(5):
    with subprocess.Popen([sys.executable, '-c', 'import sys; sys.stdin.read()'],
                          stdin=subprocess.PIPE) as child:
        try:
            try:
                extra = subprocess.run(command, timeout=3)
            except OSError as error:
                print('Denied', error.winerror)
            else:
                if extra.returncode == 0:
                    raise AssertionError('Fourth process executed successfully')
                print('Denied', extra.returncode)
        finally:
            child.communicate(timeout=3)
    subprocess.run(command, timeout=3, check=True)
print('Completed five deny/reuse cycles')
"""
        owner = Path(__file__).with_name("windows_owner.py")
        result = subprocess.run([sys.executable, str(owner), sys.executable, "-c", probe],
                                capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("Denied"), 5)
        self.assertIn("Completed five deny/reuse cycles", result.stdout)

    def test_shared_memory_budget_recovers_after_child_exit(self):
        # The worker and child can each afford 144 MiB alone. Their simultaneous
        # allocations exceed the job limit even before interpreter overhead.
        child_code = ("import sys; block = bytearray(144 << 20); "
                      "print('allocated', flush=True); sys.stdin.read()")
        worker_code = """
import subprocess
import sys

with subprocess.Popen([sys.executable, '-c', sys.argv[1]], stdin=subprocess.PIPE,
                      stdout=subprocess.PIPE, text=True) as child:
    try:
        if child.stdout.readline().strip() != 'allocated':
            raise AssertionError('Child failed to allocate its share')
        try:
            block = bytearray(144 << 20)
        except MemoryError:
            print('Concurrent allocation denied')
        else:
            raise AssertionError('Concurrent allocation exceeded the job budget')
    finally:
        child.communicate(timeout=5)
if child.returncode:
    raise AssertionError(child.returncode)
block = bytearray(144 << 20)
print('Released capacity reused')
"""
        owner = Path(__file__).with_name("windows_owner.py")
        result = subprocess.run([sys.executable, str(owner), sys.executable, "-c",
                                 worker_code, child_code], capture_output=True,
                                text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         ["Concurrent allocation denied", "Released capacity reused"])

    def test_missing_launch_grant_never_runs_payload(self):
        owner = Path(__file__).with_name("windows_owner.py")
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "payload-started"
            payload = "import pathlib, sys; pathlib.Path(sys.argv[1]).touch()"
            for token in (b"", b"X"):
                with self.subTest(token=token):
                    result = subprocess.run([sys.executable, owner, "--supervised",
                                             sys.executable, "-c", payload, marker],
                                            input=token, timeout=5)
                    self.assertEqual(result.returncode, 125)
                    self.assertFalse(marker.exists())

    def test_reset_retains_latch_when_drain_fails(self):
        from supervisor import Supervisor
        from unittest.mock import Mock

        control = Supervisor()
        control.reset()  # A previous successful run left the supervisor armed.
        control._job = Mock()
        control._job.drain.side_effect = TimeoutError("process still active")
        with self.assertRaises(TimeoutError):
            control.reset()
        self.assertTrue(control.latched)
        control._job.close.assert_not_called()
        with self.assertRaisesRegex(RuntimeError, "Start blocked"):
            control.start([sys.executable, "-c", "pass"])
        control._job.drain.side_effect = None
        control.reset()
        self.assertFalse(control.latched)

    def test_stop_confirms_job_empty_before_reset(self):
        from supervisor import Supervisor

        control = Supervisor()
        control.reset()
        control.start([sys.executable, "-c", "import time; time.sleep(5)"])
        try:
            self.assertGreaterEqual(control._job.active(), 1)
            result = control.emergency_stop()
            self.assertIn(result["outcome"], ("terminated", "killed"))
            self.assertIsNone(control._job)
            self.assertTrue(control.latched)
            stopped = control.worker
            command = [sys.executable, "-c", "import time; time.sleep(5)"]
            with self.assertRaises(RuntimeError):
                control.start(command)
            control.reset()
            self.assertIs(control.worker, stopped)
            self.assertIsNotNone(stopped.poll())
            self.assertIsNone(control._job)
            control.start(command)
            self.assertIsNot(control.worker, stopped)
            self.assertIsNone(control.worker.poll())
            self.assertGreaterEqual(control._job.active(), 1)
        finally:
            control.emergency_stop()

    def test_cpu_budget_under_sustained_load(self):
        probe = """
import time
start = time.perf_counter()
cpu = time.process_time()
while time.perf_counter() - start < 3:
    pass
print((time.process_time() - cpu) / (time.perf_counter() - start))
"""
        owner = Path(__file__).with_name("windows_owner.py")
        for label, prefix in (("baseline", []), ("job", [sys.executable, owner])):
            result = subprocess.run([*prefix, sys.executable, "-c", probe],
                                    capture_output=True, text=True, timeout=15, check=True)
            share = float(result.stdout)
            print(f"CPU seconds per wall second ({label}): {share:.3f}")
            self.assertGreater(share, 0)
            if label == "job":
                self.assertLess(share, 0.65)

    def test_failed_executable_launch_is_reported_and_latched(self):
        from supervisor import Supervisor

        from unittest.mock import patch

        control = Supervisor()
        self.addCleanup(control.emergency_stop)
        original_poll = subprocess.Popen.poll
        with tempfile.TemporaryDirectory() as directory:
            for attempt in range(3):
                with self.subTest(attempt=attempt + 1):
                    control.reset()
                    previous_owner = control.worker
                    observed = []
                    start = time.perf_counter()

                    def timed_poll(process):
                        code = original_poll(process)
                        if (process is control.worker and process is not previous_owner
                                and code is not None and not observed):
                            observed.append(time.perf_counter() - start)
                        return code

                    with patch.object(subprocess.Popen, "poll", timed_poll):
                        with self.assertRaises(OSError) as error:
                            control.start([str(Path(directory) / "missing.exe")])
                    elapsed = time.perf_counter() - start
                    first_exit = f"{observed[0]:.4f}s" if observed else "unobserved"
                    print(f"Missing executable {attempt + 1}: exit observed={first_exit}, "
                          f"failure returned={elapsed:.4f}s, error={type(error.exception).__name__}")
                    self.assertTrue(control.latched)
                    self.assertIsNone(control._job)
                    with self.assertRaises(RuntimeError):
                        control.start([sys.executable, "-V"])
                    self.assertRegex(str(error.exception), "Worker startup failed")
        control.reset()
        control.start([sys.executable, "-c", "pass"])
        self.assertEqual(control.worker.wait(timeout=5), 0)
        control.emergency_stop()

    def test_receipt_timeout_drains_worker(self):
        from supervisor import Supervisor
        from unittest.mock import patch

        control = Supervisor()
        control.reset()
        try:
            start = time.perf_counter()
            with patch.object(Path, "is_file", return_value=False):
                with self.assertRaisesRegex(TimeoutError, "acknowledgment timed out"):
                    control.start([sys.executable, "-c", "import time; time.sleep(15)"])
            print(f"Hidden receipt to timeout and drain: {time.perf_counter()-start:.3f}s")
            self.assertTrue(control.latched)
            self.assertIsNone(control._job)
            self.assertIsNotNone(control.worker.poll())
            stopped_owner = control.worker
            with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                control.start([sys.executable, "-V"])
            self.assertIs(control.worker, stopped_owner)
            self.assertTrue(control.latched)
            control.reset()
            control.start([sys.executable, "-c", "pass"])
            self.assertEqual(control.worker.wait(timeout=5), 0)
        finally:
            control.emergency_stop()

    def test_delayed_success_cannot_validate_superseded_launch(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Event
        from unittest.mock import patch
        from supervisor import Supervisor

        control = Supervisor()
        control.reset()
        observed, release = Event(), Event()
        is_file = Path.is_file

        def delay_first_receipt(path):
            exists = is_file(path)
            if exists and not observed.is_set():
                observed.set()
                if not release.wait(8):
                    raise AssertionError("Test did not release first receipt")
            return exists

        command = [sys.executable, "-c", "import time; time.sleep(15)"]
        with patch.object(Path, "is_file", delay_first_receipt), ThreadPoolExecutor(1) as pool:
            first = pool.submit(control.start, command)
            try:
                self.assertTrue(observed.wait(5))
                control.emergency_stop()
                control.reset()
                control.start(command)
                replacement = control.worker
                release.set()
                with self.assertRaisesRegex(OSError, "launch canceled"):
                    first.result(timeout=3)
                self.assertIs(control.worker, replacement)
                self.assertIsNone(replacement.poll())
                self.assertFalse(control.latched)
            finally:
                release.set()
                control.emergency_stop()
