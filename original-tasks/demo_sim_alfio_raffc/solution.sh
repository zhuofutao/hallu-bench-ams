#!/bin/bash
set -euo pipefail

python3 - <<'PY'
from pathlib import Path

path = Path("/app/circuits/alfio_raffc/circuit.cir")
lines = path.read_text(encoding="utf-8").splitlines()

start = None
end = None
for idx, line in enumerate(lines):
    stripped = line.strip().lower()
    if stripped.startswith(".subckt alfio_raffc_pin_3"):
        start = idx
    elif stripped.startswith(".ends alfio_raffc_pin_3") and start is not None:
        end = idx
        break

if start is None or end is None:
    raise SystemExit("Could not locate Alfio_RAFFC_Pin_3 subckt")

replacement = [
    ".subckt alfio_raffc_pin_3 gnda vdda vinn vinp vout",
    "EGAIN n1 0 value = {10000*(V(vinp,vinn))}",
    "R1 n1 n2 1",
    "C1 n2 0 1.591549e-4",
    "R2 n2 n3 1",
    "C2 n3 0 3.183099e-9",
    "EOUT vout 0 value = {V(n3)}",
    ".ends Alfio_RAFFC_Pin_3",
]

path.write_text(
    "\n".join(lines[:start] + replacement + lines[end + 1 :]) + "\n",
    encoding="utf-8",
)
PY
