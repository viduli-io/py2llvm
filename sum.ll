; ModuleID = "sum_to_billion"
target triple = "x86_64-pc-linux-gnu"
target datalayout = ""

@fmt = private constant [12 x i8] c"Sum = %lld\0A\00"

declare i32 @printf(i8*, ...)

define i32 @main() {
entry:
  %sum = alloca i64
  store i64 0, i64* %sum

  %i = alloca i64
  store i64 1, i64* %i

  br label %loop.cond

loop.cond:
  %loop.var = load i64, i64* %i
  %cond = icmp sle i64 %loop.var, 1000000000
  br i1 %cond, label %loop.body, label %loop.end

loop.body:
  %sum.val = load i64, i64* %sum
  %new.sum = add i64 %sum.val, %loop.var
  store i64 %new.sum, i64* %sum

  %next = add i64 %loop.var, 1
  store i64 %next, i64* %i
  br label %loop.cond

loop.end:
  %final.sum = load i64, i64* %sum
  %fmtptr = getelementptr [12 x i8], [12 x i8]* @fmt, i32 0, i32 0
  call i32 (i8*, ...) @printf(i8* %fmtptr, i64 %final.sum)
  ret i32 0
}
