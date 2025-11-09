	.text
	.file	"sum.ll"
	.globl	main                            # -- Begin function main
	.p2align	4, 0x90
	.type	main,@function
main:                                   # @main
	.cfi_startproc
# %bb.0:                                # %entry
	pushq	%rbx
	.cfi_def_cfa_offset 16
	subq	$16, %rsp
	.cfi_def_cfa_offset 32
	.cfi_offset %rbx, -16
	movl	$0, 12(%rsp)
	movl	$0, 8(%rsp)
	.p2align	4, 0x90
.LBB0_1:                                # %loop.cond
                                        # =>This Inner Loop Header: Depth=1
	movl	8(%rsp), %eax
	cmpl	$999999999, %eax                # imm = 0x3B9AC9FF
	jg	.LBB0_3
# %bb.2:                                # %loop.body
                                        #   in Loop: Header=BB0_1 Depth=1
	addl	$5, 12(%rsp)
	incl	%eax
	movl	%eax, 8(%rsp)
	jmp	.LBB0_1
.LBB0_3:                                # %loop.end
	movl	12(%rsp), %ebx
	movl	$.Lfmt, %edi
	movl	%ebx, %esi
	xorl	%eax, %eax
	callq	printf@PLT
	movl	%ebx, %eax
	addq	$16, %rsp
	.cfi_def_cfa_offset 16
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.Lfunc_end0:
	.size	main, .Lfunc_end0-main
	.cfi_endproc
                                        # -- End function
	.type	.Lfmt,@object                   # @fmt
	.section	.rodata,"a",@progbits
.Lfmt:
	.asciz	"Result: %d\n"
	.size	.Lfmt, 12

	.section	".note.GNU-stack","",@progbits
