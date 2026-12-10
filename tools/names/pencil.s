! 0x0603c8ec: call my_pencil instead of setting the pencil x from the cursor, then resume at 0x0603c916
        .text
        mov.l   Lp,r0
        jsr     @r0
        mov     r15,r14
        mov.l   Lc,r7
        bra     resume
        nop
        .align 2
Lp:     .long my_pencil
Lc:     .long 0x0604357c
        .org 0x2a
resume:
