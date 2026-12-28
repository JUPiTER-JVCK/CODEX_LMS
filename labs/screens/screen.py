import sys
from math import gcd, hypot, radians, tan

def describe(w, h, inches, cm):
    g = gcd(w, h)
    ppi = hypot(w, h) / inches
    per_degree = 2 * (cm / 2.54) * tan(radians(0.5)) * ppi
    print("pixels:", w * h)
    print("shape:", f"{w // g}:{h // g}")
    print("pixels per inch:", round(ppi, 1))
    print("pixels per degree:", round(per_degree, 1), "at", cm, "cm")

if __name__ == "__main__":
    w, h = int(sys.argv[1]), int(sys.argv[2])
    describe(w, h, float(sys.argv[3]), float(sys.argv[4]))
