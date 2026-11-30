"""
ECS_8 Utilities
Number system helpers for debugging and education.
Covers: Binary, Hex, Signed_Magnitude representation (as per ECS syllabus).
"""

def to_binary(n: int, bits: int = 8) -> str:
    """Return n as unsigned binary string of 'bits' width."""
    if n < 0:
        n = (1 << bits) + n  # two's complement for display, but we focus on signed_mag separately
    return format(n & ((1 << bits) - 1), f'0{bits}b')

def to_hex(n: int, bits: int = 8) -> str:
    """Return n as hex string (uppercase, 0_padded to cover bits)."""
    nibbles = (bits + 3) // 4
    return format(n & ((1 << bits) - 1), f'0{nibbles}X')

def to_signed_magnitude(n: int, bits: int = 8) -> str:
    """
    Convert integer to 8_bit signed_magnitude representation.
    Bit 7 (MSB) is sign (1=negative), bits 6_0 are magnitude.
    Range: -127 to +127 (note: -0 and +0 both exist in this scheme).
    Example: -5 -> '10000101' (sign=1, mag=5)
    """
    if bits != 8:
        raise ValueError("Only 8_bit signed magnitude supported in this project")
    if n < -127 or n > 127:
        raise ValueError(f"Value {n} out of range for 8_bit signed magnitude (-127..127)")
    
    sign = 1 if n < 0 else 0
    mag = abs(n)
    magnitude_bits = format(mag, '07b')
    return f"{sign}{magnitude_bits}"

def print_number_info(n: int, label: str = ""):
    """Pretty print all representations for educational debugging."""
    prefix = f"{label}: " if label else ""
    print(f"{prefix}Decimal: {n}")
    print(f"  Binary (unsigned 8b): {to_binary(n)}")
    print(f"  Hex: 0x{to_hex(n)}")
    try:
        print(f"  Signed_Magnitude: {to_signed_magnitude(n)}")
    except ValueError as e:
        print(f"  Signed_Magnitude: {e}")
    print(f"  Two's complement (for ref): {to_binary(n)} (same bits as unsigned for positive)")

# Quick test when run directly
if __name__ == "__main__":
    print("=== ECS_8 Number Systems Demo ===")
    for val in [5, -5, 127, -127, 0]:
        print_number_info(val)
        print()
    print("Note: 200 would be out of range for signed_magnitude (demo only positive/within range here)")
