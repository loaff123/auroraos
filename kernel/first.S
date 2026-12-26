.globl _start
_start:
 li sp, 0xfff0
 li t0, 0x10000000
 li t1, 0x100
1:
 lbu a0, 0(t1)
 beqz a0, 2f
 sb a0, 0(t0)
 addi t1, t1, 1
 j 1b
2:
 li t2, 1
 sw t2, 4(t0)
 j 2b
 .org 0x100
 .asciz "AuroraOS rv32 / build A01\n"
