"""Draw the calibration response modes and digit reconstructions used in Lecture 10."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_digits


def digit_reconstructions():
    digits = load_digits()
    train, test = digits.data[:-300], digits.data[-300:]
    mean = train.mean(axis=0)
    _, sigma, vt = np.linalg.svd(train - mean, full_matrices=False)
    energy = np.cumsum(sigma**2) / np.sum(sigma**2)
    ranks = (4, 12, 32)
    labels = digits.target[-300:]
    selected = [np.flatnonzero(labels == label)[0] for label in (2, 5, 8)]
    fig = plt.figure(figsize=(7.8, 3.25), layout="constrained")
    grid = fig.add_gridspec(1, 2, width_ratios=(1.16, 1))
    images = grid[0, 0].subgridspec(3, 4, wspace=0.025, hspace=0.04)
    for row, index in enumerate(selected):
        x = test[index]
        for col, k in enumerate((None,) + ranks):
            ax = fig.add_subplot(images[row, col])
            if k is None:
                image = x
            else:
                basis = vt[:k]
                image = mean + ((x - mean) @ basis.T) @ basis
            ax.imshow(image.reshape(8, 8), cmap="gray_r", vmin=0, vmax=16,
                      interpolation="nearest")
            ax.set_axis_off()
            if row == 0:
                ax.set_title("Original" if k is None else f"k = {k}", fontsize=10)
    ax = fig.add_subplot(grid[0, 1])
    ax.plot(np.arange(1, len(energy) + 1), 100 * energy, color="#205680", lw=2)
    for k, offset in zip(ranks, [(6, -6), (6, -10), (6, -15)]):
        y = 100 * energy[k - 1]
        ax.scatter(k, y, color="#007d80", s=25, zorder=3)
        ax.annotate(f"{y:.1f}%", (k, y), xytext=offset,
                    textcoords="offset points", fontsize=9, color="#205680")
    ax.set(xlabel="Principal directions kept", ylabel="Training variance retained (%)",
           xlim=(0, 64), ylim=(0, 104), xticks=[0, 16, 32, 48, 64],
           yticks=[0, 25, 50, 75, 100])
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.18)
    path = Path(__file__).resolve().parents[1] / "figures/ch10/digit-reconstruction.pdf"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    for k in ranks:
        print(f"k={k}: {energy[k - 1]:.5%}")
    print("first k with 95%:", 1 + np.searchsorted(energy, .95))


def calibration_directions():
    settings = np.array([-1., 0., 1.])
    t = np.repeat(settings, 2)
    design = np.column_stack((np.ones_like(t), t, t**2))
    _, stretches, vt = np.linalg.svd(design, full_matrices=False)
    fig, panels = plt.subplots(1, 3, figsize=(7.9, 2.45), sharey=True,
                               layout="constrained")
    colors = ("#205680", "#007d80", "#a85813")
    for j, (v, sigma, ax, color) in enumerate(zip(vt, stretches, panels, colors)):
        # Both singular-vector signs are valid. Fix one for reproducible curves.
        v = v * np.sign(v[np.argmax(np.abs(v))])
        curve = np.linspace(-1, 1, 100)
        def predict(at):
            return v[0] + v[1] * at + v[2] * at**2

        ax.axhline(0, color="0.72", lw=0.8)
        ax.plot(curve, predict(curve), color=color, lw=2)
        ax.scatter(settings, predict(settings), s=28, color=color, zorder=3)
        ax.set(xlabel="Setting $t$", title=rf"$v_{{{j+1}}}$,  $\sigma_{{{j+1}}}={sigma:.2f}$",
               xticks=settings, ylim=(-1.6, 1.6), yticks=[-1.5, 0, 1.5])
        ax.spines[["top", "right"]].set_visible(False)
    panels[0].set_ylabel("Prediction change")
    path = Path(__file__).resolve().parents[1] / "figures/ch10/calibration-directions.pdf"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    digit_reconstructions()
    calibration_directions()
