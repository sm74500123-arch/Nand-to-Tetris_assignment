// Box.asm - while any key is pressed, show a black box on the screen.
// K = 41
// Top row    = K = 41
// Height     = 20 rows
// Width      = (K mod 4) + 1 = 2 words = 32 pixels
// First word = SCREEN + 32*K = 16384 + 32*41 = 17696

(LOOP)
    @color
    M=0          // white by default
    @KBD
    D=M
    @DRAW
    D;JEQ        // no key: stay white
    @color
    M=-1         // key pressed: black

(DRAW)
    @17696       // CHANGE for K: first word of the box
    D=A
    @rowStart
    M=D
    @20          // height in rows
    D=A
    @rows
    M=D

(ROW)
    @rowStart
    D=M
    @address
    M=D
    @2           // CHANGE for K: width in words
    D=A
    @words
    M=D

(WORD)
    @color
    D=M
    @address
    A=M
    M=D          // paint 16 pixels
    @address
    M=M+1
    @words
    MD=M-1
    @WORD
    D;JGT

    @32          // one screen row = 32 words
    D=A
    @rowStart
    M=D+M
    @rows
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP
