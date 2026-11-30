#!/usr/bin/env python3
"""
Unit tests for the ECS_8 ALU.
Covers all operations and edge cases (overflow, zero flag, masking).
"""


def alu(a, b, op):
    """Replicate the ALU logic for isolated testing."""
    a = a & 0xFF
    b = b & 0xFF
    if op == 0:
        result = (a + b) & 0xFF
    elif op == 1:
        result = (a - b) & 0xFF
    elif op == 2:
        result = a & b
    elif op == 3:
        result = a | b
    elif op == 4:
        result = (~a) & 0xFF
    else:
        result = 0
    z = 1 if result == 0 else 0
    s = 1 if (result & 0x80) else 0
    return result, z, s


# Test cases: (description, a, b, op, expected_result, expected_z, expected_s)
tests = [
    ("ADD basic",       5, 3, 0, 8, 0, 0),
    ("ADD overflow",    200, 60, 0, 4, 0, 0),
    ("ADD zero result", 0, 0, 0, 0, 1, 0),
    ("ADD max+1",       255, 1, 0, 0, 1, 0),
    ("SUB basic",       10, 3, 1, 7, 0, 0),
    ("SUB zero flag",   10, 10, 1, 0, 1, 0),
    ("SUB negative",    5, 10, 1, 251, 0, 1),
    ("AND mask",        0b1010, 0b1100, 2, 0b1000, 0, 0),
    ("AND zero",        0xFF, 0x00, 2, 0, 1, 0),
    ("OR basic",        0b1010, 0b1100, 3, 0b1110, 0, 0),
    ("OR max",          0xFF, 0xFF, 3, 0xFF, 0, 1),
    ("NOT basic",       0x0F, 0, 4, 0xF0, 0, 1),
    ("NOT zero",        0xFF, 0, 4, 0x00, 1, 0),
]

passed = 0
failed = 0
for desc, a, b, op, exp_r, exp_z, exp_s in tests:
    r, z, s = alu(a, b, op)
    if r == exp_r and z == exp_z and s == exp_s:
        print(f"  PASS: {desc}  -> r={r} z={z} s={s}")
        passed += 1
    else:
        print(f"  FAIL: {desc}  expected r={exp_r} z={exp_z} s={exp_s}, got r={r} z={z} s={s}")
        failed += 1

print(f"\n=== {passed} passed, {failed} failed ===")