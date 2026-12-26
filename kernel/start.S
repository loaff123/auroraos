# AuroraOS A02. No firmware. Kernel at zero, trap vector at 0x200.
.globl _start
_start:
 li sp, 0x7000
 li t0, 0x10000000
 li t1, 0x100
1:
 lbu a0, 0(t1)
 beqz a0, 2f
 sb a0, 0(t0)
 addi t1, t1, 1
 j 1b
2:
 # Copy fixed-position applications from the read-only initial file pack.
 li t1, 0x20000000
 li t2, 0x8000
 li t3, 0x9000
 li t4, 0x20000200
3:
 lw t5, 0(t1)
 sw t5, 0(t2)
 lw t5, 512(t1)
 sw t5, 0(t3)
 addi t1,t1,4
 addi t2,t2,4
 addi t3,t3,4
 bne t1,t4,3b
 li t0, 0x200
 csrw mtvec,t0
 li t0, 0x4000
 csrw mscratch,t0
 li t0, 0x8000
 csrw mepc,t0
 li t0,128
 csrw mie,t0
 csrw mstatus,t0
 li t0,0x10000000
 li t1,48
 sw t1,8(t0)
 li sp,0x8ff0
 mret
 .org 0x100
 .asciz "AuroraOS rv32 / build A02\n"
 .org 0x200
trap:
 # Swap scratch pointer for t6, then save all 31 user registers.
 csrrw t6,mscratch,t6
 .set offset,0
 .irp r,x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,x11,x12,x13,x14,x15,x16,x17,x18,x19,x20,x21,x22,x23,x24,x25,x26,x27,x28,x29,x30
 sw \r,offset(t6)
 .set offset,offset+4
 .endr
 csrr t0,mscratch
 sw t0,120(t6)
 csrw mscratch,t6
 csrr t0,mepc
 sw t0,124(t6)
 li t2,0x10000000
 csrr t0,mcause
 bltz t0,preempt
 li t1,8
 beq t0,t1,syscall
 li t1,7
 bne t0,t1,panic
 # A user store fault terminates task 1 and resumes the suspended task 0.
 csrr t0,0x7c0
 beqz t0,panic
 li t0,70
 sb t0,0(t2)
 li t0,0x3000
 li t1,1
 sw t1,0(t0)
 csrw 0x7c0,zero
 li t6,0x4000
 csrw mscratch,t6
 j resume
preempt:
 li t1,0x80000007
 bne t0,t1,panic
 li t0,84
 sb t0,0(t2)
 # A02 fixed two-task test. Task 1 starts with a zeroed saved context.
 li t6,0x4100
 csrw mscratch,t6
 li t1,1
 csrw 0x7c0,t1
 li t1,0x8000
 sw t1,124(t6)
 li t1,0x8ff0
 sw t1,4(t6)
 j resume
syscall:
 li t0,1
 beq a7,t0,write
 li t0,2
 bne a7,t0,panic
 li t1,0x3000
 lw t0,0(t1)
 beqz t0,panic
 li t0,10
 sb t0,0(t2)
 li t0,1
 sw t0,4(t2)
write:
 sb a0,0(t2)
 lw t0,124(t6)
 addi t0,t0,4
 sw t0,124(t6)
resume:
 lw t0,124(t6)
 csrw mepc,t0
 .set offset,0
 .irp r,x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,x11,x12,x13,x14,x15,x16,x17,x18,x19,x20,x21,x22,x23,x24,x25,x26,x27,x28,x29,x30
 lw \r,offset(t6)
 .set offset,offset+4
 .endr
 lw t6,120(t6)
 mret
panic:
 li t0,33
 sb t0,0(t2)
 li t0,1
 sw t0,4(t2)
