# Simple Python to LLVM Compiler

A prototype Python compiler that compiles Python for loops with addition operations into LLVM IR.

## Features

- ✅ Compiles `for` loops with `range()`
- ✅ Supports addition operations (`+` and `+=`)
- ✅ Variable assignments
- ✅ Integer constants

## Limitations

This is a prototype with a limited instruction set:

- No dynamic, memeory managed, garbage collected runtime
- Only supports `for` loops (no `while`, `if`, etc.)
- Only supports addition operations (no subtraction, multiplication, etc.)
- Only supports int64 type
- No function definitions (besides implicit `main`)
- No standard library functions

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```python
from compiler import SimpleCompiler

source_code = """
result = 0
for i in range(10):
    result += 5
"""

compiler = SimpleCompiler()
llvm_ir = compiler.compile(source_code)
print(llvm_ir)
```

### Run Examples

```bash
python examples.py
```

### Run Basic Compiler

```bash
python compiler.py
```

## Supported Python Syntax

### Variable Assignment

```python
x = 10
y = x + 5
```

### For Loops with range()

```python
# range(end)
for i in range(10):
    x += 1

# range(start, end)
for i in range(5, 15):
    x += i

# range(start, end, step)
for i in range(0, 20, 2):
    x += i
```

### Addition Operations

```python
# Augmented assignment
result += 5
result += i

# Binary addition
x = y + 10
x = a + b
```

## How It Works

1. **Parsing**: Uses Python's built-in `ast` module to parse source code into an Abstract Syntax Tree (AST)
2. **Code Generation**: Walks the AST and generates LLVM IR instructions using `llvmlite`
3. **Output**: Returns the complete LLVM IR as a string

### Architecture

```
Python Source Code
       ↓
   ast.parse()
       ↓
  AST Visitor (SimpleCompiler._visit methods)
       ↓
llvmlite IR Builder
       ↓
   LLVM IR Output
```

## Example Output

Input:

```python
result = 0
for i in range(10):
    result += 5
```

Output (LLVM IR):

```llvm
; ModuleID = "simple_module"
target triple = "unknown-unknown-unknown"
target datalayout = ""

define i32 @"main"()
{
entry:
  %"result" = alloca i32
  store i32 0, i32* %"result"
  %"i" = alloca i32
  store i32 0, i32* %"i"
  br label %"loop.cond"
loop.cond:
  %"loop.var" = load i32, i32* %"i"
  %"loop.cond.1" = icmp slt i32 %"loop.var", 10
  br i1 %"loop.cond.1", label %"loop.body", label %"loop.end"
loop.body:
  %"result.load" = load i32, i32* %"result"
  %"result.add" = add i32 %"result.load", 5
  store i32 %"result.add", i32* %"result"
  %"loop.inc" = add i32 %"loop.var", 1
  store i32 %"loop.inc", i32* %"i"
  br label %"loop.cond"
loop.end:
  ret i32 0
}
```

## Resources

- [LLVM Documentation](https://llvm.org/docs/)
- [llvmlite Documentation](https://llvmlite.readthedocs.io/)
- [Python AST Module](https://docs.python.org/3/library/ast.html)
