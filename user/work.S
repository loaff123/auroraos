# Same independently assembled program in three isolated virtual pages.
# a0 = task ID, a1 = work, a2 = whether the low task needs the mutex
 mv s0,a1
 li t0,2
 beq a0,t0,draw
 bnez a0,compute
 beqz a2,compute
 li a7,1
 ecall
 call_work:
 li a7,0
 ecall
 addi s0,s0,-1
 bnez s0,call_work
 li a7,2
 ecall
 j done
compute:
 li a7,0
 addi s1,s1,7
 ecall
 addi s0,s0,-1
 bnez s0,compute
 j done
draw:
 li a7,1
 ecall
 # Output a small text frame with a gauge hand in the middle.
 li a0,0x5d2f5b
 li a7,3
 ecall
 li a7,2
 ecall
done:
 li a7,4
 ecall
 j done
