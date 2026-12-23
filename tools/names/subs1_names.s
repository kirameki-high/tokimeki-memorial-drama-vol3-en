! SUBS1.BIN (name entry) extension: player names typed in Latin letters are kept as plain ASCII,
! up to 8 letters, instead of 3 pre-drawn 12x12 glyphs.
!
! A name block (struct+0x14c surname, struct+0x1bc given name) in ASCII form holds:
!   +0 u32  count of mirror characters in the SJIS field (min(len,3)), so old code that reads it stays sane
!   +4 u32  MAGIC
!   +8      ASCII name, NUL terminated, at most 8 letters
! The SJIS field (struct+16 / +24) mirrors the first 3 letters, so "is the field empty" checks still work.
! First name first: field 0 (first box, cursor 0-3) edits the given name and field 1 (second box, cursor 4-7)
! the surname. The struct layout is the game's own, so dialogue, tabs and saves are unaffected.
! Linked at 0x06043a00 (appended to SUBS1.BIN); the game's literal pools are redirected to these entries.

        .set STRUCTP, 0x060435b8
        .set MODE,    0x06043578
        .set CUR,     0x0604357c
        .set CHAR,    0x06043570
        .set PENCIL,  0x060421c0
        .set MAGIC,   0xA54E4D21
        .set MAXLEN,  8

        .text
        .global my_rand0, my_rand1
        .global kprw, my_insert, my_bs, my_field, my_d374, my_glyph, my_frame, my_pencil

! ================================================================ typing a character
my_insert:
        sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov.l   r11,@-r15
        mov.l   r12,@-r15
        mov.l   r13,@-r15
        mov.l   L_mode,r1
        mov.l   @r1,r10
        mov     #1,r0
        cmp/hi  r0,r10
        bt      ins_orig
        bsr     fptrs
        nop
        mov.l   L_char,r1               ! character under the hand: hi byte at +1, lo at +0
        mov.b   @(1,r1),r0
        extu.b  r0,r12
        shll8   r12
        mov.b   @r1,r0
        extu.b  r0,r0
        or      r0,r12                  ! r12 = SJIS code
        bsr     is_asc
        nop
        movt    r5                      ! r5 = field already ASCII
        bsr     sj2a
        mov     r12,r4
        tst     r0,r0
        bf      ins_latin
        bsr     is_asc                  ! not a Latin character: leave Latin mode, then the original insert
        nop
        bf      ins_orig
        bsr     clear_field
        nop
        bra     ins_orig
        nop
ins_latin:
        mov     r0,r10                  ! r10 = ASCII character
        bsr     is_asc
        nop
        bt      1f
        bsr     clear_field             ! Latin into a Japanese field: start over in Latin mode
        nop
        mov.l   L_magic,r1
        mov.l   r1,@(4,r8)
        mov     #0,r0
        mov.b   r0,@(8,r8)
1:      mov     r8,r4
        bsr     strlen
        add     #8,r4
        mov     r0,r13                  ! r13 = length
        mov     #MAXLEN,r1
        cmp/hs  r1,r13
        bt      ins_full
        mov     r8,r2
        add     #8,r2
        add     r13,r2
        mov.b   r10,@r2                 ! append, then check it still fits the dialogue budget
        mov     #0,r0
        mov.b   r0,@(1,r2)
        mov     r8,r4
        bsr     kpr_width
        add     #8,r4
        mov.l   L_budget,r1
        cmp/hi  r1,r0
        bf      2f
        mov     r8,r2
        add     #8,r2
        add     r13,r2
        mov     #0,r0
        bra     ins_full
        mov.b   r0,@r2
2:      mov     #3,r1                   ! mirror the first 3 letters into the SJIS field
        cmp/hs  r1,r13
        bt      3f
        mov     r13,r2
        add     r2,r2
        add     r9,r2
        mov.w   r12,@r2
3:      mov     r13,r0
        add     #1,r0
        mov     #3,r1
        cmp/hi  r1,r0
        bf      4f
        mov     #3,r0
4:      mov.l   r0,@r8                  ! count
        add     r11,r0
        mov.l   L_cur,r1
        mov.l   r0,@r1
        bra     ins_snd
        mov     #2,r4
ins_full:
        mov     #3,r4
ins_snd:
        mov.l   L_sound,r0
        jsr     @r0
        mov     #0,r5
        bra     pop_ret
        nop
ins_orig:
        mov.l   L_oins,r3
pop_jmp:                                ! restore and tail-jump to r3
        mov.l   @r15+,r13
        mov.l   @r15+,r12
        mov.l   @r15+,r11
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        jmp     @r3
        nop
pop_ret:
        mov.l   @r15+,r13
        mov.l   @r15+,r12
        mov.l   @r15+,r11
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        rts
        mov     #1,r0

! ================================================================ B button (delete)
my_bs:
        sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov.l   r11,@-r15
        mov.l   r12,@-r15
        mov.l   r13,@-r15
        mov.l   L_mode,r1
        mov.l   @r1,r10
        mov     #1,r0
        cmp/hi  r0,r10
        bt      bs_orig
        bsr     fptrs
        nop
        bsr     is_asc
        nop
        bf      bs_orig
        mov     r8,r4
        bsr     strlen
        add     #8,r4
        mov     r0,r13
        tst     r13,r13
        bt      bs_empty
        add     #-1,r13
        mov     r8,r2
        add     #8,r2
        add     r13,r2
        mov     #0,r0
        mov.b   r0,@r2
        tst     r13,r13
        bt      bs_empty
        mov     #3,r1
        cmp/hs  r1,r13
        bt      1f
        mov     r13,r2
        add     r2,r2
        add     r9,r2
        mov.w   W_8140,r0
        mov.w   r0,@r2
        mov     r13,r0
        bra     2f
        nop
1:      mov     #3,r0
2:      mov.l   r0,@r8
        add     r11,r0
        mov.l   L_cur,r1
        mov.l   r0,@r1
        bra     ins_snd
        mov     #1,r4
bs_empty:
        bsr     clear_field
        nop
        bra     ins_snd
        mov     #1,r4
bs_orig:
        mov.l   L_obs,r3
        bra     pop_jmp
        nop

! ================================================================ OK on an empty box: a random Japanese name
! my_rand0 fills the given name (first box), my_rand1 the surname (second box), from the game's own lists
my_rand0:
        mov     #24,r7
        mov.l   L_given,r6
        mov.w   W_ngiven,r5
        bra     rnd
        nop
my_rand1:
        mov     #16,r7
        mov.l   L_sur,r6
        mov.w   W_nsur,r5
rnd:    sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov     r5,r8                   ! names in the list
        mov     r6,r9                   ! list of string pointers
        mov.l   L_structp,r1
        mov.l   @r1,r10
        mov.l   L_random,r0
        jsr     @r0
        add     r7,r10                  ! SJIS field
        mov.l   L_mix,r1                ! it is a running counter, so scramble it first
        mul.l   r1,r0
        sts     macl,r0
        shlr16  r0                      ! 16 bits * count / 65536
        mulu.w  r8,r0
        sts     macl,r0
        shlr16  r0
        shll2   r0
        mov.l   @(r0,r9),r1
        mov     #6,r2                   ! 3 characters
1:      mov.b   @r1+,r0
        mov.b   r0,@r10
        dt      r2
        bf/s    1b
        add     #1,r10
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        rts
        nop

        .align 2
L_given:   .long 0x0603c038
L_sur:     .long 0x0603b5f8
L_random:  .long 0x06008108
L_mix:     .long 0x9e3779b1
W_ngiven:  .short 203
W_nsur:    .short 247
        .align 2

! ================================================================ helpers
! fptrs: r10 = mode (0 given name, 1 surname) -> r8 = block, r9 = SJIS field, r11 = first cursor slot (uses r0)
fptrs:
        mov.l   L_structp,r0
        mov.l   @r0,r0
        tst     r10,r10
        bf      1f
        mov.w   W_1bc,r8
        add     r0,r8
        mov     r0,r9
        add     #24,r9
        rts
        mov     #0,r11
1:      mov.w   W_14c,r8
        add     r0,r8
        mov     r0,r9
        add     #16,r9
        rts
        mov     #4,r11

! is_asc: T = block r8 is in ASCII form (uses r0, r1)
is_asc:
        mov.l   @(4,r8),r0
        mov.l   L_magic,r1
        rts
        cmp/eq  r1,r0

! clear_field: r8 block, r9 SJIS field, r11 first slot -> empty, non-ASCII field (uses r0)
clear_field:
        mov     #0,r0
        mov.l   r0,@r8
        mov.l   r0,@(4,r8)
        mov.w   W_8140,r0
        mov.w   r0,@r9
        mov.w   r0,@(2,r9)
        mov.w   r0,@(4,r9)
        mov.l   L_cur,r0
        rts
        mov.l   r11,@r0

! strlen: r4 -> r0 (uses r1)
strlen:
        mov     #-1,r0
1:      mov.b   @r4+,r1
        tst     r1,r1
        bf/s    1b
        add     #1,r0
        rts
        nop

! kpr_width: r4 string -> r0 width in the dialogue font (uses r1-r3)
kpr_width:
        mov     #0,r0
        mov.l   L_kprw,r3
1:      mov.b   @r4+,r1
        extu.b  r1,r1
        tst     r1,r1
        bt      2f
        add     #-32,r1
        mov     #95,r2
        cmp/hs  r2,r1
        bt      1b
        add     r3,r1
        mov.b   @r1,r1
        extu.b  r1,r1
        bra     1b
        add     r1,r0
2:      rts
        nop

! sj2a: r4 SJIS code, r5 = field already Latin -> r0 ASCII or 0 (uses r1-r3)
sj2a:
        mov.w   W_8260,r1
        extu.w  r1,r1
        mov     r4,r0
        sub     r1,r0
        mov     #26,r2
        cmp/hs  r2,r0
        bt      1f
        rts
        add     #65,r0
1:      mov.w   W_8281,r1
        extu.w  r1,r1
        mov     r4,r0
        sub     r1,r0
        cmp/hs  r2,r0
        bt      2f
        rts
        add     #97,r0
2:      mov.w   W_824f,r1
        extu.w  r1,r1
        mov     r4,r0
        sub     r1,r0
        mov     #10,r2
        cmp/hs  r2,r0
        bt      3f
        rts
        add     #48,r0
3:      tst     r5,r5                   ! punctuation and space only inside a Latin name
        bt      5f
        mova    punct,r0
        mov     r0,r1
4:      mov.w   @r1+,r2
        extu.w  r2,r2
        tst     r2,r2
        bt      5f
        mov.w   @r1+,r3
        cmp/eq  r4,r2
        bf      4b
        rts
        mov     r3,r0
5:      rts
        mov     #0,r0

        .align 2
W_14c:  .short 0x014c
W_1bc:  .short 0x01bc
W_8140: .short 0x8140
W_8260: .short 0x8260
W_8281: .short 0x8281
W_824f: .short 0x824f
        .align 2
punct:  .short 0x8140, 0x20     ! space
        .short 0x817c, 0x2d     ! -
        .short 0x815d, 0x2d     ! hyphen
        .short 0x8144, 0x2e     ! .
        .short 0x8166, 0x27     ! '
        .short 0x8165, 0x27     ! '
        .short 0x8149, 0x21     ! !
        .short 0x8148, 0x3f     ! ?
        .short 0x8195, 0x26     ! &
        .short 0, 0
        .align 2
L_structp: .long STRUCTP
L_mode:    .long MODE
L_cur:     .long CUR
L_char:    .long CHAR
L_magic:   .long MAGIC
L_budget:  .long NAME_BUDGET
L_sound:   .long 0x0600ebe0
L_oins:    .long 0x060399b0
L_obs:     .long 0x06039a88
L_kprw:    .long kprw

! ================================================================ the name boxes on the entry screen
! wrapper for 0x0603cde8 (draw a string into a sprite): r4 sprite, r5 string, r6/r7 + stack as the original
my_field:
        mov.l   L2_structp,r0
        mov.l   @r0,r0
        tst     r0,r0
        bt      f_orig
        mov     r0,r1
        add     #16,r1
        cmp/eq  r1,r5
        bt      f_sur
        add     #8,r1
        cmp/eq  r1,r5
        bf      f_orig
        mov.w   W2_1bc,r1
        bra     f_chk
        add     r0,r1
f_sur:  mov.w   W2_14c,r1
        add     r0,r1
f_chk:  mov.l   @(4,r1),r0
        mov.l   L2_magic,r2
        cmp/eq  r2,r0
        bt      f_draw
f_orig: mov.l   L2_cde8,r0
        jmp     @r0
        nop
f_draw:
        sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov.l   r11,@-r15
        mov.l   r12,@-r15
        mov.l   r13,@-r15
        mov.l   r14,@-r15
        mov     r4,r8                   ! sprite
        mov     r1,r9                   ! block
        mov.w   @(20,r8),r0
        extu.w  r0,r10                  ! width px
        mov.w   @(22,r8),r0
        extu.w  r0,r11                  ! height
        mov     #2,r5                   ! 4bpp: px -> 16-bit words
        mov.l   L2_wtou,r0
        jsr     @r0
        mov     r10,r4
        mov     r0,r12
        add     r12,r12                 ! bytes per row
        mul.l   r12,r11
        sts     macl,r13                ! size
        mov.l   L2_alloc,r0
        jsr     @r0
        mov     r13,r4
        mov     r0,r14                  ! buffer
        mov     r14,r4
        mov     #0,r5
        mov.l   L2_memset,r0
        jsr     @r0
        mov     r13,r6
        mov.l   L2_par,r4
        mov.l   r14,@r4                 ! dst
        mov.l   r12,@(4,r4)             ! stride
        mov     #0,r0
        mov.l   r0,@(8,r4)              ! x0
        mov     #FIELD_Y0,r0
        mov.l   r0,@(12,r4)             ! y0
        mov.l   r10,@(16,r4)            ! max width
        mov     #0,r0
        mov.l   r0,@(20,r4)             ! left aligned
        mov     #2,r0
        mov.l   r0,@(24,r4)             ! 2bpp levels
        mov.l   L2_ffont,r0
        mov.l   r0,@(28,r4)
        mov     r9,r0
        add     #8,r0
        bsr     draw_text
        mov.l   r0,@(32,r4)
        mov     r8,r1
        add     #36,r1
        mov.w   @r1,r4
        extu.w  r4,r4
        shll2   r4
        add     r4,r4
        mov.l   L2_vram,r1
        or      r1,r4
        mov     r14,r5
        mov.l   L2_copy,r0
        jsr     @r0
        mov     r13,r6
        mov.l   L2_free,r0
        jsr     @r0
        mov     r14,r4
        mov.l   @r15+,r14
        mov.l   @r15+,r13
        mov.l   @r15+,r12
        mov.l   @r15+,r11
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        rts
        mov     #1,r0

! ================================================================ confirm screen
! wrapper for 0x0603d374 (draw a name into its glyph block): skip ASCII blocks
my_d374:
        mov.l   @(4,r4),r0
        mov.l   L2_magic,r1
        cmp/eq  r1,r0
        bt      1f
        mov.l   L2_d374,r0
        jmp     @r0
        nop
1:      rts
        nop

! which ASCII name goes on the speaker tab: given name first (like the other English tabs), else surname
! -> r0 = string or 0 (uses r0-r3)
tab_name:
        mov.l   L2_structp,r3
        mov.l   @r3,r3
        mov.l   L2_magic,r1
        mov.w   W2_1bc,r2
        add     r3,r2
        mov.l   @(4,r2),r0
        cmp/eq  r1,r0
        bt      1f
        mov.w   W2_14c,r2
        add     r3,r2
        mov.l   @(4,r2),r0
        cmp/eq  r1,r0
        bt      1f
        rts
        mov     #0,r0
1:      mov     r2,r0
        rts
        add     #8,r0

! wrapper for 0x06039890 (copy one name glyph onto the tab): skipped when the tab shows an ASCII name
my_glyph:
        sts.l   pr,@-r15
        bsr     tab_name
        nop
        lds.l   @r15+,pr
        tst     r0,r0
        bf      1f
        mov.l   L2_glyph,r0
        jmp     @r0
        nop
1:      rts
        nop

! wrapper for 0x06039848 (tab frame): draw the frame, then the ASCII name
my_frame:
        sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov.l   r11,@-r15
        mov.l   r12,@-r15
        mov.l   r13,@-r15
        mov.l   r14,@-r15
        mov     r4,r8
        mov.l   L2_frame,r0
        jsr     @r0
        nop
        bsr     tab_name
        nop
        tst     r0,r0
        bt      9f
        mov.l   L2_par,r4
        mov.l   r0,@(32,r4)
        mov.l   r8,@r4
        mov     #20,r0
        mov.l   r0,@(4,r4)
        mov     #2,r0
        mov.l   r0,@(8,r4)
        mov     #TAB_Y0,r0
        mov.l   r0,@(12,r4)
        mov     #36,r0
        mov.l   r0,@(16,r4)
        mov     #1,r0
        mov.l   r0,@(20,r4)
        mov     #0,r0
        mov.l   r0,@(24,r4)
        mov.l   L2_tfont,r0
        bsr     draw_text
        mov.l   r0,@(28,r4)
9:      mov.l   @r15+,r14
        mov.l   @r15+,r13
        mov.l   @r15+,r12
        mov.l   @r15+,r11
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        rts
        nop

! ================================================================ pencil marker position
! replaces the code at 0x0603c8ec that sets the pencil x from the cursor
my_pencil:
        sts.l   pr,@-r15
        mov.l   L2_cur,r1
        mov.l   @r1,r2
        mov.l   L2_structp,r3
        mov.l   @r3,r3
        mov     #3,r0
        cmp/hi  r0,r2
        bt      1f
        mov.w   W2_1bc,r4
        add     r3,r4
        bra     2f
        mov     #113,r6
1:      mov.w   W2_14c,r4
        add     r3,r4
        mov.w   W2_a9,r6
        add     #-4,r2
2:      mov.l   @(4,r4),r0
        mov.l   L2_magic,r1
        cmp/eq  r1,r0
        bf      3f
        add     #8,r4
        mov.l   L2_ffont,r5
        bsr     text_width
        nop
        mov     #48,r1
        cmp/hi  r1,r0
        bf      4f
        mov     r1,r0
4:      bra     5f
        add     r0,r6
3:      shll2   r2
        shll2   r2
        add     r2,r6
5:      mov.l   L2_pencil,r1
        mov.l   r6,@r1
        lds.l   @r15+,pr
        rts
        nop

        .align 2
W2_14c: .short 0x014c
W2_1bc: .short 0x01bc
W2_a9:  .short 0x00a9
        .align 2
L2_structp: .long STRUCTP
L2_cur:     .long CUR
L2_pencil:  .long PENCIL
L2_magic:   .long MAGIC
L2_cde8:    .long 0x0603cde8
L2_d374:    .long 0x0603d374
L2_glyph:   .long 0x06039890
L2_frame:   .long 0x06039848
L2_wtou:    .long 0x060250c4
L2_alloc:   .long 0x0603d56c
L2_memset:  .long 0x0601e458
L2_copy:    .long 0x0601e50c
L2_free:    .long 0x0603d750
L2_vram:    .long 0x25c00000
L2_par:     .long par
L2_ffont:   .long field_font
L2_tfont:   .long tab_font

! ================================================================ text renderer
! text_width: r4 string, r5 font -> r0 total advance (uses r1, r2)
text_width:
        mov     #0,r0
1:      mov.b   @r4+,r1
        extu.b  r1,r1
        tst     r1,r1
        bt      2f
        add     #-32,r1
        mov     #95,r2
        cmp/hs  r2,r1
        bt      1b
        shll2   r1
        add     r5,r1
        add     #6,r1
        mov.b   @r1,r1
        extu.b  r1,r1
        bra     1b
        add     r1,r0
2:      rts
        nop

! next_valid: r4 -> r4 at the next char that has a glyph (or the NUL) (uses r1, r2)
next_valid:
        mov.b   @r4,r1
        extu.b  r1,r1
        tst     r1,r1
        bt      1f
        add     #-32,r1
        mov     #95,r2
        cmp/hs  r2,r1
        bf      1f
        bra     next_valid
        add     #1,r4
1:      rts
        nop

! draw_text(r4 = par): par = dst, stride, x0, y0, maxw, center, shift, font, string.
! Writes 4bpp pixels (high nibble = left). A string wider than maxw is squeezed to fit.
draw_text:
        sts.l   pr,@-r15
        mov.l   r8,@-r15
        mov.l   r9,@-r15
        mov.l   r10,@-r15
        mov.l   r11,@-r15
        mov.l   r12,@-r15
        mov.l   r13,@-r15
        mov.l   r14,@-r15
        mov     r4,r14
        mov.l   @(28,r14),r5
        mov.l   @(32,r14),r4
        bsr     text_width
        nop
        tst     r0,r0
        bt      dt_done
        mov     r0,r12                  ! r12 = T (source width)
        mov.l   @(16,r14),r1
        mov     r12,r11                 ! r11 = out width = min(T, maxw)
        cmp/hi  r1,r11
        bf      1f
        mov     r1,r11
1:      mov.l   @(8,r14),r10            ! r10 = x
        mov.l   @(20,r14),r0
        tst     r0,r0
        bt      2f
        sub     r11,r1
        shar    r1
        add     r1,r10
2:      mov.l   @(32,r14),r4
        bsr     next_valid
        nop
        mov     r4,r9                   ! r9 = current char
        mov     #0,r8                   ! r8 = column in char
        mov     #0,r13                  ! r13 = DDA accumulator
        mov.l   r11,@(36,r14)           ! columns left
dt_col:
        ! glyph column pointer -> r7, advance -> r6, height -> r5
        mov.l   @(28,r14),r3
        mov.b   @r3,r5
        extu.b  r5,r5
        mov.b   @r9,r1
        extu.b  r1,r1
        add     #-32,r1
        shll2   r1
        add     r3,r1
        add     #4,r1
        mov.w   @r1,r7
        extu.w  r7,r7
        add     r3,r7
        add     r8,r7
        mov.b   @(2,r1),r0
        extu.b  r0,r6
        mov.l   @(12,r14),r4            ! r4 = y
dt_row:
        mov.b   @r7,r0
        extu.b  r0,r0
        mov.l   @(24,r14),r1
        tst     r1,r1
        bt      3f
        shlr2   r0
3:      tst     r0,r0
        bt      dt_next
        mov     r0,r2                   ! r2 = level
        mov.l   @(4,r14),r1
        mul.l   r1,r4
        sts     macl,r3
        mov     r10,r1
        shlr    r1
        add     r1,r3
        mov.l   @r14,r1
        add     r1,r3                   ! r3 = byte address
        mov.b   @r3,r1
        mov     r10,r0
        tst     #1,r0
        bf      4f
        shll2   r2
        shll2   r2
        mov     #15,r0
        bra     5f
        and     r0,r1
4:      mov     #-16,r0
        and     r0,r1
5:      or      r2,r1
        mov.b   r1,@r3
dt_next:
        add     r6,r7
        dt      r5
        bf/s    dt_row
        add     #1,r4
        ! next output column: step the source by T/out
        add     #1,r10
        add     r12,r13
6:      cmp/hs  r11,r13
        bf      8f
        sub     r11,r13
        add     #1,r8
        cmp/hs  r6,r8
        bf      6b
        mov     #0,r8
        mov     r9,r4
        bsr     next_valid
        add     #1,r4
        mov     r4,r9
        mov.b   @r9,r0
        tst     r0,r0
        bt      dt_done
        ! reload the new char's advance into r6
        mov.l   @(28,r14),r3
        extu.b  r0,r1
        add     #-32,r1
        shll2   r1
        add     r3,r1
        mov.b   @(6,r1),r0
        bra     6b
        extu.b  r0,r6
8:      mov.l   @(36,r14),r0
        dt      r0
        bf/s    dt_col
        mov.l   r0,@(36,r14)
dt_done:
        mov.l   @r15+,r14
        mov.l   @r15+,r13
        mov.l   @r15+,r12
        mov.l   @r15+,r11
        mov.l   @r15+,r10
        mov.l   @r15+,r9
        mov.l   @r15+,r8
        lds.l   @r15+,pr
        rts
        nop

        .align 2
par:    .space 40
kprw:   .space 95               ! KPRFONT.MDB ASCII widths, filled in by apply_names.py from the disc
        .align 2
field_font: .incbin "field.fnt"
        .align 2
tab_font:   .incbin "tab.fnt"
        .align 2
