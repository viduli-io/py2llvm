"""
Examples showing execution of compiled programs
"""

from compiler import SimpleCompiler


def execute_example(name, source_code, expected):
    """Execute a code example and verify the result"""
    print(f"Example: {name}")
    print(f"Source code:\n{source_code}")

    compiler = SimpleCompiler()
    result = compiler.execute(source_code)

    print(f"Result: {result}")
    print(f"Expected: {expected}")
    print(f"Status: {'✓ PASS' if result == expected else '✗ FAIL'}")
    print("=" * 80 + "\n")
    return result == expected


def main():
    all_passed = True

    # Example 1: Simple loop with constant addition
    all_passed &= execute_example(
        "Simple addition in loop",
        """
result = 0
for i in range(10):
    result += 5
return result
""",
        50,  # 10 * 5
    )

    # Example 2: Adding loop variable
    all_passed &= execute_example(
        "Sum of range",
        """
result = 0
for i in range(10):
    result += i
return result
""",
        45,  # 0+1+2+3+4+5+6+7+8+9
    )

    # Example 3: Custom range
    all_passed &= execute_example(
        "Custom range addition",
        """
result = 0
for i in range(5, 10):
    result += 1
return result
""",
        5,  # 5 iterations
    )

    # Example 4: Addition expression
    all_passed &= execute_example(
        "Addition expression in loop",
        """
result = 0
for i in range(5):
    result += i + 10
return result
""",
        60,  # (0+10) + (1+10) + (2+10) + (3+10) + (4+10) = 10+11+12+13+14
    )

    # Example 5: Multiple variables
    all_passed &= execute_example(
        "Multiple variables",
        """
x = 10
y = 20
result = x + y
for i in range(3):
    result += i
return result
""",
        33,  # 10 + 20 + (0+1+2)
    )

    # Example 6: Nested additions
    all_passed &= execute_example(
        "Nested additions",
        """
result = 100
for i in range(5):
    result += i + i + 1
return result
""",
        125,  # 100 + (0+0+1) + (1+1+1) + (2+2+1) + (3+3+1) + (4+4+1)
    )

    # Example 7: Step in range
    all_passed &= execute_example(
        "Range with step",
        """
result = 0
for i in range(0, 10, 2):
    result += i
return result
""",
        20,  # 0+2+4+6+8
    )

    print("\n" + "=" * 80)
    if all_passed:
        print("✓ ALL TESTS PASSED!")
    else:
        print("✗ SOME TESTS FAILED")
    print("=" * 80)


if __name__ == "__main__":
    main()
