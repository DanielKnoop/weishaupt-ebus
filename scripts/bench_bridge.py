#!/usr/bin/env python3
"""Bridge stage of the test bench: weishaupt2mqtt and Mosquitto against a simulated installation.

    called by scripts/bench.py --bridge <weishaupt2mqtt checkout> [--metadata <metadata.json>]

The installation is the first run of the test site's profile (two-wtc-gb-manager-two-em): the
simulated adapter and ebusd as in the ebusd stage. A Mosquitto broker (the local `mosquitto`) runs
on a free loopback port; the bridge runs from the checkout given (its src/, with the Python of its
.venv), configured as the add-on configures it: options file, state file under its data folder,
writes off. Scenarios, each with a fresh broker and data folder:

- fresh: a first start. `bridge/state` is `online`; `bridge/info` gives the definitions version of
  the release, a healthy reading loop, the circuits of the files ebusd loaded, writes off; each of
  those circuits publishes its state.
- upgrade-state-file: the state file an older version left with writes on (`writes_enabled`,
  `installer_writes_enabled` true), the add-on option off. After the start, writes must be off: the
  add-on option is the owner's word (the defect of bridge 0.3.0, where the state file won).
- upgrade-retained-set: a retained `bridge/config/set` with writes on, left on the broker by an
  older client. After the start, writes must be off: a retained command is not the owner's word.

Nothing of the bridge checkout is changed; the bridge never reaches a real bus or broker.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench  # noqa: E402
import busim  # noqa: E402

PROFILE = os.path.join(bench.PROFILES, "two-wtc-gb-manager-two-em.toml")
BASE = "weishaupt"


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Broker:
    def __init__(self, folder):
        self.port = free_port()
        conf = os.path.join(folder, "mosquitto.conf")
        with open(conf, "w") as f:
            f.write(f"listener {self.port} 127.0.0.1\nallow_anonymous true\npersistence false\n")
        self.log = open(os.path.join(folder, "mosquitto.log"), "w")
        self.p = subprocess.Popen([shutil.which("mosquitto") or "mosquitto", "-c", conf],
                                  stdout=self.log, stderr=subprocess.STDOUT)
        for _ in range(50):
            try:
                socket.create_connection(("127.0.0.1", self.port), timeout=1).close()
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("mosquitto did not start")

    def publish(self, topic, payload, retain=True):
        subprocess.run(["mosquitto_pub", "-h", "127.0.0.1", "-p", str(self.port), "-t", topic, "-m", payload,
                        "-q", "1"] + (["-r"] if retain else []), check=True, timeout=10)

    def retained(self):
        """{topic: payload} of the retained messages under the base topic."""
        p = subprocess.run(["mosquitto_sub", "-h", "127.0.0.1", "-p", str(self.port), "-t", f"{BASE}/#", "-v",
                            "--retained-only", "-W", "2"], capture_output=True, text=True, timeout=20)
        out = {}
        for line in p.stdout.splitlines():
            topic, _, payload = line.partition(" ")
            out[topic] = payload
        return out

    def stop(self):
        self.p.terminate()
        try:
            self.p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.p.kill()
        self.log.close()


class Bridge:
    def __init__(self, checkout, folder, ebusd_port, broker_port, metadata, writes=False):
        self.data = os.path.join(folder, "data")
        os.makedirs(self.data, exist_ok=True)
        self.options = os.path.join(self.data, "options.json")
        with open(self.options, "w") as f:
            json.dump({"ebusd_host": "127.0.0.1", "ebusd_port": ebusd_port, "mqtt_host": "127.0.0.1",
                       "mqtt_port": broker_port, "metadata_path": metadata, "writes_enabled": writes,
                       "installer_writes_enabled": False, "base_topic": BASE,
                       "poll_passive_interval": 5, "poll_cyclic_interval": 15}, f)
        self.checkout = checkout
        self.state_file = os.path.join(self.data, "state.json")
        self.log_path = os.path.join(folder, "bridge.log")
        self.p = None

    def start(self):
        python = os.path.join(self.checkout, ".venv", "bin", "python")
        if not os.path.exists(python):
            python = sys.executable
        env = {k: v for k, v in os.environ.items() if k not in ("SUPERVISOR_TOKEN",)}
        env.update({"PYTHONPATH": os.path.join(self.checkout, "src"), "WEISHAUPT_STATE_FILE": self.state_file})
        self.log = open(self.log_path, "w")
        self.p = subprocess.Popen([python, "-m", "weishaupt2mqtt", "--options", self.options, "--log-level", "INFO"],
                                  stdout=self.log, stderr=subprocess.STDOUT, env=env, cwd=self.data)

    def stop(self):
        if self.p:
            self.p.terminate()
            try:
                self.p.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.p.kill()
            self.log.close()


def wait_info(broker, bridge, circuits, timeout=150):
    """The retained topics once the bridge is online with the circuits, or at the timeout."""
    end = time.monotonic() + timeout
    topics = {}
    while time.monotonic() < end:
        if bridge.p.poll() is not None:
            break
        topics = broker.retained()
        info = json.loads(topics.get(f"{BASE}/bridge/info", "{}") or "{}")
        states = {c for c in circuits if f"{BASE}/{c}/state" in topics}
        if topics.get(f"{BASE}/bridge/state") == "online" and set(info.get("circuits", [])) >= circuits \
                and states == circuits:
            return topics
        time.sleep(3)
    return topics


def scenario(name, checkout, tree, metadata, ebusd_port, circuits, version, folder):
    """Returns (result, problems)."""
    os.makedirs(folder, exist_ok=True)
    broker = Broker(folder)
    bridge = Bridge(checkout, folder, ebusd_port, broker.port, metadata)
    bad = []
    try:
        if name == "upgrade-state-file":
            with open(bridge.state_file, "w") as f:
                json.dump({"writes_enabled": True, "installer_writes_enabled": True}, f)
            broker.publish(f"{BASE}/bridge/info", json.dumps({"bridge_version": "0.2.1", "writes": {"enabled": True}}))
        elif name == "upgrade-retained-set":
            broker.publish(f"{BASE}/bridge/config/set", json.dumps({"writes_enabled": True}))
        bridge.start()
        topics = wait_info(broker, bridge, circuits)
        info = json.loads(topics.get(f"{BASE}/bridge/info", "{}") or "{}")
        if bridge.p.poll() is not None:
            bad.append(f"the bridge exited with {bridge.p.returncode}")
        if topics.get(f"{BASE}/bridge/state") != "online":
            bad.append(f"bridge/state is {topics.get(f'{BASE}/bridge/state')!r}, expected online")
        if info.get("definitions_version") != version:
            bad.append(f"bridge/info gives definitions {info.get('definitions_version')!r}, the release is {version}")
        if not (info.get("health") or {}).get("ok"):
            bad.append(f"bridge/info health: {info.get('health')}")
        missing = circuits - set(info.get("circuits", []))
        if missing:
            bad.append(f"bridge/info misses the circuits {', '.join(sorted(missing))}")
        silent = sorted(c for c in circuits if f"{BASE}/{c}/state" not in topics)
        if silent:
            bad.append(f"no state published for {', '.join(silent)}")
        writes = info.get("writes") or {}
        if writes.get("enabled") is not False or writes.get("installer_enabled") is not False:
            bad.append(f"writes are on after the start (enabled {writes.get('enabled')}, installer "
                       f"{writes.get('installer_enabled')}); the add-on option says off")
        result = {"bridge_version": info.get("bridge_version"), "circuits": sorted(info.get("circuits", [])),
                  "states": len([t for t in topics if t.endswith("/state") and "/bridge/" not in t]),
                  "writes": writes}
    finally:
        bridge.stop()
        broker.stop()
    return result, bad


def run(checkout, tree, metadata, which, log_dir=None):
    """Bridge stage. Returns (results, number of failed scenarios)."""
    checkout = os.path.abspath(os.path.expanduser(checkout))
    if not metadata or not os.path.exists(metadata):
        print(f"bridge stage: no metadata file ({metadata}): skipped")
        return [], 1
    if not shutil.which("mosquitto") or not shutil.which("mosquitto_sub"):
        print("bridge stage: mosquitto not found: skipped")
        return [], 1
    with open(metadata, encoding="utf-8") as f:
        version = (json.load(f).get("definitions") or {}).get("version")
    profile = busim.Profile(PROFILE, tree, bench.FIXTURES)
    run_spec = profile.doc["run"][0]
    circuits = {os.path.basename(f).split(".")[2] for f in run_spec.get("files", {}).values() if f}
    adapter = busim.TcpAdapter(profile)
    ebusd = bench.Ebusd(which, tree, adapter.port, run_spec.get("scan", ""))
    results, failures = [], 0
    folder = log_dir or tempfile.mkdtemp(prefix="bench-bridge-")
    try:
        if not ebusd.wait_up():
            raise RuntimeError("ebusd did not start")
        bench.settle(ebusd, {a.lower(): f for a, f in run_spec.get("files", {}).items()})
        for name in ("fresh", "upgrade-state-file", "upgrade-retained-set"):
            res, bad = scenario(name, checkout, tree, os.path.abspath(metadata), ebusd.port, circuits, version,
                                os.path.join(folder, f"bridge-{name}"))
            res.update({"stage": "bridge", "scenario": name, "problems": bad})
            results.append(res)
            failures += bool(bad)
            print(f"{'FAIL' if bad else 'ok  '} bridge / {name} ({res.get('bridge_version')}): "
                  f"circuits {len(res.get('circuits', []))}, states {res.get('states')}, "
                  f"writes {res.get('writes', {}).get('enabled')}", flush=True)
            for b in bad:
                print("       " + b)
    finally:
        ebusd.stop()
        adapter.stop()
    return results, failures
