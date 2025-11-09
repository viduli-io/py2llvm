"""
Example programs that can be compiled by the simple compiler
"""

from compiler import SimpleCompiler


def example1_simple_addition():
    """Simple for loop with addition"""
    source = """
result = 0
for i in range(10):
    result += 5
"""
    print("Example 1: Simple addition in a loop")
    print(f"Source code:\n{source}")

    compiler = SimpleCompiler()
    llvm_ir = compiler.compile(source)
    print("\nGenerated LLVM IR:")
    print(llvm_ir)
    print("\n" + "=" * 80 + "\n")


def example2_nested_addition():
    """For loop with variable addition"""
    source = """
result = 0
for i in range(5):
    result += i
"""
    print("Example 2: Adding loop variable")
    print(f"Source code:\n{source}")

    compiler = SimpleCompiler()
    llvm_ir = compiler.compile(source)
    print("\nGenerated LLVM IR:")
    print(llvm_ir)
    print("\n" + "=" * 80 + "\n")


def example3_custom_range():
    """For loop with custom range"""
    source = """
result = 0
for i in range(5, 15):
    result += 2
"""
    print("Example 3: Custom range")
    print(f"Source code:\n{source}")

    compiler = SimpleCompiler()
    llvm_ir = compiler.compile(source)
    print("\nGenerated LLVM IR:")
    print(llvm_ir)
    print("\n" + "=" * 80 + "\n")


def example4_addition_expression():
    """For loop with addition expressions"""
    source = """
result = 0
for i in range(10):
    result += i + 1
"""
    print("Example 4: Addition expression")
    print(f"Source code:\n{source}")

    compiler = SimpleCompiler()
    llvm_ir = compiler.compile(source)
    print("\nGenerated LLVM IR:")
    print(llvm_ir)
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    example1_simple_addition()
    example2_nested_addition()
    example3_custom_range()
    example4_addition_expression()
