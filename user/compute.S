compute:
 li a0,8
 li a7,5
 ecall
 slli t0,a1,6
cpu_spin:
 addi t0,t0,-1
 bnez t0,cpu_spin
 li a7,4
 ecall
