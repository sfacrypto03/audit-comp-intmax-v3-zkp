#!/usr/bin/env python3
"""Apply one deliberate weakening to a security-critical constraint (mutation testing).

A mutation that survives the project's own soundness suites means the constraint is not
regression-protected by any test that runs per PR. Nothing here is committed to the audited tree;
this file lives only on the operator's fork.
"""
import pathlib
import sys

MUTATIONS = {
    # name: (file, needle, replacement, description)
    "u256_add_carry": (
        "src/ethereum_types/u256.rs",
        "builder.connect_u32(carry, zero);",
        "builder.connect_u32(carry, carry);",
        "drop the final-carry==0 constraint in U256Target::add (overflow becomes satisfiable)",
    ),
    "u256_sub_borrow": (
        "src/ethereum_types/u256.rs",
        "builder.connect_u32(borrow, zero);",
        "builder.connect_u32(borrow, borrow);",
        "drop the final-borrow==0 constraint in U256Target::sub (underflow becomes satisfiable)",
    ),
    "close_member_ge2": (
        "src/circuits/channel/close_circuit.rs",
        "builder.assert_one(active_bits[1].target);",
        "let _ = active_bits[1];",
        "drop the in-circuit member_count >= 2 floor (M-6, the 1-of-N drain class)",
    ),
}


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in MUTATIONS:
        print("usage: mutate.py <" + "|".join(MUTATIONS) + ">")
        return 2
    name = sys.argv[1]
    path, needle, repl, why = MUTATIONS[name]
    p = pathlib.Path(path)
    src = p.read_text(encoding="utf-8")
    hits = src.count(needle)
    print(f"mutation={name}\nfile={path}\nneedle_occurrences={hits}\nwhy={why}")
    if hits != 1:
        print("REFUSING: needle is not unique; mutation would be ambiguous")
        return 3
    p.write_text(src.replace(needle, repl, 1), encoding="utf-8")
    print("applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
