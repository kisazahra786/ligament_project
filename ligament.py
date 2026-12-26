"""Ligament stress-strain analyzer (standard Python only).

Uses made-up practice data, not real ACL measurements.
"""
import csv
import tkinter as tk

L0 = 30.0     # ligament length (mm)
AREA = 44.0   # cross-sectional area (mm^2)


def make_data():
    """Practice curve: curved start, straight middle, then failure."""
    strain, stress = [], []
    for i in range(171):
        e = i / 1000
        if e < 0.03:
            s = 300 * e**2 / 0.06
        elif e <= 0.12:
            s = 300 * (e - 0.015)
        else:
            s = 31.5 * (1 - (e - 0.12) / 0.05)
        strain.append(e)
        stress.append(s)
    return strain, stress


def slope(x, y):
    """Slope of the best-fit straight line."""
    mx, my = sum(x) / len(x), sum(y) / len(y)
    top = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return top / sum((a - mx) ** 2 for a in x)


def analyze(strain, stress):
    force = [s * AREA for s in stress]
    extension = [e * L0 for e in strain]
    # Straight part of the curve: 4% to 10% strain
    part = [i for i, e in enumerate(strain) if 0.04 <= e <= 0.10]
    peak = stress.index(max(stress))
    return {
        "Young's modulus (MPa)": slope([strain[i] for i in part],
                                       [stress[i] for i in part]),
        "Stiffness (N/mm)": slope([extension[i] for i in part],
                                  [force[i] for i in part]),
        "Ultimate strength (MPa)": stress[peak],
        "Maximum load (N)": force[peak],
        "Strain at peak (%)": strain[peak] * 100,
    }


def save_results(results):
    with open("results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Property", "Value"])
        for name, value in results.items():
            writer.writerow([name, round(value, 1)])


def draw_graph(strain, stress, results):
    win = tk.Tk()
    win.title("Ligament Stress-Strain Curve")
    c = tk.Canvas(win, width=600, height=450, bg="white")
    c.pack()

    def point(e, s):
        return 70 + e / 0.18 * 500, 390 - s / 35 * 350

    c.create_line(70, 390, 580, 390)   # x axis
    c.create_line(70, 390, 70, 30)     # y axis
    for p in range(0, 19, 3):
        c.create_text(point(p / 100, 0)[0], 405, text=p)
    for s in range(0, 36, 5):
        c.create_text(50, point(0, s)[1], text=s)
    c.create_text(320, 430, text="Strain (%)")
    c.create_text(70, 15, text="Stress (MPa)")

    c.create_line([point(e, s) for e, s in zip(strain, stress)],
                  fill="blue", width=3)
    peak = stress.index(max(stress))
    x, y = point(strain[peak], stress[peak])
    c.create_oval(x - 5, y - 5, x + 5, y + 5, fill="red")
    text = "\n".join(f"{n}: {v:.1f}" for n, v in results.items())
    c.create_text(90, 50, text=text, anchor="nw")
    win.mainloop()


if __name__ == "__main__":
    strain, stress = make_data()
    results = analyze(strain, stress)
    for name, value in results.items():
        print(f"{name}: {value:.1f}")
    save_results(results)
    print("Saved results.csv")
    draw_graph(strain, stress, results)
