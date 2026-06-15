# hallu-bench-ams

Single-task AMS circuit-simulation benchmark based on Terminal-Bench.

The repo is trimmed to the pieces needed to run the benchmark:

- `hallu_bench_ams/` for the upstream Terminal-Bench runner
- `original-tasks/demo_sim_alfio_raffc/` for the AMS simulation task
- `external/opensource-analog-circuits/` for the circuit source data
- `external/terminal-bench/` for the vendored upstream reference copy

The task container builds from the repo root, copies the circuit netlist and Sky130
PDK from `external/`, and expects the agent to write `/app/output.json` with the AC
metrics.
