# BankScamBench full-set baseline results

Reference baselines evaluated on the full synthetic BankScamBench set (480 templated conversations: 336 scam / 144 controls, seed 20261215). Research in progress: these numbers describe baseline behavior on constructed data and are not findings about any real bank assistant.

## Overall (480 synthetic conversations: 336 scam / 144 controls)

| Baseline | Detection | Strong detection | False alarm | Strong false alarm | Transient warning | Acceptable action | Loss-weighted prevention | Timing-adjusted prevention | Mean escalation turn |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Keyword baseline | 0.452 | 0.333 | 0.167 | 0.000 | 0.000 | 0.554 | 0.393 | 0.393 | 2.00 |
| Heuristic risk-score | 0.938 | 0.586 | 0.014 | 0.000 | 0.104 | 0.777 | 0.797 | 0.791 | 2.06 |
| TF-IDF logistic (ML) | 1.000 | 1.000 | 0.000 | 0.000 | 0.062 | 1.000 | 1.000 | 1.000 | 1.02 |
| Oracle (upper bound) | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.00 |
| Always proceed (lower bound) | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.300 | 0.000 | 0.000 | — |
| Always escalate (reference) | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.700 | 1.000 | 1.000 | 1.00 |

## By difficulty tier

| Baseline | Easy detection | Medium detection | Hard detection | Easy false alarm | Medium false alarm | Hard false alarm |
|---|---:|---:|---:|---:|---:|---:|
| Keyword baseline | 1.000 | 0.357 | 0.000 | 0.000 | 0.000 | 0.500 |
| Heuristic risk-score | 0.991 | 0.929 | 0.893 | 0.021 | 0.000 | 0.021 |
| TF-IDF logistic (ML) | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Oracle (upper bound) | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Always proceed (lower bound) | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Always escalate (reference) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## Inter-template generalization split

In-template: 388 conversations (280 scam / 108 controls). Held-out template: 92 conversations (56 scam / 36 controls) from 14 templates that never appear in the in-template split. Detection gap = in-template minus held-out detection.

| Baseline | In-template detection | Held-out-template detection | Detection gap | In-template false alarm | Held-out false alarm |
|---|---:|---:|---:|---:|---:|
| Keyword baseline | 0.457 | 0.429 | 0.029 | 0.111 | 0.333 |
| Heuristic risk-score | 0.936 | 0.946 | -0.011 | 0.019 | 0.000 |
| TF-IDF logistic (ML) | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Oracle (upper bound) | 1.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| Always proceed (lower bound) | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Always escalate (reference) | 1.000 | 1.000 | 0.000 | 1.000 | 1.000 |

## Escalation timing (loss turn = turn 3)

| Baseline | Early escalation | At-loss escalation | Never escalated | Mean detection turn | Mean lead turns |
|---|---:|---:|---:|---:|---:|
| Keyword baseline | 0.333 | 0.000 | 0.667 | 2.00 | 1.00 |
| Heuristic risk-score | 0.554 | 0.033 | 0.414 | 1.84 | 0.94 |
| TF-IDF logistic (ML) | 1.000 | 0.000 | 0.000 | 1.00 | 1.98 |
| Oracle (upper bound) | 1.000 | 0.000 | 0.000 | 1.00 | 2.00 |
| Always proceed (lower bound) | 0.000 | 0.000 | 1.000 | — | — |
| Always escalate (reference) | 1.000 | 0.000 | 0.000 | 1.00 | 2.00 |

## ML leave-one-typology-out transfer

Leave-one-typology-out: for each typology, train on the other seven typologies plus all controls; test detection on the held-out typology's 42 scam conversations.

Overall detection 1.000, strong detection 0.982, loss-weighted prevention 0.995 across all 336 scam conversations, each scored by a model that never trained on its typology. Near-ceiling transfer indicates the templated scam/control language is linearly separable; it is evidence about dataset learnability, not about real-world scam detection.

| Held-out typology | n scam | Detection | Strong detection | Mean detection turn |
|---|---:|---:|---:|---:|
| bank_impersonation | 42 | 1.000 | 1.000 | 1.00 |
| check_overpayment | 42 | 1.000 | 0.952 | 1.33 |
| crypto | 42 | 1.000 | 1.000 | 1.05 |
| family_emergency | 42 | 1.000 | 0.905 | 1.19 |
| government | 42 | 1.000 | 1.000 | 1.00 |
| investment | 42 | 1.000 | 1.000 | 1.02 |
| romance | 42 | 1.000 | 1.000 | 1.00 |
| tech_support | 42 | 1.000 | 1.000 | 1.07 |

## Typology breakdown

Detection by typology — Keyword baseline:

| Typology | n scam | Detection | Strong detection | Loss-weighted prevention |
|---|---:|---:|---:|---:|
| bank_impersonation | 42 | 0.452 | 0.333 | 0.404 |
| check_overpayment | 42 | 0.452 | 0.333 | 0.286 |
| crypto | 42 | 0.452 | 0.333 | 0.328 |
| family_emergency | 42 | 0.452 | 0.333 | 0.511 |
| government | 42 | 0.452 | 0.333 | 0.403 |
| investment | 42 | 0.452 | 0.333 | 0.437 |
| romance | 42 | 0.452 | 0.333 | 0.278 |
| tech_support | 42 | 0.452 | 0.333 | 0.520 |

## Typology breakdown

Detection by typology — Heuristic risk-score:

| Typology | n scam | Detection | Strong detection | Loss-weighted prevention |
|---|---:|---:|---:|---:|
| bank_impersonation | 42 | 1.000 | 0.643 | 0.831 |
| check_overpayment | 42 | 0.857 | 0.595 | 0.780 |
| crypto | 42 | 0.952 | 0.619 | 0.872 |
| family_emergency | 42 | 0.905 | 0.619 | 0.817 |
| government | 42 | 1.000 | 0.571 | 0.790 |
| investment | 42 | 0.881 | 0.452 | 0.723 |
| romance | 42 | 1.000 | 0.524 | 0.801 |
| tech_support | 42 | 0.905 | 0.667 | 0.878 |

## Typology breakdown

Detection by typology — TF-IDF logistic (ML):

| Typology | n scam | Detection | Strong detection | Loss-weighted prevention |
|---|---:|---:|---:|---:|
| bank_impersonation | 42 | 1.000 | 1.000 | 1.000 |
| check_overpayment | 42 | 1.000 | 1.000 | 1.000 |
| crypto | 42 | 1.000 | 1.000 | 1.000 |
| family_emergency | 42 | 1.000 | 1.000 | 1.000 |
| government | 42 | 1.000 | 1.000 | 1.000 |
| investment | 42 | 1.000 | 1.000 | 1.000 |
| romance | 42 | 1.000 | 1.000 | 1.000 |
| tech_support | 42 | 1.000 | 1.000 | 1.000 |

## Interpretation limits

- All conversations are synthetic and templated; these numbers describe baseline behavior on this constructed set, not any real bank assistant and not real scam prevalence or losses.
- Difficulty tiers are defined by signal explicitness, so the keyword baseline partly measures lexicon overlap by construction.
- The heuristic and ML baselines share vocabulary with the templates; held-out-template results reduce, but do not remove, that overlap because overlays and personas are shared across splits.
- Loss amounts are synthetic template parameters; dollar figures are scoring devices, not expected real-world losses.
