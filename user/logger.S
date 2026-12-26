logger:
 li a0,6
 li a7,5
 ecall
 beqz a2,log_work
 li a7,1
 ecall
log_work:
 slli t0,a1,6
log_spin:
 addi t0,t0,-1
 bnez t0,log_spin
 beqz a2,log_exit
 li a7,2
 ecall
log_exit:
 li a7,4
 ecall
