"""Vectorised 2D N-body gravity simulation."""
import numpy as np

G = 1.0
SOFTENING = 4.0  # stops forces blowing up at close range
STAR_MASS = 5000.0
MAX_BODIES = 1000


def radius(mass: np.ndarray) -> np.ndarray:
    """Size on screen and for collisions. Keep in sync with radius() in index.html."""
    return np.maximum(1.2, np.cbrt(mass) / 2)


class Simulation:
    def __init__(self, n: int = 400, seed: int | None = None):
        self.rng = np.random.default_rng(seed)
        self.reset(n)

    def reset(self, n: int = 400) -> None:
        """A heavy central star with a disc of light bodies in near-circular orbit."""
        r = self.rng.uniform(40, 350, n)
        a = self.rng.uniform(0, 2 * np.pi, n)
        pos = np.column_stack((r * np.cos(a), r * np.sin(a)))
        speed = np.sqrt(G * STAR_MASS / r)
        vel = np.column_stack((-np.sin(a), np.cos(a))) * speed[:, None]
        self.pos = np.vstack(([0.0, 0.0], pos))
        self.vel = np.vstack(([0.0, 0.0], vel))
        self.mass = np.concatenate(([STAR_MASS], self.rng.uniform(0.01, 0.1, n)))
        self.acc = self._accelerations()

    def _accelerations(self) -> np.ndarray:
        x, y = self.pos[:, 0], self.pos[:, 1]
        dx = x[None, :] - x[:, None]
        dy = y[None, :] - y[:, None]
        d2 = dx * dx + dy * dy + SOFTENING**2
        self._soft_d2 = d2  # reused by _merge_touching, so collisions cost little extra
        inv_d3 = 1.0 / (d2 * np.sqrt(d2))
        return G * np.column_stack(((dx * inv_d3) @ self.mass, (dy * inv_d3) @ self.mass))

    def step(self, dt: float) -> None:
        """Velocity Verlet: keeps energy stable, unlike plain Euler."""
        self.pos += self.vel * dt + 0.5 * self.acc * dt * dt
        new_acc = self._accelerations()
        self.vel += 0.5 * (self.acc + new_acc) * dt
        self.acc = new_acc
        self._merge_touching()

    def _merge_touching(self) -> None:
        """Fuse overlapping bodies, conserving mass, momentum and centre of mass."""
        r = radius(self.mass)
        reach = r[:, None] + r[None, :]
        rows, cols = np.nonzero(self._soft_d2 < reach * reach + SOFTENING**2)
        pairs = [(i, j) for i, j in zip(rows.tolist(), cols.tolist()) if i < j]
        if not pairs:
            return

        # Union-find, so a chain of touching bodies (A-B-C) becomes one body.
        group = list(range(len(self.mass)))

        def find(i: int) -> int:
            while group[i] != i:
                i = group[i]
            return i

        for i, j in pairs:
            a, b = find(i), find(j)
            group[max(a, b)] = min(a, b)

        roots = np.array([find(i) for i in range(len(group))])
        _, idx = np.unique(roots, return_inverse=True)
        mass = np.bincount(idx, weights=self.mass)

        def weighted_mean(v: np.ndarray) -> np.ndarray:
            sums = [np.bincount(idx, weights=self.mass * v[:, k]) for k in (0, 1)]
            return np.column_stack(sums) / mass[:, None]

        self.pos, self.vel, self.mass = weighted_mean(self.pos), weighted_mean(self.vel), mass
        self.acc = self._accelerations()

    def add_body(self, x: float, y: float, vx: float, vy: float, mass: float) -> None:
        if len(self.mass) >= MAX_BODIES:
            return
        self.pos = np.vstack((self.pos, [x, y]))
        self.vel = np.vstack((self.vel, [vx, vy]))
        self.mass = np.append(self.mass, mass)
        self.acc = self._accelerations()

    def energy(self) -> float:
        kinetic = 0.5 * np.sum(self.mass * np.sum(self.vel**2, axis=1))
        d = self.pos[None, :, :] - self.pos[:, None, :]
        r = np.sqrt(np.sum(d * d, axis=2) + SOFTENING**2)
        i, j = np.triu_indices(len(self.mass), k=1)
        return float(kinetic - G * np.sum(self.mass[i] * self.mass[j] / r[i, j]))
