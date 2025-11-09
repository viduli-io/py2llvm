"""
Simple Python to LLVM Compiler
Supports: for loops with addition operations
"""

import ast
import time
from llvmlite import ir, binding
import ctypes


class SimpleCompiler:
    def __init__(self):
        # Create module and builder
        self.module = ir.Module(name="simple_module")
        self.builder = None
        self.func = None

        # Symbol table for variables
        self.variables = {}

    def compile(self, source_code):
        """Compile Python source code to LLVM IR"""
        # Parse Python code into AST
        tree = ast.parse(source_code)

        # Create main function (using 64-bit integers)
        func_type = ir.FunctionType(ir.IntType(64), [])
        self.func = ir.Function(self.module, func_type, name="main")
        block = self.func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)

        # Visit AST nodes
        for node in tree.body:
            self._visit(node)

        # Return 0 at the end if no return statement (only if block not terminated)
        if not self.builder.block.is_terminated:
            self.builder.ret(ir.Constant(ir.IntType(64), 0))

        return str(self.module)

    def execute(self, source_code):
        """Compile and execute Python source code, returning the result"""
        start_time = time.perf_counter()

        # Compile to LLVM IR
        compile_start = time.perf_counter()
        llvm_ir = self.compile(source_code)
        compile_time = time.perf_counter() - compile_start

        # Parse the LLVM IR
        parse_start = time.perf_counter()
        llvm_module = binding.parse_assembly(llvm_ir)
        llvm_module.verify()
        parse_time = time.perf_counter() - parse_start

        # Create execution engine
        jit_start = time.perf_counter()
        target_machine = binding.Target.from_default_triple().create_target_machine()
        engine = binding.create_mcjit_compiler(llvm_module, target_machine)
        engine.finalize_object()
        jit_time = time.perf_counter() - jit_start

        # Get pointer to the main function
        func_ptr = engine.get_function_address("main")

        # Create a Python callable from the function pointer (64-bit return)
        cfunc = ctypes.CFUNCTYPE(ctypes.c_int64)(func_ptr)

        # Execute and return result
        exec_start = time.perf_counter()
        result = cfunc()
        exec_time = time.perf_counter() - exec_start

        total_time = time.perf_counter() - start_time

        # Print timing information
        print(f"⏱️  Execution timing:")
        print(f"   Compilation:  {compile_time*1000:.3f} ms")
        print(f"   Parsing IR:   {parse_time*1000:.3f} ms")
        print(f"   JIT compile:  {jit_time*1000:.3f} ms")
        print(f"   Execution:    {exec_time*1000:.6f} ms")
        print(f"   Total:        {total_time*1000:.3f} ms")

        return result

    def _visit(self, node):
        """Visit an AST node and generate LLVM IR"""
        if isinstance(node, ast.For):
            self._visit_for(node)
        elif isinstance(node, ast.Assign):
            self._visit_assign(node)
        elif isinstance(node, ast.AugAssign):
            self._visit_aug_assign(node)
        elif isinstance(node, ast.Expr):
            self._visit_expr(node)
        elif isinstance(node, ast.Return):
            self._visit_return(node)
        else:
            raise NotImplementedError(f"Node type {type(node).__name__} not supported")

    def _visit_for(self, node):
        """Generate LLVM IR for a for loop"""
        # Only support range() function
        if not isinstance(node.iter, ast.Call):
            raise ValueError("Only range() is supported in for loops")

        if not isinstance(node.iter.func, ast.Name) or node.iter.func.id != "range":
            raise ValueError("Only range() is supported in for loops")

        # Get range arguments
        args = node.iter.args
        if len(args) == 1:
            start = ir.Constant(ir.IntType(64), 0)
            end = self._visit_expr(args[0])
            step = ir.Constant(ir.IntType(64), 1)
        elif len(args) == 2:
            start = self._visit_expr(args[0])
            end = self._visit_expr(args[1])
            step = ir.Constant(ir.IntType(64), 1)
        elif len(args) == 3:
            start = self._visit_expr(args[0])
            end = self._visit_expr(args[1])
            step = self._visit_expr(args[2])
        else:
            raise ValueError("Invalid range() arguments")

        # Get loop variable name
        if not isinstance(node.target, ast.Name):
            raise ValueError("Only simple variable names supported in for loops")

        loop_var_name = node.target.id

        # Allocate space for loop variable (64-bit)
        loop_var = self.builder.alloca(ir.IntType(64), name=loop_var_name)
        self.variables[loop_var_name] = loop_var

        # Initialize loop variable
        self.builder.store(start, loop_var)

        # Create basic blocks
        loop_cond = self.func.append_basic_block(name="loop.cond")
        loop_body = self.func.append_basic_block(name="loop.body")
        loop_end = self.func.append_basic_block(name="loop.end")

        # Branch to condition check
        self.builder.branch(loop_cond)

        # Loop condition
        self.builder.position_at_end(loop_cond)
        current_val = self.builder.load(loop_var, name="loop.var")
        cond = self.builder.icmp_signed("<", current_val, end, name="loop.cond")
        self.builder.cbranch(cond, loop_body, loop_end)

        # Loop body
        self.builder.position_at_end(loop_body)
        for stmt in node.body:
            self._visit(stmt)

        # Increment loop variable
        incremented = self.builder.add(current_val, step, name="loop.inc")
        self.builder.store(incremented, loop_var)
        self.builder.branch(loop_cond)

        # Continue after loop
        self.builder.position_at_end(loop_end)

    def _visit_assign(self, node):
        """Generate LLVM IR for assignment"""
        if len(node.targets) != 1:
            raise ValueError("Multiple assignment not supported")

        target = node.targets[0]
        if not isinstance(target, ast.Name):
            raise ValueError("Only simple variable names supported")

        var_name = target.id
        value = self._visit_expr(node.value)

        # Allocate or get variable (64-bit)
        if var_name not in self.variables:
            var = self.builder.alloca(ir.IntType(64), name=var_name)
            self.variables[var_name] = var
        else:
            var = self.variables[var_name]

        self.builder.store(value, var)

    def _visit_aug_assign(self, node):
        """Generate LLVM IR for augmented assignment (e.g., +=)"""
        if not isinstance(node.target, ast.Name):
            raise ValueError("Only simple variable names supported")

        var_name = node.target.id
        if var_name not in self.variables:
            raise ValueError(f"Variable {var_name} not defined")

        var = self.variables[var_name]
        current_val = self.builder.load(var, name=f"{var_name}.load")
        right_val = self._visit_expr(node.value)

        # Only support Add operation
        if isinstance(node.op, ast.Add):
            new_val = self.builder.add(current_val, right_val, name=f"{var_name}.add")
        else:
            raise NotImplementedError(
                f"Operation {type(node.op).__name__} not supported"
            )

        self.builder.store(new_val, var)

    def _visit_return(self, node):
        """Generate LLVM IR for return statement"""
        if node.value:
            ret_val = self._visit_expr(node.value)
            self.builder.ret(ret_val)
        else:
            self.builder.ret(ir.Constant(ir.IntType(64), 0))

    def _visit_expr(self, node):
        """Generate LLVM IR for an expression"""
        if isinstance(node, ast.Constant):
            return ir.Constant(ir.IntType(64), node.value)
        elif isinstance(node, ast.Name):
            if node.id not in self.variables:
                raise ValueError(f"Variable {node.id} not defined")
            return self.builder.load(self.variables[node.id], name=f"{node.id}.load")
        elif isinstance(node, ast.BinOp):
            left = self._visit_expr(node.left)
            right = self._visit_expr(node.right)
            if isinstance(node.op, ast.Add):
                return self.builder.add(left, right, name="add")
            else:
                raise NotImplementedError(
                    f"Binary operation {type(node.op).__name__} not supported"
                )
        elif isinstance(node, ast.Call):
            # Handle built-in functions that might appear in expressions
            if isinstance(node.func, ast.Name):
                if node.func.id == "int":
                    # Simple int() conversion - just return the argument
                    return self._visit_expr(node.args[0])
            raise NotImplementedError(
                f"Function calls not fully supported in expressions"
            )
        else:
            raise NotImplementedError(
                f"Expression type {type(node).__name__} not supported"
            )


def main():
    # Example usage with 1 billion iterations
    source_code = """
result = 0
for i in range(1_000_000_000):
    result += i
return result
"""

    # First show the LLVM IR
    compiler1 = SimpleCompiler()
    llvm_ir = compiler1.compile(source_code)

    print("Generated LLVM IR:")
    print("=" * 60)
    print(llvm_ir)
    print("=" * 60)

    # Execute the code with a fresh compiler instance
    print("\nExecuting the compiled code...")
    compiler2 = SimpleCompiler()
    result = compiler2.execute(source_code)
    print(f"Execution result: {result:,}")
    # Sum of 0 to 999,999,999 = n*(n-1)/2 = 1,000,000,000 * 999,999,999 / 2
    expected = 1_000_000_000 * 999_999_999 // 2
    print(f"Expected: {expected:,}")
    print("=" * 60)


if __name__ == "__main__":
    main()
