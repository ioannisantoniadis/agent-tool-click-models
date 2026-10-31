import numpy as np

from clickmodels import power

BETA = np.array([0.0, -0.4, -0.6, -0.8, -0.9])


def test_large_sample_perfect_transfer_passes():
    r = power.pass_rate(2000, 5, BETA, BETA, 1.0, 1.5, n_sims=10, seed=1)
    assert r["pass_rate"] == 1.0 and r["mae_median"] < 0.02


def test_large_sample_different_curves_fail():
    flat = np.zeros(5)
    steep = np.array([0.0, -1.0, -1.6, -2.0, -2.4])
    r = power.pass_rate(2000, 5, flat, steep, 1.0, 1.0, n_sims=10, seed=1)
    assert r["pass_rate"] == 0.0 and r["mae_median"] > 0.05


def test_mae_is_deterministic_and_shrinks_with_n():
    a = power.transfer_mae(100, 5, BETA, BETA, 1.0, 1.0, seed=7)
    assert a == power.transfer_mae(100, 5, BETA, BETA, 1.0, 1.0, seed=7)
    small = power.pass_rate(50, 5, BETA, BETA, 1.0, 1.0, n_sims=40, seed=2)["mae_median"]
    big = power.pass_rate(800, 5, BETA, BETA, 1.0, 1.0, n_sims=40, seed=2)["mae_median"]
    assert big < small


def test_shuffled_accuracy_of():
    assert abs(power.shuffled_accuracy_of(np.zeros(5), 0.0, 5) - 0.2) < 1e-12
    assert 0.2 < power.shuffled_accuracy_of(BETA, 1.0, 5) < 1
