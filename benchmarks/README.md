# Reproduction guide

These are challenge-board experiments, with a 180 ms synthetic utterance and a pixel-based validation gate. They do not measure microphone recognition, desktop dispatch, cross-application control or an arbitrary website. The board is generated locally. Motion and faults follow elapsed time, so faster agents may commit before a disturbance. See the events to distinguish avoidance from recovery.

## Primary run

From the project root, Python 3.12 on Windows.

~~~powershell
python -m benchmarks.runner --profile smoke --out benchmarks/repeat
python -m benchmarks.chart benchmarks/repeat
python -m benchmarks.runner --analyse benchmarks/repeat
python -m unittest benchmarks.test_runner
~~~

The default destination is benchmarks/results, used by the dashboard. Use a new output folder for additional runs because the runner writes a fresh dataset. Smoke covers one trial per cell, standard 30 and extended 100. Override with --trials. Use --modes sequential,full --scenarios move --seed 42 to isolate a comparison. The seed controls layout and target. Times depend on scheduling. One trial per cell is a functional smoke check and does not estimate a distribution.

Every block shares the same scenario, target, seed, configured delay, speed and decoy count. The runner shuffles both blocks and mode order. All attempts, including failures, appear in the CSV. Instrumentation runs in every mode. No preliminary warm-up or cache reset occurs. Interpret the first call in each process as a possible cold start. No repeatability is implied for network conditions or provider routing.

| Comparison | What changes |
| --- | --- |
| Sequential → concurrent | Periodic latest-frame capture and use of the first completed command instead of waiting for stream completion. These changes are bundled. |
| Concurrent → speculative | Planning can begin at 35 ms, with a commit barrier at 180 ms. |
| Speculative → full | A unique pixel patch can relocate a shifted target locally. |
| Hybrid | A dedicated local matcher bypasses the provider. Keep this separate. |

In offline mode the first four paths use the same deterministic pixel matcher. The configured 500 ms wait represents time to a complete command. The delay challenge adds 250 ms. Waiting through stream completion adds 25% of that modeled delay. The expected 125 ms difference on a static board is imposed by this workload. It says nothing about the actual remaining response time of an external model. CPU work, scheduling, rendering, validation, retries and time until verification are measured. Frames are board samples and may reuse unchanged pixel buffers. The matcher knows the button grid and glyph templates. This tests coordination within a constrained fixture.

## Six-process contention run

~~~powershell
python -m benchmarks.stress
~~~

The stress command does not use paid inference. It runs six Python subprocesses at once. Each runs the standard profile for two distinct scenarios, all five modes, seeds 42 through 71, a 500 ms simulated delay and a 30 Hz target. Each lane writes 300 trials to its own temporary directory. The merger validates all 1,800 distinct scenario, mode and seed combinations before publishing the summary in benchmarks/extended. This directory is the contention dataset, distinct from the CLI extended profile. The temporary directories are discarded when the coordinator exits.

| Lane | Challenges |
| --- | --- |
| 0 | static, move |
| 1 | decoy, overlay |
| 2 | interrupt, flood |
| 3 | delay, stale |
| 4 | noise, injection |
| 5 | recovery, switch |

Lanes have staggered starts and finish independently. Machine load changes during the test, and other work can compete for CPU. Rows are grouped by lane in the merge, retaining within-lane execution order. Trial identifiers are reassigned for uniqueness. Do not interpret the merged sequence as a global timeline. No process affinity, host isolation or OS-level input is used. Different scenarios in different lanes are confounded with scheduling. Compare modes within a scenario. Confidence intervals do not account for correlations caused by shared load. This is a stress test of the fixture, distinct from both the smoke check and live evaluation.

## Live opt-in

A live run sends generated challenge images and target instructions to the provider. It still uses synthetic speech. Review the model, provider pricing and chosen limits before running this paid example. Provide OPENAI_API_KEY securely in the process environment. Use the same REFLEX_MODEL throughout and note its value alongside the run.

~~~powershell
python -m benchmarks.runner --live --modes sequential,full --scenarios static --trials 1 --max-requests 6 --out benchmarks/live-pair
~~~

The runner reserves three requests per selected trial before admission. The provider's separate process cap REFLEX_MAX_REQUESTS defaults to 20. Keep the plan within both limits. Calls that hit a cap can cause failed trials. Request counts in the CSV count planner starts and include cancelled work, not confirmed billable provider requests. Do not use request count as a billing figure. Only the delay challenge injects the configured wait into the live path.

## Reading the files

- manifest.json records the environment, source hashes, inputs and planned exposure. Changes to source after a run are detectable by comparing SHA-256 hashes.
- raw_results.csv links each attempt to a paired block. Latency is time after the scheduled speech endpoint to dispatch of the correct click. The verification field uses the same origin through board-side outcome checking. Wall time covers the entire call. Additional counters are in extra_json.
- traces.jsonl records lane events and elapsed milliseconds. The final execution event describes the outcome. No PNG frames or audio are persisted.
- summary.json provides mean, sample standard deviation, linearly interpolated percentiles, success fraction with nominal Wilson 95% interval, sub-second share across all attempts, and counters. Missing timings are null. Tail estimates with small samples are descriptive.
- ablations.json compares within-block mutual successes. The median savings and change of medians answer different questions. It reports 2,000 seeded bootstrap resamples of paired savings only with at least ten matched successes. Negative savings indicate regressions. Always inspect success counts, which can differ between modes.
- comparison.md and latency.svg present the same evidence as a table and a two-mode chart. Timing differences alone do not establish accuracy or safety.

## Source checkpoint

The recorded runs used engine.py with SHA-256 e3bb9f32b99bc02c7664a5ba30add1ac7efa21a1c22dfe4f8b64eb8e3ea26457. The next revision added support for more than three decoys. Both experimental plans used two. For a byte-identical engine in a disposable clean checkout with LF line endings, apply the included reverse patch using `git apply benchmarks/measured-engine.patch`. Verify the file hash against manifest.json before replaying. The patch only covers that decoy change.

For a descriptive view of the complete task mix run `python -m benchmarks.overview benchmarks/results` or `python -m benchmarks.overview benchmarks/extended`. The pooled quantile is taken across individual successful trials, without averaging scenario medians. Use the scenario tables for interpretation.
