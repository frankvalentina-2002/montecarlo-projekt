import numpy as np

def test_seed_reproduzierbarkeit():
    np.random.seed(42)
    lauf_1 = np.random.rand(10)
    np.random.seed(42)
    lauf_2 = np.random.rand(10)
    assert np.allclose(lauf_1, lauf_2)
