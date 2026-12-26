#!/usr/bin/env python3
"""Independent cross-check for Blood Ties.

A second implementation in Python of the render. It runs the
Blood binary against the court's Blood Mock (the recorded
fixture), against a denying policy, and against the live XRPL
testnet node with a control this script fetches itself. The
fixture account is quiet, so the live lines must match the
control exactly, row for row; the witness ledger may advance
between the two reads and is not compared.

Usage: python3 ties.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_ties")
PORT = 8914
NODE = "http://s.altnet.rippletest.net:51234/"
HOLDER = "rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT"
ISSUER = "rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU"


def ties_lines(result):
    out = []
    for ln in result["lines"]:
        out.append(
            f"TIES peer={ln['account']} currency={ln['currency']} balance={ln['balance']} "
            f"limit={ln['limit']} limit_peer={ln['limit_peer']} "
            f"quality_in={ln['quality_in']} quality_out={ln['quality_out']} "
            f"no_ripple={str(ln.get('no_ripple', False)).lower()} "
            f"no_ripple_peer={str(ln.get('no_ripple_peer', False)).lower()}")
    out.append(f"TIES_TOTAL lines={len(result['lines'])}")
    return out


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def lines_of(account, peer=None):
    params = {"account": account, "ledger_index": "validated"}
    if peer:
        params["peer"] = peer
    return rpc({"method": "account_lines", "params": [params]})["result"]


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 ties.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-lines.json")))
    want = ties_lines(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-lines.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", HOLDER, "-", lab_url])
        lines = proc.stdout.splitlines()
        rec_idx = recorded["result"].get("ledger_current_index") or recorded["result"].get("ledger_index")
        ok = (proc.returncode == 0 and lines[:-1] == want
              and kv(lines[-1]).get("ledger_index") == str(rec_idx))
        results.append(report("lab fixture ties", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", HOLDER, "-", lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    control = lines_of(HOLDER)
    proc = run_spell(["fixtures/policy-testnet.txt", HOLDER])
    lines = proc.stdout.splitlines()
    ctl_idx = control.get("ledger_current_index") or control.get("ledger_index")
    ok = (proc.returncode == 0 and lines[:-1] == ties_lines(control)
          and abs(int(kv(lines[-1])["ledger_index"]) - ctl_idx) <= 2)
    results.append(report("live testnet ties", ok, f"stdout={proc.stdout!r}"))

    control = lines_of(HOLDER, ISSUER)
    proc = run_spell(["fixtures/policy-testnet.txt", HOLDER, ISSUER])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and lines[:-1] == ties_lines(control) and len(control["lines"]) == 1
    results.append(report("live peer-narrowed ties", ok, f"stdout={proc.stdout!r}"))

    ghost_control = lines_of("r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML")
    proc = run_spell(["fixtures/policy-testnet.txt", "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML"])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and lines[:-1] == ties_lines(ghost_control)
    results.append(report("live line-less account", ok, f"stdout={proc.stdout!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
