"""Search for counterexamples to the lab's six claims."""
import z3 as z


def check(label, assumptions, claim):
    solver = z.Solver()
    solver.add(*assumptions, z.Not(claim))
    result = solver.check()
    print(label, result)
    if result == z.sat:
        print(solver.model())
    elif result == z.unknown:
        print(solver.reason_unknown())
    return result


def expect(label, assumptions, claim, expected):
    result = check(label, assumptions, claim)
    if result != expected:
        raise RuntimeError(f"Unexpected result for {label}: {result}")


def main():
    x = z.Int("x")
    expect("A", [x >= 0], (x >= 50) == (x > 50), z.sat)
    a, b = z.Bools("a b")
    expect("B", [], z.Not(z.And(a, b)) == z.And(z.Not(a), z.Not(b)), z.sat)
    expect("C", [], z.Not(z.And(a, b)) == z.Or(z.Not(a), z.Not(b)), z.unsat)

    u, v = z.Reals("u v")
    m, n = z.Ints("m n")
    expect(
        "D", [m >= 1, n >= 1],
        (u + v) * (m + n) == 2 * (m * u + n * v), z.sat)

    lo, hi = z.BitVecs("lo hi", 8)
    mid = z.UDiv(lo + hi, 2)
    expect(
        "E", [z.ULE(lo, hi)],
        z.And(z.ULE(lo, mid), z.ULE(mid, hi)), z.sat)

    expect(
        "F", [x >= 0], (x >= 50) == (x > 49), z.unsat)


if __name__ == "__main__":
    main()
