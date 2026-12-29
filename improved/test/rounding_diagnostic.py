"""DIAGNOSTIC added after the first T4 run (see log/frozen.txt): Table I values drawn within their rounding (+/- 0.005),
Model 2 by OLS from moments, n = 96. Share of draws that round to each printed Table III value. Printed values live here only."""
import numpy as np
rng = np.random.default_rng(2)
mean = np.array([4.46, 0.50, 0.36, 4.38, 3.30]); sd = np.array([0.69, 0.50, 0.48, 0.89, 2.73])
R0 = np.array([[1, -.21, -.25, -.14, -.06], [-.21, 1, .17, -.02, .12], [-.25, .17, 1, -.21, .13],
               [-.14, -.02, -.21, 1, .01], [-.06, .12, .13, .01, 1]])
printed = {"Constant": 5.41, "ExpCon": -0.24, "AvgProgHrsDay": -0.38, "Level": -0.16, "NbrHighFreqAreas": 0.00}
names = list(printed); n = 96; draws = []
for _ in range(20000):
    m = mean + rng.uniform(-.005, .005, 5); s = sd + rng.uniform(-.005, .005, 5)
    U = np.triu(rng.uniform(-.005, .005, (5, 5)), 1); R = R0 + U + U.T
    if np.linalg.eigvalsh(R).min() <= 0: continue
    C = R * np.outer(s, s)
    b = np.linalg.solve(C[1:, 1:], C[1:, 0]); b0 = m[0] - b @ m[1:]
    draws.append(np.r_[b0, b])
D = np.array(draws)
print(f"DIAGNOSTIC\t{len(D)} valid draws of Table I within rounding")
for j, nm in enumerate(names):
    share = np.mean(np.abs(np.round(D[:, j], 2) - printed[nm]) < 1e-9)
    print(f"DIAGNOSTIC\t{nm}\trange {D[:, j].min():.3f} to {D[:, j].max():.3f}\tprinted {printed[nm]:.2f}\tshare of draws rounding to it {share:.3f}")
both = np.mean((np.round(D[:, 0], 2) == 5.41) & (np.round(D[:, 1], 2) == -0.24) & (np.round(D[:, 3], 2) == -0.16))
print(f"DIAGNOSTIC\tdraws that give Constant 5.41, ExpCon -0.24 and Level -0.16 together\t{both:.3f}")
