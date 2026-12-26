# A03: a three-task kernel policy experiment, driven by bounded work syscalls.
# 3000: time, 3004: ready mask, 3008: owner (ID+1), 3012: waiter,
# 3016: inheritance enabled, 3020: records, 3024: dropped, 3028: deadline.
.globl _start
_start:
 li s0,0x3000
 li t0,0x20000300
 lbu t1,0(t0)
 sw t1,16(s0)
 lbu t1,4(t0)
 sw t1,28(s0)
 li s1,0
 li s2,0x8000
 li s3,0x4000
boot_task:
 li t0,0x20000000
 li t1,0x20000200
 mv t2,s2
copy:
 lw t3,0(t0)
 sw t3,0(t2)
 addi t0,t0,4
 addi t2,t2,4
 bne t0,t1,copy
 li t0,0x20000300
 add t1,t0,s1
 lbu t1,1(t1)
 sw t1,40(s3)
 lbu t1,3(t0)
 sw t1,44(s3)
 sw s1,36(s3)
 li t1,0x8ff0
 sw t1,4(s3)
 li t1,0x8000
 sw t1,124(s3)
 li t1,4096
 add s2,s2,t1
 addi s3,s3,256
 addi s1,s1,1
 li t1,3
 blt s1,t1,boot_task
 li t0,1
 sw t0,4(s0)
 li t0,0x200
 csrw mtvec,t0
 li s1,0
 li s2,0
 j dispatch
 .org 0x200
 .include "kernel/enter.inc"
 csrr t0,mcause
 li t1,8
 bne t0,t1,panic
 li s0,0x3000
 csrr s1,0x7c0
 lw s2,4(s0)
 lw s3,8(s0)
 lw s4,12(s0)
 lw s5,0(s0)
 # Caller, ready mask, owner, waiter, syscall, effective priority and payload.
 lw t0,20(s0)
 li t1,128
 bgeu t0,t1,overflow
 slli t1,t0,5
 li t2,0x5000
 add t2,t2,t1
 sw s5,0(t2)
 sw s1,4(t2)
 sw s2,8(t2)
 sw s3,12(t2)
 sw s4,16(t2)
 sw a7,20(t2)
 sw a0,24(t2)
 lw t1,32(s0)
 sw t1,28(t2)
 addi t0,t0,1
 sw t0,20(s0)
 lw t0,124(t6)
 addi t0,t0,4
 sw t0,124(t6)
 beqz a7,advance
 li t0,1
 beq a7,t0,lock
 li t0,2
 beq a7,t0,unlock
 li t0,3
 beq a7,t0,frame
 li t0,4
 bne a7,t0,panic
 addi t0,s1,1
 beq s3,t0,panic
 j remove
lock:
 beqz s3,available
 bnez s4,panic
 addi s4,s1,1
 beq s4,s3,panic
remove:
 li t0,1
 sll t0,t0,s1
 xor s2,s2,t0
 j advance
available:
 addi s3,s1,1
 j advance
unlock:
 addi t0,s1,1
 bne t0,s3,panic
 mv s3,s4
 beqz s4,advance
 addi t0,s4,-1
 li t1,1
 sll t1,t1,t0
 or s2,s2,t1
 li s4,0
 j advance
frame:
 li t0,3
 bne s3,t0,panic
 sw a0,36(s0)
advance:
 addi s5,s5,1
 sw s5,0(s0)
 li t0,1
 bne s5,t0,choose
 ori s2,s2,6
choose:
 sw s2,4(s0)
 sw s3,8(s0)
 sw s4,12(s0)
 beqz s2,complete
 lw t0,16(s0)
 beqz t0,normal
 beqz s4,normal
 addi s1,s3,-1
 addi s2,s4,-1
 j dispatch
normal:
 li s1,2
 andi t0,s2,4
 bnez t0,found
 li s1,1
 andi t0,s2,2
 bnez t0,found
 li s1,0
found:
 mv s2,s1
dispatch:
 sw s2,32(s0)
 csrw 0x7c0,s1
 li t6,0x4000
 slli t0,s1,8
 add t6,t6,t0
 csrw mscratch,t6
 j resume
complete:
 lw t0,36(s0)
 li t1,0x10000000
 sb t0,0(t1)
 srli t0,t0,8
 sb t0,0(t1)
 srli t0,t0,8
 sb t0,0(t1)
 li t0,10
 sb t0,0(t1)
 j halt
overflow:
 li t0,1
 sw t0,24(s0)
panic:
 li t1,0x10000000
 li t0,33
 sb t0,0(t1)
halt:
 li t0,1
 sw t0,4(t1)
 .include "kernel/resume.inc"
