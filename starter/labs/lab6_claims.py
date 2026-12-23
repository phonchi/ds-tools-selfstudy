"""Fill in the assumptions and claimed propositions, then rerun."""
import z3 as z


def check(label, assumptions, claim):
    if claim is None:
        print(label, "not encoded yet")
        return
    solver = z.Solver()
    solver.add(*assumptions, z.Not(claim))
    result = solver.check()
    print(label, result)
    if result == z.sat:
        print(solver.model())
    elif result == z.unknown:
        print(solver.reason_unknown())


def main():
    x = z.Int("x")
    # Worked example: nonnegative counts; strict versus inclusive cutoff.
    check("A", [x >= 0], (x >= 50) == (x > 50))

    a, b = z.Bools("a b")
    # TODO B: encode the proposed filter refactor.
    check("B", [], None)
    # TODO C: encode De Morgan's law.
    check("C", [], None)

    u, v = z.Reals("u v")
    m, n = z.Ints("m n")
    # TODO D: require positive sizes; real means may be negative.
    # Compare the two means after
    # multiplying by the positive common denominator.
    check("D", [], None)

    lo, hi = z.BitVecs("lo hi", 8)
    mid = z.UDiv(lo + hi, 2)
    # TODO E: require lo <= hi and encode the midpoint bounds.
    # Use ULE for unsigned comparisons. Verify a model independently
    # with ((lo_value + hi_value) % 256) // 2.
    check("E", [], None)

    # TODO F: nonnegative integer counts; compare the two cutoffs.
    check("F", [], None)


if __name__ == "__main__":
    main()
