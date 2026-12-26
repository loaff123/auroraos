gauge:
 li a0,65
 li a7,7
 ecall
 li s0,0
sample:
 mv a0,s0
 li a7,5
 ecall
 li a7,1
take:
 ecall
 li a7,6
now:
 ecall
 bltu a0,s0,bad_clock
 # Eight positions in time. Illuminate one of four cells.
 andi t0,s0,12
 slli t0,t0,1
 li a0,0x2e2e2e2e
 li t1,0x52
 sll t1,t1,t0
 xor a0,a0,t1
 addi a1,s0,3
 li a7,3
submit:
 ecall
 li a7,2
give:
 ecall
 addi s0,s0,4
 li t0,32
 bltu s0,t0,sample
 li a7,4
finish:
 ecall
bad_clock:
 j bad_clock
