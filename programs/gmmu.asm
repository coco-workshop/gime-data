* GMMU: how a GIME reads back its MMU page registers ($FFA0-$FFAF): which bits it drives. (photo of the screen)
* Checks whether bits 7-6 are stored, driven as 0, or left floating (whatever was last on the data bus).
* Each value is written to $FFA8 (task 1, not the running task) and read back two ways that leave different bytes on
* the bus just before the read:
*   EXT  LDA $FFA8   the byte before the read is the address's low byte, $A8 (bits 7-6 = 10)
*   IDX  LDA ,X      the cycle before the read is the CPU's dead cycle at $FFFF
* If bits 7-6 are stored, both columns equal the value written. If the GIME drives them as 0, both show bits 7-6 = 00.
* If they float, the two columns differ in bits 7-6 and do not follow the value written. Bits 5-0 should always match.
* Rows A0 and A8: $FFA0-$FFA7 and $FFA8-$FFAF as set here ($38-$3F), read EXT. Repeats; PASS counts. Interrupts off,
* 1.79 MHz, CoCo-compatible text screen.
* LOADM"GMMU":EXEC     Reset to leave. Builds with lwasm. Copyright (c) 2026 Daniel Spears. GPL-3.0-or-later.

PASS    equ     $2F02
SCREEN  equ     $0400

        org     $3000
start   orcc    #$50            interrupts off
        lds     #$2F00
* GIME: CoCo-compatible video, MMU on, GIME IRQ on, FIRQ off, vector RAM, standard SCS
        lda     #$EC
        sta     $FF90
        clra
        sta     $FF91           task 0, timer on the line clock
        sta     $FF92
        sta     $FF93
        sta     $FF94
        sta     $FF95
        sta     $FF98
        sta     $FF99
        sta     $FF9A
        sta     $FF9B
        sta     $FF9E
        sta     $FF9F
        lda     #$0F            $FF9C and $FF9D as BASIC sets them (its table at $C22E):
        sta     $FF9C           vertical scroll $0F, and the CoCo-mode screen in the
        lda     #$E0            top 64K ($70000), where SAM $0400 points
        sta     $FF9D
* MMU: both tasks map $38-$3F, as BASIC does
        ldx     #$FFA0
        ldb     #16
        lda     #$38
mmu     sta     ,x+
        inca
        cmpa    #$40
        bne     mmu2
        lda     #$38
mmu2    decb
        bne     mmu
* SAM: text mode, display at $0400
        sta     $FFC0
        sta     $FFC2
        sta     $FFC4
        sta     $FFC6
        sta     $FFC9
        sta     $FFCA
        sta     $FFCC
        sta     $FFCE
        sta     $FFD0
        sta     $FFD2
* PIA0: interrupts off and flags cleared. Its IRQA/IRQB share the CPU's /IRQ line with the GIME,
* and BASIC leaves the field-sync interrupt on, which would hold /IRQ low and hide the GIME's.
        lda     #$34            data register, CA2/CB2 out low, CA1/CB1 interrupts off
        sta     $FF01
        sta     $FF03
        lda     $FF00           clear the HS and FS flags
        lda     $FF02
* PIA1: port A bits 7-1 out (DAC: markers), port B bits 7-3 out (VDG text, sound off)
        lda     #$30
        sta     $FF21
        lda     #$FE
        sta     $FF20
        lda     #$34
        sta     $FF21
        lda     #$02
        sta     $FF20
        lda     #$30
        sta     $FF23
        lda     #$F8
        sta     $FF22
        lda     #$34
        sta     $FF23
        clra
        sta     $FF22
        sta     $FFD9           1.79 MHz

        ldx     #SCREEN
        lda     #$60
cls     sta     ,x+
        cmpx    #SCREEN+512
        bne     cls
        ldx     #SCREEN
        ldu     #title
        jsr     prstr
        ldx     #SCREEN+64
        ldu     #lab1
        jsr     prstr
        ldx     #SCREEN+384
        ldu     #lab3
        jsr     prstr
        ldx     #SCREEN+416
        ldu     #lab4
        jsr     prstr
        ldx     #SCREEN+480
        ldu     #lab2
        jsr     prstr
        clr     PASS
* one pass: 8 values written to $FFA8, rows 3-10
pass    ldy     #vals
        ldx     #SCREEN+96
row     lda     ,y+
        pshs    x
        sta     $FFA8           write
        jsr     phex            show the value written
        leax    3,x
        lda     $FFA8           EXT read
        jsr     phex
        leax    3,x
        pshs    x
        ldx     #$FFA8
        lda     ,x              IDX read
        puls    x
        jsr     phex
        puls    x
        leax    32,x
        cmpy    #vals+8
        bne     row
        lda     #$38            put $FFA8 back
        sta     $FFA8
* rows A0 and A8: the 16 registers, read EXT, eight to a row (unrolled so every read is LDA $FFxx)
        ldx     #SCREEN+384+3
        lda     $FFA0
        bsr     ph1
        lda     $FFA1
        bsr     ph1
        lda     $FFA2
        bsr     ph1
        lda     $FFA3
        bsr     ph1
        lda     $FFA4
        bsr     ph1
        lda     $FFA5
        bsr     ph1
        lda     $FFA6
        bsr     ph1
        lda     $FFA7
        bsr     ph1
        ldx     #SCREEN+416+3
        lda     $FFA8
        bsr     ph1
        lda     $FFA9
        bsr     ph1
        lda     $FFAA
        bsr     ph1
        lda     $FFAB
        bsr     ph1
        lda     $FFAC
        bsr     ph1
        lda     $FFAD
        bsr     ph1
        lda     $FFAE
        bsr     ph1
        lda     $FFAF
        bsr     ph1
        inc     PASS
        ldx     #SCREEN+480+6
        lda     PASS
        jsr     phex
        jmp     pass

ph1     jsr     phex
        leax    1,x
        rts

* print the ASCII string at U (ends with 0) at X, as screen codes
prstr   lda     ,u+
        beq     prdone
        cmpa    #$40
        bhs     prch
        adda    #$40            digits, punctuation, space: +$40
prch    sta     ,x+
        bra     prstr
prdone  rts

* print A as two hex digits at X
phex    pshs    a
        lsra
        lsra
        lsra
        lsra
        bsr     nib
        puls    a
        anda    #$0F
nib     cmpa    #10
        blo     dig
        adda    #$37            A-F: screen codes $41-$46
        sta     ,x+
        rts
dig     adda    #$70            0-9: screen codes $70-$79
        sta     ,x+
        rts

title   fcc     "GMMU  MMU REGISTER READBACK"
        fcb     0
lab1    fcc     "WR   EXT  IDX   (VIA $FFA8)"
        fcb     0
lab3    fcc     "A0"
        fcb     0
lab4    fcc     "A8"
        fcb     0
lab2    fcc     "PASS:"
        fcb     0
vals    fcb     $00,$3F,$40,$80,$C0,$FF,$15,$EA

        end     start
