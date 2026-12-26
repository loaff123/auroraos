# A04. M-mode state at 0x1800. Tasks 0..3 and idle 4.
# s0 tick, s1 runnable, s2 sleeping, s3 alive, s4 owner+1,
# s5 waiter+1, s6 bank map, s7 trace cursor, s8 policy, s9 globals.
 li s9,0x1800
 li s1,15
 li s3,15
 li s7,0x4000
 li s10,0x20000e00
 lw s8,12(s10)
 li s11,0
spawn:
 jal ra,alloc
 slli t0,s11,8
 li t1,0x2000
 add t0,t0,t1
 sw a0,128(t0)
 li t1,0x8000
 sw t1,124(t0)
 li t2,0x8ff0
 sw t2,4(t0)
 sw s11,36(t0)
 li t2,2
 bgeu s11,t2,no_work
 slli t2,s11,2
 add t2,t2,s10
 lw t2,0(t2)
 sw t2,40(t0)
no_work:
 lw t2,8(s10)
 sw t2,44(t0)
 slli t2,a0,12
 add t2,t2,t1
 li t3,0x20000000
 slli t4,s11,9
 add t3,t3,t4
 li t4,128
copy:
 lw t5,0(t3)
 sw t5,0(t2)
 addi t2,t2,4
 addi t3,t3,4
 addi t4,t4,-1
 bnez t4,copy
 addi s11,s11,1
 li t0,5
 blt s11,t0,spawn
 li t0,0x200
 csrw mtvec,t0
 li t0,128
 csrw mie,t0
 csrw mstatus,t0
 j dispatch

alloc:
 li a0,0
 li t0,1
find:
 and t1,s6,t0
 beqz t1,reserve
 slli t0,t0,1
 addi a0,a0,1
 li t1,8
 blt a0,t1,find
 j fail
reserve:
 or s6,s6,t0
 ret
free:
 li t0,1
 sll t0,t0,a0
 and t1,t0,s6
 beqz t1,fail
 xor s6,s6,t0
 slli t0,a0,12
 li t1,0x8000
 add t0,t0,t1
 li t1,1024
scrub:
 sw zero,0(t0)
 addi t0,t0,4
 addi t1,t1,-1
 bnez t1,scrub
 ret

.org 0x200
.include "kernel/enter.inc"
 li s9,0x1800
 lw s0,32(s9)
 lw s1,36(s9)
 lw s2,40(s9)
 lw s3,44(s9)
 lw s4,48(s9)
 lw s5,52(s9)
 lw s6,56(s9)
 lw s7,60(s9)
 lw s8,64(s9)
 lw s10,0(s9)
 lw s11,4(s9)
 csrr t0,mcause
 li t1,0x80000007
 li t2,0
 beq t0,t1,record
 li t1,7
 li t2,8
 beq t0,t1,record
 li t1,8
 bne t0,t1,fail
 lw t2,64(t6)
 addi t1,t2,-1
 li t3,7
 bgeu t1,t3,fail
record:
 li t1,0x8000
 bgeu s7,t1,lost
 sw s0,0(s7)
 sw s10,4(s7)
 sw s1,8(s7)
 sw s4,12(s7)
 sw s5,16(s7)
 sw t2,20(s7)
 lw t1,36(t6)
 sw t1,24(s7)
 lw t3,40(t6)
 sw t3,28(s7)
 sw s11,32(s7)
 lw t3,124(t6)
 sw t3,36(s7)
 sw s2,40(s7)
 sw s3,44(s7)
 sw s6,48(s7)
 sw t0,52(s7)
 lw t4,128(t6)
 sw t4,56(s7)
 lw t4,8(s9)
 sw t4,60(s7)
 addi s7,s7,64
 beqz t2,irq
 addi t3,t3,4
 sw t3,124(t6)
 li t3,1
 sll t4,t3,s10
 addi t5,s10,1
 beq t2,t3,acquire
 li t3,2
 beq t2,t3,release
 li t3,3
 beq t2,t3,paint
 li t3,4
 beq t2,t3,exit
 li t3,5
 beq t2,t3,sleep
 li t3,6
 beq t2,t3,time
 li t3,7
 beq t2,t3,dispatch
 li t3,3
 bne s10,t3,fail
 j exit
acquire:
 beq s4,t5,fail
 bnez s5,fail
 beqz s4,taken
 mv s5,t5
 xor s1,s1,t4
 j dispatch
taken:
 mv s4,t5
 j dispatch
release:
 bne s4,t5,fail
 mv s4,s5
 beqz s5,dispatch
 addi t0,s5,-1
 li t1,1
 sll t1,t1,t0
 or s1,s1,t1
 li s5,0
 j dispatch
paint:
 bne s4,t5,fail
 j dispatch
time:
 sw s0,36(t6)
 j dispatch
sleep:
 beq s4,t5,fail
 bgeu s0,t1,dispatch
 sw t1,132(t6)
 or s2,s2,t4
 xor s1,s1,t4
 j dispatch
exit:
 beq s4,t5,fail
 xor s3,s3,t4
 xor s1,s1,t4
 lw a0,128(t6)
 jal ra,free
 beqz s3,done
 j dispatch
irq:
 addi s0,s0,1
 li t0,1
 li t1,0x2000
 li t2,16
wake:
 and t3,s2,t0
 beqz t3,skip
 lw t3,132(t1)
 bltu s0,t3,skip
 xor s2,s2,t0
 or s1,s1,t0
skip:
 slli t0,t0,1
 addi t1,t1,256
 blt t0,t2,wake
dispatch:
 li s10,4
 li s11,0
 li t0,0
 li t1,1
choose:
 and t2,s1,t1
 beqz t2,next
 addi t3,t0,1
 beqz s8,rank
 bne t3,s4,rank
 bgeu t3,s5,rank
 mv t3,s5
rank:
 bgeu s11,t3,next
 mv s11,t3
 mv s10,t0
next:
 addi t0,t0,1
 slli t1,t1,1
 li t2,4
 blt t0,t2,choose
 sw s0,32(s9)
 sw s1,36(s9)
 sw s2,40(s9)
 sw s3,44(s9)
 sw s4,48(s9)
 sw s5,52(s9)
 sw s6,56(s9)
 sw s7,60(s9)
 sw s8,64(s9)
 sw s10,0(s9)
 sw s11,4(s9)
 slli t0,s10,8
 li t6,0x2000
 add t6,t6,t0
 csrw mscratch,t6
 lw t0,128(t6)
 csrw 0x7c0,t0
 li t0,0x10000000
 li t1,163
 sw t1,8(t0)
.include "kernel/resume.inc"
done:
 li a0,4
 jal ra,free
 bnez s6,fail
 jal ra,alloc
 bnez a0,fail
 jal ra,free
 sw s6,12(s9)
 sw s7,16(s9)
 li t0,0x10000000
 li t1,0x4000
emit:
 beq t1,s7,halt
 lw t2,20(t1)
 li t3,7
 beq t2,t3,one
 li t3,3
 bne t2,t3,advance
 lw t3,24(t1)
 sb t3,0(t0)
 srli t3,t3,8
 sb t3,0(t0)
 srli t3,t3,8
 sb t3,0(t0)
 srli t3,t3,8
 sb t3,0(t0)
 li t3,10
 sb t3,0(t0)
 j advance
one:
 lw t3,24(t1)
 sb t3,0(t0)
advance:
 addi t1,t1,64
 j emit
lost:
 li t0,1
 sw t0,8(s9)
fail:
 li t0,0x10000000
 li t1,33
 sb t1,0(t0)
halt:
 li t1,1
 sw t1,4(t0)
