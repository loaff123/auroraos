 li s1, 0x8a00
 li t0,0x77
 sw t0,0(s1)
 li t0,0x3000
 sw zero,0(t0)
1:
 j 1b
