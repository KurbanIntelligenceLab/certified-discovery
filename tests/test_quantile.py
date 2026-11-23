"""Normal quantile used for every interval: correct sign and accuracy at every confidence level,
including levels outside the lookup table (a sign error there was reported in review)."""
import math

import numpy as np
import pytest

from certdisc.core import Z_TABLE, _z, classical_ci, ppi_mean_ci, required_budget

LEVELS = [0.5, 0.3, 0.2, 0.1, 0.05, 0.049, 0.04, 0.02, 0.01, 0.005, 0.001, 1e-4, 1e-6]


def test_quantile_inverts_the_normal_cdf_at_every_level():
    for alpha in LEVELS:
        z = _z(alpha)
        assert z > 0
        assert abs(0.5 * math.erfc(-z / math.sqrt(2.0)) - (1 - alpha / 2)) < 1e-12


def test_quantile_is_monotone_and_matches_the_table():
    zs = [_z(a) for a in LEVELS]
    assert all(zs[i] < zs[i + 1] for i in range(len(zs) - 1))
    for conf, z in Z_TABLE.items():
        assert _z(round(1 - conf, 10)) == pytest.approx(z, abs=1e-12)
    assert _z(0.02) == pytest.approx(2.3263478740408408, abs=1e-9)   # 98 percent, outside the table


def test_intervals_are_ordered_and_widen_with_confidence():
    y = np.array([1.0] * 20 + [0.0] * 20)
    f = np.linspace(0.0, 1.0, 40)
    prev = 0.0
    for alpha in (0.10, 0.05, 0.02, 0.01, 0.001):
        ci = classical_ci(y, alpha=alpha)
        assert ci.lower < ci.upper
        assert ci.width > prev
        prev = ci.width
        pi = ppi_mean_ci(y, f, np.concatenate([f, f]), alpha=alpha)
        assert pi.lower < pi.upper


def test_budget_rule_grows_with_confidence():
    n = [required_budget(0.1, 50_000, 0.02, alpha=a) for a in (0.10, 0.05, 0.02, 0.01)]
    assert n == sorted(n) and n[0] < n[-1]


def test_invalid_levels_are_rejected():
    for bad in (0.0, 1.0, -0.1, 1.5):
        with pytest.raises(ValueError):
            _z(bad)
