# Engineering decisions

## Where should failures be reproducible?

A browser fixture makes button motion, interruptions and decoys repeatable. The Windows process handles actual OS interactions. Keep the two evidence sets separate. A controlled DOM outcome cannot certify a native click, and a browser clock cannot measure a user's actual speech endpoint by itself.

## Which data can be lost?

Discard a superseded observation when no consumer needs it. Preserve the reference used to make an outstanding prediction until validation finishes. A bounded pending slot still allows an in-flight reference, a current image and encoding buffers. Discard stale proposals by intent revision. Never silently drop an emergency stop.

## When can work begin?

Tentative speech can warm a plan. A finalized, authorized instruction establishes the boundary for execution. Compare early preparation against a no-preparation run for both stable and corrected phrases. Include wasted tokens and delayed correct requests when evaluating the benefit.

## What can the model decide?

A provider proposes a narrow action. The controller owns identifiers, authority, timeouts, target checks and dispatch. A webpage cannot grant permission. Keep the benchmark's private success condition outside the model's input. A shared browser process is a convenience for a supervised demo and offers no strong isolation from modified scripts.

## What counts as fast?

A first correct action and a verified outcome answer different questions. Record both when available. Trace overlapping work as intervals on one timeline. For example, two 100 ms stages overlapping by 70 ms span 130 ms. Removing one stage would save at most 30 ms if the other stage stays put.

## What would justify more complexity?

| Change | Evidence to collect first |
|---|---|
| GPU capture or native extension | Frequent missed capture deadlines plus a profile attributing time to copy, resize or encoding |
| Continuous remote media transport | An end-to-end trace showing avoidable transfer setup on the critical path and informed consent for the outgoing data |
| Extra visual model | A meaningful reduction in wrong targets on held-out layouts after including its latency and cost |
| More concurrent requests | Lower tail latency on a fixed request budget, including superseded and throttled calls |
| Wider application permissions | Independent safety review and verified application-specific postconditions |

For external references, see [research notes](RESEARCH.md).
