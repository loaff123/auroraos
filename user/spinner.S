# Retain both a register and a private word while interrupted.
 li s1, 0x8a00
 li s2, 61
 sw s2,0(s1)
 li t0,128
1:
 addi t0,t0,-1
 bnez t0,1b
 lw a0,0(s1)
 bne a0,s2,2f
 li a7,1
 ecall
 li a0,85
 ecall
 li a7,2
 ecall
2:
 j 2b
