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
