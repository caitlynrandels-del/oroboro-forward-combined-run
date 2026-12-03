# Files not uploaded

These files exist in the local run folder but were not pushed to this repository. Nothing was altered locally.

## Raw run dumps

| path | reason |
|---|---|
| `data/runs/FWD.pkl` | binary pickle, large raw run dump (~171 MB) |
| `data/runs/FWD_events.jsonl.gz` | compressed event log |

## MIDI binaries

The `.mid` files were not uploaded (the GitHub interface used stores text only). The matching `*_states.txt` files and `midi/encoding_summary.json` are included.

| path | reason |
|---|---|
| `midi/big_reservoir_Colorectal_k3_spoff_BASE.mid` | binary |
| `midi/big_reservoir_Colorectal_k3_spoff_SSTAR.mid` | binary |
| `midi/big_reservoir_Colorectal_k3_spoff_SSTAR_STUCK.mid` | binary |
| `midi/cleared_Colorectal_k5_spoff_BASE.mid` | binary |
| `midi/cleared_Colorectal_k5_spoff_SSTAR.mid` | binary |
| `midi/cleared_Colorectal_k5_spoff_SSTAR_STUCK.mid` | binary |
| `midi/contained_Colorectal_k2_spoff_BASE.mid` | binary |
| `midi/contained_Colorectal_k2_spoff_SSTAR.mid` | binary |
| `midi/contained_Colorectal_k2_spoff_SSTAR_STUCK.mid` | binary |

## Predator / carpet stage (pending, to be added later)

A separate predator/carpet-damping stage was still running when this repository was created. Its live outputs were not uploaded and are not part of the main results in this repository.

| path | reason |
|---|---|
| `launcher/logs/forward_pred_runs.log` | live log of the still-running predator/carpet stage; pending, to be added later |

Any other file that was still being written (modified in the last 15 minutes at packaging time) would also have been skipped. The predator *source* and parameter files (`code/predator.py`, `code/run_predator.py`, `code/analyze_predator.py`, `code/preflight_predator.py`, `params/predator.json5`, `params/predator_arms.json5`) and the completed preflight log are included for completeness; they do not contain predator-stage results.

## Notes

- Charts are stored as `.svg` wrappers with the PNG embedded as base64 (the GitHub interface used for this upload stores text files only).
- `launcher/logs/forward_manifest.json` records the completed main-results stages plus a completed predator preflight; it does not include the still-running predator stage.
