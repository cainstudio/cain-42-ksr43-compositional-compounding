# KSR-43 — response-identifiable compounding chain

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## Result
The static features are identical across mission kinds. The kind is revealed only
by the response to a two-sided probe. The chain acquires one routing component per
generation and is scored on the **same fixed final suite** every generation.

| Generation | Mechanism | Final-suite score |
|---|---|---:|
| G0 | static global rule | 0.313 |
| G1 | probe(breadth/depth) | 0.482 |
| G2 | + two-stage | 0.552 |
| G3 | + restart | **0.703** |
| oracle | per-mission best | 0.762 |

The best fixed **global mechanism** is 0.482. The chain reaches **0.703**:
**+0.221** at the final generation, **+0.1296** paired over generations.

## Decision-grade descendant tests
| Contrast | Mean diff | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
| G1 vs G0 | +0.0708 | [0.0549, 0.0868] | 0.0228 | CONFIRMED |
| G2 vs G1 | +0.1551 | [0.1260, 0.1843] | 0.0417 | CONFIRMED |
| G3 vs G2 | −0.0060 | [−0.0216, 0.0097] | 0.0224 | INCONCLUSIVE (saturation) |

## Gates
| Gate | Status |
|---|---|
| G0 response-identifiable substrate | PASS |
| G1 specialization | PASS |
| G2 shared budget | PASS |
| G3 inheritance | PASS |
| G4 recursive improvement | PASS (two consecutive descendant wins) |
| G5a level over best fixed | PASS (+0.221 final; +0.1296 paired) |
| G5b compounding | PASS (two decision-grade steps, then saturation) |
| G6 generalization | PASS within the constructed world (8 salts, fixed final suite) |
| G7 independent reproduction | BLOCKED (0) |

## What this is, and is not
This is **compositional mechanism acquisition**: the chain inherits a selection
mechanism and adds one response-driven routing component per generation. It is
not open-ended program invention, not AGI, not established RSI, and not Level E.
External reproduction is 0. The declared 3-level space saturates at G3; the next
step is a new mission kind/operator (e.g., an ensemble) to extend the frontier.
