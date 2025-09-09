import matplotlib.pyplot as plt
import numpy as np

# Circle class
class Circle:
    def __init__(self, bend, x, y):
        self.bend = bend
        self.radius = abs(1 / bend)
        self.center = np.array([x, y])

    def dist(self, other):
        return np.linalg.norm(self.center - other.center)

    def show(self, ax):
        circle = plt.Circle(self.center, self.radius, fill=False, edgecolor="black", linewidth=0.5)
        ax.add_patch(circle)

# Just test with 3 circles
fig, ax = plt.subplots()
ax.set_aspect("equal")
ax.set_xlim(-200, 200)
ax.set_ylim(-200, 200)

# Example three circles
c1 = Circle(1/100, 0, 0)
c2 = Circle(1/50, 100, 0)
c3 = Circle(1/75, -50, 50)

for c in [c1, c2, c3]:
    c.show(ax)

plt.show()
