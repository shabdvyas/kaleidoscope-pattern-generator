"""Kaleidoscope: mirror one wedge into a symmetric pattern."""
import math
import random
from dataclasses import dataclass

@dataclass
class Kaleidoscope:
    sectors: int = 8
    seed: int = 23
    shapes: int = 26
    def wedge_points(self):
        """Random points inside one wedge, in polar coordinates."""
        rng = random.Random(self.seed)
        wedge = 2 * math.pi / self.sectors
        points = []
        for _ in range(self.shapes):
            radius = rng.uniform(0.08, 0.98)
            angle = rng.uniform(0, wedge)
            char = rng.choice("*+#@%o")
            # Small clusters look better than single dots.
            for _ in range(rng.randint(1, 5)):
                points.append((min(0.99, radius + rng.uniform(-0.05, 0.05)),
                               angle + rng.uniform(-0.04, 0.04), char))
        return points
    def all_points(self):
        """Reflect the wedge into every sector (mirror alternates)."""
        wedge = 2 * math.pi / self.sectors
        out = []
        for radius, angle, char in self.wedge_points():
            for sector in range(self.sectors):
                if sector % 2 == 0:
                    a = sector * wedge + angle
                else:
                    a = (sector + 1) * wedge - angle
                out.append((radius * math.cos(a), radius * math.sin(a), char))
        return out
    def render(self, width=65, height=31):
        grid = [[" "] * width for _ in range(height)]
        for x, y, char in self.all_points():
            cx = int((x * 0.5 + 0.5) * (width - 1))
            cy = int((y * 0.5 + 0.5) * (height - 1))
            if 0 <= cx < width and 0 <= cy < height:
                grid[cy][cx] = char
        return "\n".join("".join(r).rstrip() for r in grid)
    def is_symmetric(self, tolerance=1e-6):
        """Rotating every point by one wedge angle must land on a point."""
        wedge = 2 * math.pi / self.sectors
        original = {(round(x, 4), round(y, 4)) for x, y, _ in self.all_points()}
        for x, y, _ in self.all_points():
            rx = x * math.cos(wedge) - y * math.sin(wedge)
            ry = x * math.sin(wedge) + y * math.cos(wedge)
            if (round(rx, 4), round(ry, 4)) not in original:
                return False
        return True

    def to_svg(self, size=400):
        half = size / 2
        circles = []
        for x, y, char in self.all_points():
            hue = (ord(char) * 47) % 360
            circles.append(f'<circle cx="{half + x * half:.1f}" '
                           f'cy="{half + y * half:.1f}" r="2.4" '
                           f'fill="hsl({hue},75%,55%)"/>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" '
                f'height="{size}">' + "".join(circles) + "</svg>")

    def colour_counts(self):
        counts = {}
        for _, _, char in self.all_points():
            counts[char] = counts.get(char, 0) + 1
        return counts

    def describe(self):
        return (f"{self.sectors}-sector kaleidoscope, "
                f"{len(self.all_points())} points, "
                f"motifs {self.colour_counts()}")

if __name__ == "__main__":
    scope = Kaleidoscope(sectors=8, seed=23)
    print(scope.render())
    print(f"\nSectors: {scope.sectors}  Wedge points: {len(scope.wedge_points())}  "
          f"Total points: {len(scope.all_points())}")
    print(f"Rotationally symmetric: {scope.is_symmetric()}")
    for sectors in (6, 10, 12):
        variant = Kaleidoscope(sectors=sectors, seed=5)
        print(f"sectors={sectors}: {len(variant.all_points())} points, "
              f"symmetric={variant.is_symmetric()}")
