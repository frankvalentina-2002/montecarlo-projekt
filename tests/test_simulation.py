import numpy as np

def test_seed_reproducibility():
    np.random.seed(42)
    run_1 = np.random.rand(10)
    np.random.seed(42)
    run_2 = np.random.rand(10)
    assert np.allclose(run_1, run_2)