#!/usr/bin/env python3
"""An installation report read on the test bench: the integration's own collector against a profile.

    scripts/bench_report.py <release archive or tree> <profile> <report_core.py> --output FILE
                            [--run N] [--ebusd stock|fork|<binary>] [--enablehex]

Starts the simulated adapter of scripts/busim.py with the profile and ebusd on the release, as
scripts/bench.py does for run N of the profile (its scan mode), waits until the scan has settled,
then runs `standalone()` of the given report_core.py (ha-weishaupt's
custom_components/weishaupt/report_core.py, or the bridge's copy) against ebusd's command port and
writes the report it returns. With --enablehex ebusd is started with `--enablehex`, so that the
requests no definition covers go out as `hex`, as with the add-on option `report_raw_reads`.

What it is for: a report of an installation the workbench has on record, made by the code that
makes users' reports, to test scripts/report_to_profile.py against (tests/data/reports/) and to
see how a report looks for a given bus. Nothing is sent to a real bus: the adapter is simulated.
"""
import argparse
import asyncio
import importlib.util
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bench  # noqa: E402
import busim  # noqa: E402


def load_core(path):
    spec = importlib.util.spec_from_file_location("report_core_under_bench", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("release")
    ap.add_argument("profile")
    ap.add_argument("report_core")
    ap.add_argument("--output", required=True)
    ap.add_argument("--run", type=int, default=1, help="run of the profile whose scan mode ebusd uses (default 1)")
    ap.add_argument("--ebusd", default="stock")
    ap.add_argument("--enablehex", action="store_true")
    ap.add_argument("--gap", type=float, default=0.3, help="seconds between two requests (default 0.3)")
    a = ap.parse_args()
    core = load_core(a.report_core)
    path = a.profile if os.path.exists(a.profile) else os.path.join(bench.PROFILES, a.profile + ".toml")
    with tempfile.TemporaryDirectory() as tmp:
        tree = bench.unpack(a.release, tmp)
        profile = busim.Profile(path, tree, bench.FIXTURES)
        run = profile.doc.get("run", [{}])[a.run - 1]
        adapter = busim.TcpAdapter(profile, "127.0.0.1", 0)
        ebusd = None
        try:
            ebusd = bench.Ebusd(a.ebusd, tree, adapter.port, run.get("scan", ""), extra=["--enablehex"] * a.enablehex)
            if not ebusd.wait_up():
                raise SystemExit("ebusd did not answer on its command port")
            bench.settle(ebusd, {k.lower(): v for k, v in run.get("files", {}).items()})
            report = asyncio.run(core.standalone("127.0.0.1", ebusd.port, a.gap))
        finally:
            if ebusd:
                ebusd.stop()
            adapter.stop()
    with open(a.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
        f.write("\n")
    raw = report["raw"]
    print(f"{a.output}: {raw['sent']} requests sent, raw reads {raw['raw_reads']}, "
          f"{len(raw['devices'])} device(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
