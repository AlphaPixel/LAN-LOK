' Timer calibration removed - use a const for delays to match original timing
' One time delay unit approximately equals one sixteenth of a second
CONST time_delay_unit = .065663

' Global arrays
DIM playTbl!(50, 6)		' Player name pointers and statistics
DIM compStat!(10, 5)	' computer status array (10 computers x 5 attrs)


' Pre-intro credits screen
CLS 0
COLOR 14
LOCATE 8, 15
PRINT "               *****  LAN-LOK  *****"
_DELAY time_delay_unit * 24		' 1.5 seconds
COLOR 9
LOCATE 12, 15
PRINT "          by Mark Chappell and Shane Maloney"
_DELAY time_delay_unit * 24		' 1.5 seconds
COLOR 12
LOCATE 16, 14
PRINT "   Developed at Palmer Station, February-March 1991"
_DELAY time_delay_unit * 24		' 1.5 seconds

' Init graphics and random engine
SCREEN 12
RANDOMIZE TIMER

' Init players array
GOSUB LoadPlayersFile

StartIntro:
CLS 0

' Play the LAN-LOK letter animation
' Sounds are just random bleeps
SOUND RND * 600 + 40, 3

' Clear screen to cyan
LINE (0, 0)-(640, 444), 3, BF

' Draw first L
LINE (40, 30)-(30, 150), 4: LINE (44, 30)-(26, 150), 4: LINE (38, 30)-(31, 150), 4: LINE (30, 150)-(80, 140), 4: LINE (26, 149)-(76, 137), 4

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw A
LINE (110, 135)-(140, 20), 4: LINE (105, 128)-(135, 24), 4: LINE (107, 130)-(137, 22), 4: LINE (134, 20)-(160, 134), 4
LINE (130, 22)-(155, 136), 4: LINE (120, 70)-(140, 75), 4: LINE (115, 74)-(145, 74), 4: LINE (114, 76)-(146, 76), 4

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw N
LINE (200, 20)-(190, 134), 4: LINE (197, 22)-(192, 136), 4: LINE (204, 21)-(195, 136), 4: LINE (200, 20)-(240, 150), 4
LINE (198, 20)-(235, 140), 4: LINE (197, 19)-(236, 144), 4: LINE (235, 145)-(240, 20), 4: LINE (233, 144)-(235, 23), 4

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw -
LINE (260, 80)-(290, 80), 4: LINE (260, 76)-(289, 82), 4: LINE (259, 82)-(292, 84), 4

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw second L
LINE (330, 24)-(325, 140), 4: LINE (326, 22)-(333, 143), 4: LINE (324, 138)-(390, 140), 4: LINE (320, 140)-(392, 135), 4: LINE (319, 142)-(393, 142), 4

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw O
CIRCLE (440, 78), 65, 4, , , 1.5: CIRCLE (437, 79), 66, 4, , , 1.4: CIRCLE (433, 77), 63, 4, , , 1.3

_DELAY time_delay_unit*4	' Quarter second
SOUND RND * 600 + 40, 3

' Draw K
LINE (520, 20)-(535, 143), 4: LINE (522, 21)-(534, 142), 4: LINE (518, 23)-(530, 140), 4: LINE (520, 80)-(570, 24), 4
LINE (518, 82)-(574, 23), 4: LINE (517, 85)-(570, 20), 4: LINE (517, 74)-(575, 144), 4: LINE (516, 70)-(580, 145), 4: LINE (515, 72)-(583, 142), 4

' Draw (C)
FOR loopI! = 15 TO 18
CIRCLE (600, 80), loopI!, 1
NEXT loopI!
FOR loopI! = 8 TO 11
CIRCLE (600, 80), loopI!, 1, .5, 5.8
NEXT loopI!

_DELAY time_delay_unit*16

' Draw first text box
LINE (10, 162)-(350, 260), 0, BF
COLOR 14
LOCATE 14, 5
SOUND 1200, 3
PRINT "Use your Computer skills"
LINE (260, 170)-(330, 250), 14, BF

' Computer icon in first text box
computerScreenColor! = 1!
drawX! = 270
drawY! = 180
GOSUB DrawComputer

computerScreenColor! = 0
_DELAY time_delay_unit*16
SOUND 800, 3

' Draw second text box
LINE (280, 275)-(630, 330), 0, BF
drawX! = 410
drawY! = 50
COLOR 12
LOCATE 19, 50
PRINT "to defeat ";
COLOR 2
PRINT "`Evil Al'"
LOCATE 20, 38
_DELAY time_delay_unit*8
SOUND 200, 4

' Draw Al animation
GOSUB DrawAlAnimation

' Draw arrow flashing
drawClr! = 15: GOSUB DrawFlashingArrow: GOSUB ClearFlashingArrow
drawClr! = 13: GOSUB DrawFlashingArrow: GOSUB ClearFlashingArrow
drawClr! = 12: GOSUB DrawFlashingArrow: GOSUB ClearFlashingArrow
drawClr! = 13: GOSUB DrawFlashingArrow: GOSUB ClearFlashingArrow
drawClr! = 4: GOSUB DrawFlashingArrow

_DELAY time_delay_unit*8
SOUND 900, 3
COLOR 10
PRINT "The noxious, noisome, nasty Network Narc"
_DELAY time_delay_unit*16   

' Draw third text box
LINE (10, 370)-(630, 410), 0, BF
COLOR 11
LOCATE 25, 4
' Compute sound
FOR F003a! = 1 TO 8
fanSndF! = RND * 1500 + 40
SOUND fanSndF!, 1
NEXT F003a!

PRINT "and";
COLOR 13
PRINT " IRREVOCABLY CRASH";
COLOR 11
PRINT " your reliable, user-friendly  ";
COLOR 10
PRINT "`LOCAL  AREA  NETWORK'"

' Prompt and wait
LOCATE 29, 45
COLOR 15
PRINT "Hit any key to display the rules:";
WHILE LEN(keyIn$) = 0
keyIn$ = INKEY$
WEND
keyIn$ = ""

' Display the rules
CLS 0
COLOR 9
PRINT "                               L A N - L O K"
COLOR 7
PRINT "    The object of this contest is to try and crash the network by"; : COLOR 12: PRINT " disabling "
PRINT " as many of its computers as possible in 5 minutes."; : COLOR 7: PRINT "  You fight against the"
PRINT " efforts of"; : COLOR 2: PRINT " Evil Al"; : COLOR 7: PRINT ", who attempts to restore the machines.  He fixes them in"
PRINT " the same order that you wreck them.  You gain points by trashing a computer"
PRINT " but you lose points when "; : COLOR 2: PRINT "Al "; : COLOR 7: PRINT "fixes it.  So try to keep ahead of him."
PRINT
PRINT "     There are a total of eleven computers on the Network.  Yours is called "
COLOR 14: PRINT " SKUA "; : COLOR 13: PRINT "-- leave it alone!"; : COLOR 7: PRINT "  The other ten are legitimate targets for attack."
PRINT " Before you attack a computer you must "; : COLOR 15: PRINT "select "; : COLOR 7: PRINT "it.  Type `"; : COLOR 13: PRINT "select"; : COLOR 7: PRINT "' and hit"
PRINT " the ENTER key.  You are then asked the name of the target.  "; : COLOR 15: PRINT "Type it in"
COLOR 12: PRINT " EXACTLY "; : COLOR 15: PRINT "as it appears on the screen or you will get a nasty error message."
PRINT
COLOR 7: PRINT "     When you have selected a target, you can attack it in four ways:"
COLOR 14: PRINT "  (1 and 2)  The easiest methods (i.e. most likely to succeed) are to `"; : COLOR 13: PRINT "print"; : COLOR 14: PRINT "'"
PRINT "    or `"; : COLOR 13: PRINT "send mail"; : COLOR 7: PRINT "'.  With high probability, these actions lock the target's"
PRINT "    LAN connection or jam the printer.  "; : COLOR 2: PRINT "Al"; : COLOR 7: PRINT " takes 20-30 seconds to fix it."
COLOR 14: PRINT "  (3)  The third attack mode is to erase a directory with `"; : COLOR 13: PRINT "del *.*"; : COLOR 7: PRINT "'.  This"
PRINT "    is worth more points and takes longer to fix than a LAN lock, but it is"
PRINT "    less likely to succeed."
COLOR 14: PRINT "  (4)  The best (but most difficult) attack mode is to reformat the target's"
PRINT "    hard disk with `"; : COLOR 13: PRINT "format c:"; : COLOR 7: PRINT "'.  This is worth lots of points and takes a"
PRINT "    long time to fix.  "; : COLOR 12: PRINT "Killing Hobbs is even harder but worth more."
COLOR 7: PRINT
COLOR 14: PRINT "    You WIN"; : COLOR 7: PRINT " by"; : COLOR 2: PRINT " (1) reformatting Hobbs when you have more than 400 points;"
PRINT " (2) disabling 9 or more of the target computers at once; (3) attaining over  "
PRINT " 1000 points in a single game."
PRINT
COLOR 9: PRINT "    You LOSE"; : COLOR 7: PRINT " by"; : COLOR 2: PRINT " (1) ending with less than 60 points or (2) reformatting "; : COLOR 14: PRINT "SKUA.";
LINE (0, 0)-(639, 463), 14, B

' Prompt for start or exit
GOSUB PromptKeyOrExit

CLS 0
GOSUB ShowHighScoreTable
GOSUB SelectPlayer

' Initialize the main screen computer locations and names
compNames$ = "            lab     labstore    admin     Susi     Calvin    rabbit   library     ratt     Tfive     Hobbs             "
RANDOMIZE TIMER
FOR loopI! = 1 TO 5
compStat!(loopI!, 3) = 16
compStat!(loopI!, 4) = loopI! * 120 + -70
NEXT loopI!
FOR loopI! = 6 TO 10
compStat!(loopI!, 3) = 127
compStat!(loopI!, 4) = loopI! * 120 + -670
NEXT loopI!

' Clear the screen 
SCREEN 12

' Cyan background
LINE (0, 0)-(640, 480), 3, BF

' Draw computers and text labels
' Row 1
drawY! = 16
textY! = 6
compIdx! = 1
FOR drawX! = 50 TO 540 STEP 120
GOSUB DrawComputer
LOCATE textY!, drawX! / 8
compName$ = MID$(compNames$, 10 * compIdx!, 10)
PRINT compName$
compIdx! = compIdx! + 1
NEXT drawX!
' Row 2
drawY! = 127
textY! = 13
FOR drawX! = 50 TO 540 STEP 120
GOSUB DrawComputer
LOCATE textY!, drawX! / 8
compName$ = MID$(compNames$, 10 * compIdx!, 10)
PRINT compName$
compIdx! = compIdx! + 1
NEXT drawX!

' Draw status window
LINE (428, 235)-(638, 477), 0, BF
LINE (430, 237)-(636, 475), 14, B
LINE (430, 256)-(636, 256), 14
LINE (433, 441)-(634, 470), 14, B
COLOR 9
LOCATE 16, 58
PRINT "Network Status Board"
COLOR 15
LOCATE 18, 57: PRINT "lab:"
LOCATE 19, 57: PRINT "labstore:"
LOCATE 20, 57: PRINT "admin:"
LOCATE 21, 57: PRINT "Susi:"
LOCATE 22, 57: PRINT "Calvin:"
LOCATE 23, 57: PRINT "rabbit:"
LOCATE 24, 57: PRINT "library:"
LOCATE 25, 57: PRINT "ratt:"
LOCATE 26, 57: PRINT "Tfive:"
LOCATE 27, 57: PRINT "Hobbs:"
COLOR 2
FOR F003a! = 18 TO 27
LOCATE F003a!, 68: PRINT "O.K."
NEXT F003a!
COLOR 12
LOCATE 29, 56: PRINT playerName$; "'s SCORE:";
LOCATE 29, 74: PRINT 0;

LINE (10, 235)-(420, 350), 0, BF
LINE (12, 237)-(418, 348), 14, B

computerScreenColor! = 9

' Draw Al
drawX! = 30
drawY! = 263
GOSUB DrawAlAnimation

' Init Al's stats and display his scoreboard
alFixPJam! = 0
alFixLock! = 0
alFixEras! = 0
alFixFmt! = 0
LOCATE 16, 15
COLOR 14
PRINT "Scoreboard for "; : COLOR 2: PRINT "Evil Al"; : COLOR 14: PRINT ", Network Narc"
COLOR 3
LOCATE 18, 17: PRINT "Printers unjammed:"
LOCATE 19, 17: PRINT "Computers unlocked: "
LOCATE 20, 17: PRINT "Erasures restored: "
LOCATE 21, 17: PRINT "Hard disks reconstructed:  "
COLOR 13
LOCATE 18, 44: PRINT alFixPJam!
LOCATE 19, 44: PRINT alFixLock!
LOCATE 20, 44: PRINT alFixEras!
LOCATE 21, 44: PRINT alFixFmt!

' Player's command window
LINE (10, 355)-(420, 470), 0, BF
LINE (12, 357)-(418, 468), 14, B
LOCATE 24, 16
COLOR 2
PRINT "ENTER COMMANDS HERE"
COLOR 9
LOCATE 25, 6
PRINT "select, send mail, print, del *.*, format c:"
LOCATE 29, 4
COLOR 2
PRINT "TARGET COMPUTER:  ";
COLOR 14: PRINT "SKUA";
COLOR 12
LOCATE 29, 34
PRINT "TIME TO GO: ";
COLOR 13
PRINT "5.00";
LINE (19, 445)-(250, 465), 3, B
LINE (255, 445)-(414, 465), 12, B
LINE (30, 363)-(399, 404), 3, B
LINE (20, 410)-(414, 436), 15, B

' Game start sound
SOUND 500, 4
SOUND 300, 4
SOUND 500, 4
SOUND 300, 4

' Init score and time limit
gameEnd! = TIMER + 300
victoryFlag! = 0
loseFlag! = 0
score! = 0

MainGameLoop: 
' Update the timer and show prompt arrow
curTime! = TIMER
COLOR 15: LOCATE 27, 4: PRINT ">"
GOSUB LUpdTimer

' Check if time has run out
IF minsLeft! < 0 THEN GOTO GameOver

' Count damaged machines
dmgCount! = 0
FOR compI! = 1 TO 10
  drawX! = compStat!(compI!, 4)
  drawY! = compStat!(compI!, 3)
  IF compStat!(compI!, 1) = 0 THEN 
    ' working computer - draw screen
    GOSUB AnimateComputerScreenLines
  ELSE
    ' broken computer
    dmgCount! = dmgCount! + 1
    curTime! = TIMER
    alTarget! = compI!
    IF compStat!(compI!, 2) < curTime! THEN GOSUB AlFixedAMachine ' Fix timer expired
  END IF
NEXT compI!

' Check for win due to 9 machines broken
IF dmgCount! > 8 THEN GOSUB Victory
IF dmgCount! > 8 THEN GOTO ShowFinalScores

' Get key from user
keyIn$ = INKEY$
LOCATE 27, 6
IF keyIn$ = CHR$(13) THEN GOTO ProcessCommand
IF LEN(keyIn$) > 0 THEN PRINT "                                     "
IF LEN(keyIn$) > 0 THEN cmdBuf$ = cmdBuf$ + keyIn$
IF keyIn$ = CHR$(27) THEN END
LOCATE 27, 6
PRINT cmdBuf$

' Repeat the game loop
GOTO MainGameLoop

' Command processor
ProcessCommand:             
IF cmdBuf$ = "print" OR cmdBuf$ = "PRINT" THEN GOTO DoPrintCommand
IF cmdBuf$ = "select" OR cmdBuf$ = "SELECT" THEN GOTO DoSelectCommand
IF cmdBuf$ = "send mail" OR cmdBuf$ = "SEND MAIL" THEN GOTO DoMailCommand
IF cmdBuf$ = "del *.*" OR cmdBuf$ = "DEL *.*" THEN GOTO DoDeleteCommand
IF cmdBuf$ = "format c:" OR cmdBuf$ = "FORMAT C:" THEN GOTO DoFormatCommand
' Not a known command - scold the user
LOCATE 27, 6
SOUND 200, 4
cmdBuf$ = ""
COLOR 13
PRINT "SYNTAX ERROR, YOU MORON!!!"
GOSUB ResetSelection
target! = 0
GOTO MainGameLoop

' Command to select a target
DoSelectCommand: 
cmdBuf$ = ""
LOCATE 27, 6
PRINT "SELECT TARGET:"
SelLoop:
' Keep the computer animations going
FOR selI! = 1 TO 10
drawX! = compStat!(selI!, 4)
drawY! = compStat!(selI!, 3)
IF compStat!(selI!, 1) = 0 THEN GOSUB AnimateComputerScreenLines
NEXT selI!
' Process user input for select target
keyIn$ = INKEY$
IF keyIn$ = CHR$(13) THEN GOTO ParseSelectedName
IF LEN(keyIn$) > 0 THEN cmdBuf$ = cmdBuf$ + keyIn$
LOCATE 27, 21
PRINT cmdBuf$
GOTO SelLoop

ParseSelectedName:    
target! = 0
IF cmdBuf$ = "lab" THEN target! = 1
IF cmdBuf$ = "labstore" THEN target! = 2
IF cmdBuf$ = "admin" THEN target! = 3
IF cmdBuf$ = "Susi" THEN target! = 4
IF cmdBuf$ = "Calvin" THEN target! = 5
IF cmdBuf$ = "rabbit" THEN target! = 6
IF cmdBuf$ = "library" THEN target! = 7
IF cmdBuf$ = "ratt" THEN target! = 8
IF cmdBuf$ = "Tfive" THEN target! = 9
IF cmdBuf$ = "Hobbs" THEN target! = 10
IF target! = 0 THEN SOUND 150, 3
LOCATE 27, 6
COLOR 13
IF compStat!(target!, 1) <> 0 THEN
	' Oops - player tried to connect to a crashed system
	SOUND 400, 2
	SOUND 500, 2
	SOUND 300, 2
	SOUND 600, 2
	PRINT "MORON!!  THAT COMPUTER IS CRASHED!!"
	_DELAY time_delay_unit*24
	COLOR 10
	LOCATE 27, 6
	PRINT "YOUR COMPUTER IS TEMPORARILY LOCKED"

	' Base game had 500000 + 0-500000 cycles times delay cycle
	' At 2500 for 1/16 of a second, this is 200-400 seconds (3200-6400 delay units)
	_DELAY time_delay_unit*(RND*3200+3200)

	LOCATE 27, 6
	PRINT "                                     "
	SOUND 800, 2
	SOUND 1000, 2
	cmdBuf$ = ""
	GOSUB ResetSelection
	GOTO MainGameLoop
END IF

' Scold player if they enter a wrong name
IF target! = 0 THEN PRINT "NO SUCH COMPUTER EXISTS, DIPSHIT!!"
IF target! = 0 THEN GOSUB ResetSelection

IF target! > 0 THEN PRINT "                                       "
LOCATE 29, 22
PRINT "         ";
COLOR 14

' Score based rejection chance
rejectP! = score! / 2500 + .07
IF RND <= rejectP! THEN
	SOUND 100, 2
	SOUND 400, 2
	SOUND 100, 2
	SOUND 400, 2
	LOCATE 27, 6
	COLOR 14
	PRINT "  TARGET REJECTED BY NETWORK   "
	_DELAY time_delay_unit*4
	LOCATE 27, 6
	SOUND 1000, 1
	PRINT "                             "
	_DELAY time_delay_unit*4
	LOCATE 27, 6
	SOUND 1000, 1
	PRINT "  TARGET REJECTED BY NETWORK "
	_DELAY time_delay_unit*4
	LOCATE 27, 6
	SOUND 1000, 1
	PRINT "                             "
	target! = 0
END IF

LOCATE 29, 22
IF target! > 0 THEN PRINT cmdBuf$;:  ELSE PRINT "SKUA      ";
cmdBuf$ = ""
GOTO MainGameLoop

' Printer jam command
DoPrintCommand: 
IF target! = 0 THEN GOTO SelfPrinterJam
RANDOMIZE TIMER

' 76% chance to succeed (70% for Hobbs)
IF RND > .24 AND target! < 10 THEN GOSUB PrinterAttackSuccess
IF RND > .3 AND target! = 10 THEN GOSUB PrinterAttackSuccess
GOSUB ResetSelection
cmdBuf$ = ""
LOCATE 27, 6
PRINT "                       "
GOTO MainGameLoop

' Mail lock command
DoMailCommand:
IF target! = 0 THEN GOTO SelfMailLock
RANDOMIZE TIMER

' 88% chance to succeed (80% for Hobbs)
IF RND > .12 AND target! < 10 THEN GOSUB MailAttackSuccess
IF RND > .2 AND target! = 10 THEN GOSUB MailAttackSuccess
GOSUB ResetSelection
cmdBuf$ = ""
LOCATE 27, 6
PRINT "                       "
GOTO MainGameLoop

' DEL *.* command
DoDeleteCommand: 
IF target! = 0 THEN GOTO SelfDelete
RANDOMIZE TIMER

' 60% chance to succeed (40% for Hobbs)
IF target! < 10 AND RND > .4 THEN GOSUB DeleteAttackSuccess
IF target! = 10 AND RND > .6 THEN GOSUB DeleteAttackSuccess
GOSUB ResetSelection
cmdBuf$ = ""
LOCATE 27, 6
PRINT "                       "
GOTO MainGameLoop

' FORMAT C: command
DoFormatCommand: 
IF target! = 0 THEN GOTO SelfFormat
RANDOMIZE TIMER

' 37% chance to succeed (20% chance for Hobbs)
IF target! < 10 AND RND > .63 THEN GOSUB FormatAttackSuccess
IF target! = 10 AND RND > .8 THEN hobbsFmt! = 1:  ELSE hobbsFmt! = 0
IF target! = 10 AND hobbsFmt! = 1 THEN GOSUB FormatAttackSuccess
IF target! = 10 AND hobbsFmt! = 1 AND score! > 400 THEN GOSUB Victory
IF target! = 10 AND hobbsFmt! = 1 AND score! > 400 THEN GOTO ShowFinalScores
GOSUB ResetSelection
cmdBuf$ = ""
LOCATE 27, 6
PRINT "                       "
GOTO MainGameLoop

' Reset selection after a player command or error
ResetSelection: 
target! = 0
LOCATE 29, 22
COLOR 14
PRINT "SKUA     ";
RETURN

' Draw the timer
LUpdTimer: 
minsLeft! = (gameEnd! - TIMER) / 60
COLOR 13
LOCATE 29, 46
PRINT USING "#.##"; minsLeft!;
COLOR 15
RETURN

' Draw flashing arrow for intro
DrawFlashingArrow:  
SOUND 100, 2
LINE (520, 270)-(470, 200), drawClr!
LINE (520, 270)-(490, 270), drawClr!
LINE (470, 200)-(490, 270), drawClr!
PAINT (500, 265), drawClr!, drawClr!
LINE (460, 202)-(480, 198), drawClr!
LINE (460, 175)-(460, 202), drawClr!
LINE (460, 175)-(480, 198), drawClr!
PAINT (463, 185), drawClr!, drawClr!
RETURN

' Clear flashing arrow for intro
ClearFlashingArrow:
_DELAY time_delay_unit
LINE (460, 175)-(520, 270), 3, BF
_DELAY time_delay_unit
RETURN

' Draw a computer icon
DrawComputer: 

LINE (drawX! + 1, drawY! + (-4))-(drawX! + 49, drawY! + 34), 7, BF
LINE (drawX!, drawY! + (-5))-(drawX! + 50, drawY! + 35), 0, B

LINE (drawX! + (-5), drawY! + 41)-(drawX! + 55, drawY! + 60), 0, B
LINE (drawX! + (-4), drawY! + 42)-(drawX! + 54, drawY! + 59), 7, BF

LINE (drawX! + 4, drawY! + 28)-(drawX! + 12, drawY! + 31), 0, B
LINE (drawX! + (-1), drawY! + 47)-(drawX! + 9, drawY! + 51), 0, B

LINE (drawX! + 15, drawY! + 35)-(drawX! + 35, drawY! + 41), 0, B
LINE (drawX! + 16, drawY! + 36)-(drawX! + 34, drawY! + 40), 7, BF

LINE (drawX! + 47, drawY! + 48)-(drawX! + 50, drawY! + 51), 0, BF
PSET (drawX! + 45, drawY! + 49), 10

LINE (drawX! + 20, drawY! + 44)-(drawX! + 42, drawY! + 57), 8, BF
LINE (drawX! + 19, drawY! + 43)-(drawX! + 43, drawY! + 58), 0, B
LINE (drawX! + 23, drawY! + 47)-(drawX! + 39, drawY! + 48), 0, BF
LINE (drawX! + 26, drawY! + 51)-(drawX! + 36, drawY! + 52), 0, BF

LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), computerScreenColor!, BF
LINE (drawX! + 41, drawY! + 28)-(drawX! + 44, drawY! + 31), 0, BF
PSET (drawX! + 39, drawY! + 30), 14
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, B
RETURN

' Draw the moving lines on an active computer screen
AnimateComputerScreenLines: 

LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 9, BF
LINE (drawX! + 41, drawY! + 28)-(drawX! + 44, drawY! + 31), 0, BF
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, B

IF RND > .5 THEN drawClr! = 8 ELSE drawClr! = 14
PSET (drawX! + 36, drawY! + 54), drawClr!

FOR loopI! = drawY! + 3 TO drawY! + 21 STEP 2
    loopJ! = RND * 32 + 9
    LINE (drawX! + 9, loopI!)-(drawX! + loopJ!, loopI!), 15
NEXT loopI!
RETURN

' Al fixed a target
AlFixedAMachine: 
SOUND 800, 2
SOUND 1200, 3
dmgType! = compStat!(alTarget!, 1)
IF dmgType! = 1 THEN alFixLock! = alFixLock! + 1
IF dmgType! = 2 THEN alFixEras! = alFixEras! + 1
IF dmgType! = 3 THEN alFixFmt! = alFixFmt! + 1
IF dmgType! = 4 THEN alFixPJam! = alFixPJam! + 1

IF dmgType! < 4 THEN
    LOCATE 18 + dmgType!, 44
ELSE
    LOCATE 18, 44
END IF
COLOR 13
IF dmgType! = 1 THEN PRINT alFixLock!
IF dmgType! = 2 THEN PRINT alFixEras!
IF dmgType! = 3 THEN PRINT alFixFmt!
IF dmgType! = 4 THEN PRINT alFixPJam!
LOCATE 17 + alTarget!, 68
COLOR 2
PRINT "O.K.       "
compStat!(alTarget!, 1) = 0
GOSUB CalculateScore
GOSUB DrawAlAnimation
LINE (drawX! + (-5), drawY! + (-5))-(drawX! + 55, drawY! + 60), 3, BF
GOSUB DrawComputer
RETURN


CalculateScore: 
newScore! = 0
FOR loopJ! = 1 TO 9
    IF compStat!(loopJ!, 1) = 1 THEN newScore! = newScore! + 50
    IF compStat!(loopJ!, 1) = 2 THEN newScore! = newScore! + 100
    IF compStat!(loopJ!, 1) = 3 THEN newScore! = newScore! + 200
    IF compStat!(loopJ!, 1) = 4 THEN newScore! = newScore! + 60
NEXT loopJ!

IF compStat!(10, 1) = 1 THEN newScore! = newScore! + 75
IF compStat!(10, 1) = 2 THEN newScore! = newScore! + 130
IF compStat!(10, 1) = 3 THEN newScore! = newScore! + 400
IF compStat!(10, 1) = 4 THEN newScore! = newScore! + 85
IF newScore! < 0 THEN newScore! = 0
LOCATE 29, 74
COLOR 13
PRINT "    ";
LOCATE 29, 74
PRINT newScore!;
score! = newScore!
RETURN

' Player successfully mail locked a computer
MailAttackSuccess: 
IF TIMER > repairEnd! THEN repairEnd! = TIMER
repairEnd! = repairEnd! + 12 + RND * 10
compStat!(target!, 2) = repairEnd!
LOCATE 17 + target!, 68
COLOR 14
PRINT "LAN LOCKED "
compStat!(target!, 1) = 1
GOSUB CalculateScore

' Animate the damage
drawY! = compStat!(target!, 3)
drawX! = compStat!(target!, 4)

LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, BF
SOUND 200, 3
_DELAY time_delay_unit*2
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 15, BF
SOUND 200, 3
_DELAY time_delay_unit*2
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, BF
SOUND 200, 3
_DELAY time_delay_unit*2
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 15, BF
SOUND 200, 3
_DELAY time_delay_unit*2
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 14, BF
_DELAY time_delay_unit*2

FOR loopJ! = 0 TO 18
    SOUND 700 - 30 * loopJ!, 1
    LINE (drawX! + 6 + loopJ!, drawY! + loopJ! / 1.33)-(drawX! + 44 - loopJ!, drawY! + 24 - loopJ! / 1.33), 0, B
NEXT loopJ!

LINE (drawX! + 21, drawY! + 4)-(drawX! + 30, drawY! + 14), 13, B
LINE (drawX! + 21, drawY! + 8)-(drawX! + 26, drawY! + 14), 0, B
LINE (drawX! + 26, drawY! + 14)-(drawX! + 26, drawY! + 18), 13
PSET (drawX! + 26, drawY! + 21), 13
SOUND 100, 12
RETURN

' Player successfully jammed a printer
PrinterAttackSuccess: 
IF TIMER > repairEnd! THEN repairEnd! = TIMER
repairEnd! = repairEnd! + 16 + RND * 15
compStat!(target!, 2) = repairEnd!
LOCATE 17 + target!, 68
COLOR 9
PRINT "PRINTER JAM "
compStat!(target!, 1) = 4
GOSUB CalculateScore
drawY! = compStat!(target!, 3)
drawX! = compStat!(target!, 4)

' Animate
LINE (drawX! - 5, drawY! - 5)-(drawX! + 55, drawY! + 60), 3, BF
LINE (drawX! + 3, drawY! - 4)-(drawX! + 55, drawY! + 18), 0, B
LINE (drawX! + 4, drawY! - 3)-(drawX! + 54, drawY! + 17), 7, BF
LINE (drawX! - 5, drawY! - 3)-(drawX! - 1, drawY! + 12), 0, BF
LINE (drawX! - 4, drawY! - 2)-(drawX! - 2, drawY! + 11), 8, BF
LINE (drawX! - 1, drawY!)-(drawX! + 3, drawY! + 9), 0, B
LINE (drawX! + 6, drawY!)-(drawX! + 51, drawY! + 3), 0, BF
_DELAY time_delay_unit*2

LINE (drawX! + 8, drawY! + 2)-(drawX! + 49, drawY! + 12), 0, B
LINE (drawX! + 9, drawY! + 2)-(drawX! + 48, drawY! + 11), 15, BF
_DELAY time_delay_unit*2

FOR printerLineHeight! = 3 TO 9 STEP 2
    paperLen! = RND * 35 + 10
    LINE (drawX! + 10, drawY! + printerLineHeight!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
NEXT printerLineHeight!
SOUND 200, 1

LINE (drawX! + 8, drawY! + 12)-(drawX! + 49, drawY! + 22), 0, B
LINE (drawX! + 9, drawY! + 12)-(drawX! + 48, drawY! + 21), 15, BF
_DELAY time_delay_unit*2
FOR printerLineHeight! = 11 TO 19 STEP 2
    paperLen! = RND * 35 + 10
    LINE (drawX! + 10, drawY! + printerLineHeight!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
NEXT printerLineHeight!
SOUND 200, 1

LINE (drawX! + 8, drawY! + 23)-(drawX! + 49, drawY! + 30), 0, B
LINE (drawX! + 9, drawY! + 22)-(drawX! + 48, drawY! + 29), 15, BF
_DELAY time_delay_unit*2
FOR printerLineHeight! = 21 TO 30 STEP 2
    paperLen! = RND * 35 + 10
    LINE (drawX! + 10, drawY! + printerLineHeight!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
NEXT printerLineHeight!
SOUND 200, 1

LINE (drawX! + 8, drawY! + 30)-(drawX! + 49, drawY! + 36), 0, B
LINE (drawX! + 9, drawY! + 30)-(drawX! + 48, drawY! + 35), 15, BF
_DELAY time_delay_unit*2
FOR printerLineHeight! = 31 TO 35 STEP 2
    paperLen! = RND * 35 + 10
    LINE (drawX! + 10, drawY! + printerLineHeight!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
NEXT printerLineHeight!
SOUND 200, 1

jamH! = RND * 23 + 37
LINE (drawX! + 8, drawY! + 36)-(drawX! + 49, drawY! + jamH! + 1), 0, B
LINE (drawX! + 9, drawY! + 36)-(drawX! + 48, drawY! + jamH!), 15, BF
_DELAY time_delay_unit*2
FOR printerLineHeight! = 37 TO jamH! - 1 STEP 2
    paperLen! = RND * 35 + 10
    LINE (drawX! + 10, drawY! + printerLineHeight!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
NEXT printerLineHeight!
SOUND 200, 1

FOR printJamSound! = 700 TO 100 STEP -50
    SOUND printJamSound!, 1
NEXT printJamSound!

FOR printJamLines! = 1 TO 30
    paperLen! = RND * 35 + 10
    printerLineHeight! = RND * 20 + 3
    LINE (drawX! + 10, drawY! + Fa482!)-(drawX! + paperLen!, drawY! + printerLineHeight!), 0
    SOUND 130, 1
NEXT printJamLines!
RETURN

' Player successfully deleted a directory
DeleteAttackSuccess: 
IF TIMER > repairEnd! THEN repairEnd! = TIMER
repairEnd! = repairEnd! + 30 + RND * 15
compStat!(target!, 2) = repairEnd!
compStat!(target!, 1) = 2
GOSUB CalculateScore
LOCATE 17 + target!, 68
COLOR 12
PRINT "ERASED     "
drawY! = compStat!(target!, 3)
drawX! = compStat!(target!, 4)

' Animate
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, BF
SOUND 200, 3
_DELAY time_delay_unit*4
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 15, BF
SOUND 200, 3
_DELAY time_delay_unit*4
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, BF
SOUND 200, 3
_DELAY time_delay_unit*4
LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 15, BF
SOUND 200, 3
_DELAY time_delay_unit*4

LINE (drawX! + 6, drawY!)-(drawX! + 44, drawY! + 24), 0, BF
SOUND 100, 12


LINE (drawX!, drawY! - 5)-(drawX! - 5, drawY!), 4
LINE (drawX! - 5, drawY!)-(drawX! + 50, drawY! + 60), 4
LINE (drawX! + 50, drawY! + 60)-(drawX! + 55, drawY! + 55), 4
LINE (drawX! + 55, drawY! + 55)-(drawX!, drawY! - 5), 4
PAINT (drawX!, drawY!), 4, 4

LINE (drawX! + 50, drawY! - 5)-(drawX! + 55, drawY!), 4
LINE (drawX! + 55, drawY!)-(drawX!, drawY! + 60), 4
LINE (drawX!, drawY! + 60)-(drawX! - 5, drawY! + 55), 4
LINE (drawX! - 5, drawY! + 55)-(drawX! + 50, drawY! - 5), 4
PAINT (drawX!, drawY! + 55), 4, 4
PAINT (drawX! + 50, drawY!), 4, 4
RETURN

' Player successfully formatted a computer
FormatAttackSuccess: 
  IF TIMER > repairEnd! THEN repairEnd! = TIMER
  repairEnd! = repairEnd! + 37 + RND * 20
  compStat!(target!, 2) = repairEnd!
  compStat!(target!, 1) = 3
  GOSUB CalculateScore
  LOCATE 17 + target!, 68
  COLOR 13
  PRINT "REFORMATTED"
  drawY! = compStat!(target!, 3)
  drawX! = compStat!(target!, 4)
  
  ' Animate
  GOSUB DrawComputer
  _DELAY time_delay_unit*2
  CIRCLE (drawX! + 25, drawY! + 27), 30, 0
  SOUND 700, 1
  _DELAY time_delay_unit*2
  CIRCLE (drawX! + 25, drawY! + 27), 18, 0
  SOUND 700, 1
  _DELAY time_delay_unit*2
  CIRCLE (drawX! + 25, drawY! + 27), 6, 0
  SOUND 700, 1
  _DELAY time_delay_unit*2
  
  LINE (drawX! + 25, drawY! - 4)-(drawX! + 25, drawY! + 59), 0
  LINE (drawX! - 5, drawY! + 27)-(drawX! + 55, drawY! + 27), 0
  SOUND 700, 1
  _DELAY time_delay_unit*4
  
  FOR flashCounter! = 1 TO 6
    circColor! = 14
    GOSUB LCircXhair
    SOUND 1200, 1
    circColor! = 0
    GOSUB LCircXhair
    SOUND 900, 1
  NEXT flashCounter!
  circColor! = 14
  GOSUB LCircXhair
  _DELAY time_delay_unit*9
  
  FOR flashCounter! = 1 TO 5
    LINE (drawX! - 5, drawY! - 5)-(drawX! + 55, drawY! + 60), 14, BF
    GOSUB DrawComputer
    SOUND 500, 1
    LINE (drawX! - 5, drawY! - 5)-(drawX! + 55, drawY! + 60), 5, BF
    GOSUB DrawComputer
    SOUND 900, 1
  NEXT flashCounter!
  
  LINE (drawX! - 5, drawY! - 5)-(drawX! + 55, drawY! + 60), 0, BF
  _DELAY time_delay_unit*4
  
  LINE (drawX! + 15, drawY!)-(drawX! + 35, drawY! + 58), 15, BF
  LINE (drawX!, drawY! + 10)-(drawX! + 50, drawY! + 30), 15, BF
  
  FOR lineCol! = -4 TO 54
    fmtBarH! = 59 - RND * 8
    LINE (drawX! + lineCol!, drawY! + 59)-(drawX! + lineCol!, drawY! + fmtBarH!), 2
  NEXT lineCol!
  
  LINE (drawX! + 13, drawY! + 13)-(drawX! + 13, drawY! + 25), 0
  LINE (drawX! + 13, drawY! + 13)-(drawX! + 19, drawY! + 19), 0, B
  LINE (drawX! + 15, drawY! + 19)-(drawX! + 18, drawY! + 25), 0
  PSET (drawX! + 21, drawY! + 25), 0
  LINE (drawX! + 26, drawY! + 13)-(drawX! + 26, drawY! + 25), 0
  PSET (drawX! + 29, drawY! + 25), 0
  LINE (drawX! + 33, drawY! + 13)-(drawX! + 33, drawY! + 25), 0
  LINE (drawX! + 33, drawY! + 13)-(drawX! + 39, drawY! + 19), 0, B
  PSET (drawX! + 38, drawY! + 25), 0
  LINE (drawX! + 20, drawY! + 31)-(drawX! + 27, drawY! + 42), 0, B
  LINE (drawX! + 27, drawY! + 34)-(drawX! + 27, drawY! + 39), 15
  PSET (drawX! + 31, drawY! + 35), 0
  PSET (drawX! + 31, drawY! + 38), 0
RETURN

' Draw format crosshair
LCircXhair: 
  CIRCLE (drawX! + 25, drawY! + 27), 30, circColor!
  CIRCLE (drawX! + 25, drawY! + 27), 18, circColor!
  CIRCLE (drawX! + 25, drawY! + 27), 6, circColor!
  LINE (drawX! + 25, drawY! - 4)-(drawX! + 25, drawY! + 59), circColor!
  LINE (drawX! - 5, drawY! + 27)-(drawX! + 55, drawY! + 27), circColor!
RETURN

' Draw and animate Al
DrawAlAnimation: 

LINE (drawX! - 5, drawY! - 5)-(drawX! + 55, drawY! + 60), 3, BF

CIRCLE (drawX! + 25, drawY! + 30), 20, 0
PAINT (drawX! + 25, drawY! + 30), 7, 0

LINE (drawX! + 3, drawY! + 22)-(drawX! + 45, drawY!), 3, BF
LINE (drawX! + 22, drawY! - 5)-(drawX! + 26, drawY! - 4), 0
LINE (drawX! + 26, drawY! - 4)-(drawX! + 45, drawY! + 22), 0
LINE (drawX! + 22, drawY! - 5)-(drawX! + 10, drawY! + 4), 0
LINE (drawX! + 10, drawY! + 4)-(drawX! + 19, drawY! + 2), 0
LINE (drawX! + 19, drawY! + 2)-(drawX! + 21, drawY! + 3), 0
LINE (drawX! + 3, drawY! + 22)-(drawX! + 21, drawY! + 3), 0
LINE (drawX! + 3, drawY! + 22)-(drawX! + 45, drawY! + 22), 0

LINE (drawX! + 6, drawY! + 19)-(drawX! + 44, drawY! + 21), 9, BF
LINE (drawX! + 5, drawY! + 18)-(drawX! + 45, drawY! + 22), 0, B

PAINT (drawX! + 25, drawY!), 2, 0

LINE (drawX! + 3, drawY! + 22)-(drawX! + 24, drawY! + 1), 0

CIRCLE (drawX! + 9, drawY! + 5), 2, 15
PAINT (drawX! + 9, drawY! + 5), 15, 15
CIRCLE (drawX! + 9, drawY! + 5), 3, 0

CIRCLE (drawX! + 20, drawY! + 29), 2, 0
CIRCLE (drawX! + 30, drawY! + 29), 2, 0
PAINT (drawX! + 20, drawY! + 29), 0, 0
PAINT (drawX! + 30, drawY! + 29), 0, 0
CIRCLE (drawX! + 20, drawY! + 29), 2, 12
CIRCLE (drawX! + 30, drawY! + 29), 2, 12
PSET (drawX! + 21, drawY! + 28), 15
PSET (drawX! + 31, drawY! + 28), 15

CIRCLE (drawX! + 24, drawY! + 34), 1, 0
CIRCLE (drawX! + 26, drawY! + 34), 1, 0

CIRCLE (drawX! + 25, drawY! + 60), 20, 0, 1.1, 2!
CIRCLE (drawX! + 25, drawY! + 60), 19, 0, 1.1, 2!

LINE (drawX! + 21, drawY! + 22)-(drawX! + 5, drawY! + 30), 0
LINE (drawX! + 29, drawY! + 22)-(drawX! + 44, drawY! + 30), 0
LINE (drawX! + 18, drawY! + 22)-(drawX! + 7, drawY! + 28), 0
LINE (drawX! + 31, drawY! + 22)-(drawX! + 45, drawY! + 28), 0
LINE (drawX! + 15, drawY! + 22)-(drawX! + 6, drawY! + 27), 0
LINE (drawX! + 35, drawY! + 22)-(drawX! + 46, drawY! + 27), 0
LINE (drawX! + 12, drawY! + 22)-(drawX! + 5, drawY! + 30), 0
LINE (drawX! + 38, drawY! + 22)-(drawX! + 43, drawY! + 30), 0
LINE (drawX! + 10, drawY! + 22)-(drawX! + 5, drawY! + 30), 0
LINE (drawX! + 40, drawY! + 22)-(drawX! + 44, drawY! + 30), 0
LINE (drawX! + 7, drawY! + 22)-(drawX! + 4, drawY! + 30), 0
LINE (drawX! + 42, drawY! + 22)-(drawX! + 47, drawY! + 30), 0
LINE (drawX! + 5, drawY! + 22)-(drawX! + 3, drawY! + 30), 0
LINE (drawX! + 44, drawY! + 22)-(drawX! + 47, drawY! + 30), 0
LINE (drawX! + 5, drawY! + 22)-(drawX! + 3, drawY! + 39), 0
LINE (drawX! + 44, drawY! + 22)-(drawX! + 46, drawY! + 39), 0
LINE (drawX! + 4, drawY! + 22)-(drawX! + 2, drawY! + 40), 0
LINE (drawX! + 45, drawY! + 22)-(drawX! + 48, drawY! + 40), 0
LINE (drawX! + 10, drawY! + 22)-(drawX! + 6, drawY! + 41), 0
LINE (drawX! + 39, drawY! + 22)-(drawX! + 44, drawY! + 41), 0
LINE (drawX! + 8, drawY! + 22)-(drawX! + 4, drawY! + 43), 0
LINE (drawX! + 37, drawY! + 22)-(drawX! + 45, drawY! + 43), 0
LINE (drawX! + 25, drawY! + 46)-(drawX! + 23, drawY! + 57), 0
LINE (drawX! + 22, drawY! + 45)-(drawX! + 21, drawY! + 58), 0
LINE (drawX! + 27, drawY! + 46)-(drawX! + 29, drawY! + 57), 0
LINE (drawX! + 28, drawY! + 44)-(drawX! + 25, drawY! + 58), 0
LINE (drawX! + 29, drawY! + 45)-(drawX! + 27, drawY! + 59), 0
LINE (drawX! + 23, drawY! + 46)-(drawX! + 23, drawY! + 57), 0
LINE (drawX! + 22, drawY! + 45)-(drawX! + 25, drawY! + 58), 0
LINE (drawX! + 21, drawY! + 46)-(drawX! + 24, drawY! + 57), 0
LINE (drawX! + 19, drawY! + 44)-(drawX! + 22, drawY! + 58), 0
LINE (drawX! + 17, drawY! + 45)-(drawX! + 21, drawY! + 59), 0
LINE (drawX! + 28, drawY! + 37)-(drawX! + 42, drawY! + 46), 0
LINE (drawX! + 22, drawY! + 37)-(drawX! + 8, drawY! + 46), 0
LINE (drawX! + 27, drawY! + 38)-(drawX! + 42, drawY! + 48), 0
LINE (drawX! + 22, drawY! + 38)-(drawX! + 8, drawY! + 48), 0
LINE (drawX! + 25, drawY! + 46)-(drawX! + 25, drawY! + 57), 0
LINE (drawX! + 22, drawY! + 47)-(drawX! + 21, drawY! + 58), 0
LINE (drawX! + 27, drawY! + 47)-(drawX! + 29, drawY! + 57), 0
LINE (drawX! + 28, drawY! + 47)-(drawX! + 29, drawY! + 58), 0
LINE (drawX! + 29, drawY! + 47)-(drawX! + 31, drawY! + 59), 0
LINE (drawX! + 22, drawY! + 47)-(drawX! + 23, drawY! + 57), 0
LINE (drawX! + 28, drawY! + 47)-(drawX! + 27, drawY! + 57), 0
LINE (drawX! + 28, drawY! + 47)-(drawX! + 30, drawY! + 58), 0
LINE (drawX! + 29, drawY! + 47)-(drawX! + 29, drawY! + 59), 0
LINE (drawX! + 18, drawY! + 45)-(drawX! + 19, drawY! + 58), 0
LINE (drawX! + 33, drawY! + 45)-(drawX! + 32, drawY! + 57), 0
LINE (drawX! + 16, drawY! + 44)-(drawX! + 17, drawY! + 58), 0
LINE (drawX! + 35, drawY! + 44)-(drawX! + 34, drawY! + 59), 0
LINE (drawX! + 14, drawY! + 43)-(drawX! + 15, drawY! + 57), 0
LINE (drawX! + 37, drawY! + 43)-(drawX! + 37, drawY! + 57), 0
LINE (drawX! + 12, drawY! + 41)-(drawX! + 13, drawY! + 58), 0
LINE (drawX! + 39, drawY! + 41)-(drawX! + 38, drawY! + 59), 0
LINE (drawX! + 10, drawY! + 39)-(drawX! + 9, drawY! + 58), 0
LINE (drawX! + 41, drawY! + 39)-(drawX! + 39, drawY! + 59), 0
LINE (drawX! + 8, drawY! + 27)-(drawX! + 9, drawY! + 56), 0
LINE (drawX! + 6, drawY! + 25)-(drawX! + 10, drawY! + 58), 0
LINE (drawX! + 43, drawY! + 27)-(drawX! + 35, drawY! + 57), 0
LINE (drawX! + 45, drawY! + 26)-(drawX! + 37, drawY! + 58), 0
LINE (drawX! + 18, drawY! + 45)-(drawX! + 23, drawY! + 58), 0
LINE (drawX! + 33, drawY! + 45)-(drawX! + 26, drawY! + 57), 0
LINE (drawX! + 16, drawY! + 44)-(drawX! + 21, drawY! + 58), 0
LINE (drawX! + 35, drawY! + 44)-(drawX! + 30, drawY! + 59), 0
LINE (drawX! + 14, drawY! + 43)-(drawX! + 19, drawY! + 57), 0
LINE (drawX! + 37, drawY! + 43)-(drawX! + 32, drawY! + 57), 0
LINE (drawX! + 12, drawY! + 41)-(drawX! + 18, drawY! + 58), 0
LINE (drawX! + 39, drawY! + 41)-(drawX! + 33, drawY! + 59), 0
LINE (drawX! + 10, drawY! + 39)-(drawX! + 15, drawY! + 58), 0
LINE (drawX! + 41, drawY! + 39)-(drawX! + 34, drawY! + 59), 0
LINE (drawX! + 8, drawY! + 27)-(drawX! + 11, drawY! + 56), 0
LINE (drawX! + 6, drawY! + 25)-(drawX! + 12, drawY! + 58), 0
LINE (drawX! + 43, drawY! + 27)-(drawX! + 34, drawY! + 57), 0
LINE (drawX! + 45, drawY! + 26)-(drawX! + 35, drawY! + 58), 0

' Face animation
FOR flashCounter! = 1 TO 5
    SOUND RND * 500 + 40, 1
    
    PSET (drawX! + 21, drawY! + 28), 15
    PSET (drawX! + 31, drawY! + 28), 15
    PSET (drawX! + 19, drawY! + 28), 0
    PSET (drawX! + 29, drawY! + 28), 0
    
    CIRCLE (drawX! + 14, drawY! + 35), 3, 7
    PAINT (drawX! + 14, drawY! + 35), 7, 7
    CIRCLE (drawX! + 37, drawY! + 35), 3, 7
    PAINT (drawX! + 37, drawY! + 35), 7, 7
    
    LINE (drawX! + 25, drawY! + 27)-(drawX! + 18, drawY! + 23), 7
    LINE (drawX! + 25, drawY! + 27)-(drawX! + 32, drawY! + 23), 7
	_DELAY time_delay_unit*4
    
    PSET (drawX! + 21, drawY! + 28), 0
    PSET (drawX! + 31, drawY! + 28), 0
    PSET (drawX! + 19, drawY! + 28), 15
    PSET (drawX! + 29, drawY! + 28), 15
    
    LINE (drawX! + 25, drawY! + 27)-(drawX! + 18, drawY! + 23), 0
    LINE (drawX! + 25, drawY! + 27)-(drawX! + 32, drawY! + 23), 0
    
    CIRCLE (drawX! + 14, drawY! + 35), 3, 5
    PAINT (drawX! + 14, drawY! + 35), 5, 5
    CIRCLE (drawX! + 37, drawY! + 35), 3, 5
    PAINT (drawX! + 37, drawY! + 35), 5, 5
	_DELAY time_delay_unit*4
NEXT flashCounter!
RETURN

' Self damage - printer
SelfPrinterJam: 

FOR damageSound! = 700 TO 100 STEP -30
    SOUND damageSound!, 1
NEXT damageSound!
repairEnd! = TIMER + 25
lockMsg$ = "YOU JAMMED YOUR OWN PRINTER, BUTTHEAD!"
rstMsg$ = "   YOUR COMPUTER IS NOW UNLOCKED      "
GOSUB RepairWait
GOSUB ResetSelection
GOTO MainGameLoop

' Self damage - mail lock
SelfMailLock: 
SOUND 2000, 3
repairEnd! = TIMER + 25
lockMsg$ = "YOUR COMPUTER IS LOCKED, ASSHOLE!"
rstMsg$ = "   YOUR COMPUTER IS NOW UNLOCKED     "
GOSUB RepairWait
GOSUB ResetSelection
GOTO MainGameLoop

' Self damage - deleted
SelfDelete: 
SOUND 2000, 3

IF TIMER > repairEnd! THEN
    repairEnd! = TIMER + 45
ELSE
    repairEnd! = repairEnd! + 45
END IF
lockMsg$ = "GOOD GOING, BOZO.  YOU ERASED YOUR DIRECTORY."
rstMsg$ = "  HAPPY AL HAS RESTORED YOUR DIRECTORY.      "
GOSUB RepairWait
GOSUB ResetSelection
GOTO MainGameLoop

' Player wins!
Victory: 
victoryFlag! = 1
_DELAY time_delay_unit*8

LOCATE 27, 6: COLOR 10
SOUND 1200, 2: PRINT "  ***** VICTORY !! *****     "
SOUND 1000, 2: _DELAY time_delay_unit*8
LOCATE 27, 6: PRINT "                          ": _DELAY time_delay_unit*8
LOCATE 27, 6: COLOR 2
SOUND 1200, 2: PRINT "  ***** VICTORY !! *****     "
SOUND 1000, 2: _DELAY time_delay_unit*8
LOCATE 27, 6: PRINT "                          ": _DELAY time_delay_unit*8
LOCATE 27, 6: COLOR 10
SOUND 1200, 2: PRINT "  ***** VICTORY !! *****     "
SOUND 1000, 2: _DELAY time_delay_unit*8
LOCATE 27, 6: PRINT "                          ": _DELAY time_delay_unit*8
LOCATE 27, 6: COLOR 2
SOUND 1200, 2: PRINT "  ***** VICTORY !! *****     "
SOUND 1000, 2: _DELAY time_delay_unit*16

SOUND 1000, 5: SOUND 700, 5: SOUND 1000, 5: SOUND 700, 5: SOUND 1000, 5
CLS 0
_DELAY time_delay_unit*8

LINE (50, 150)-(590, 400), 3, BF
LINE (48, 148)-(592, 402), 14, B

LOCATE 2, 25: COLOR 13: _DELAY time_delay_unit*8
PRINT "C O N G R A T U L A T I O N S ! ! !"
LOCATE 4, 22: COLOR 15
_DELAY time_delay_unit*24
PRINT "You have successfully "; : COLOR 12: PRINT "CRASHED "; : COLOR 15: PRINT "the network."
_DELAY time_delay_unit*16
COLOR 10: LOCATE 6, 18
PRINT "This victory increases your score by 2000 points."

_DELAY time_delay_unit*72

LOCATE 8, 29: COLOR 2
PRINT "Evil Al "; : COLOR 14: PRINT "is not happy."
_DELAY time_delay_unit*8
SOUND 110, 2: SOUND 130, 3
_DELAY time_delay_unit*16
drawX! = 300
drawY! = 330
GOSUB DrawAlAnimation
_DELAY time_delay_unit*24

SOUND 80, 3: SOUND 120, 3: SOUND 80, 2: SOUND 110, 2: SOUND 130, 3
_DELAY time_delay_unit*16

CIRCLE (299, 338), 3, 0
_DELAY time_delay_unit*8
CIRCLE (285, 329), 5, 0
_DELAY time_delay_unit*8
CIRCLE (267, 316), 8, 0
_DELAY time_delay_unit*8

LINE (80, 290)-(110, 170), 0
LINE (110, 170)-(140, 290), 0
LINE (95, 230)-(125, 230), 0
_DELAY time_delay_unit*4

LINE (150, 290)-(195, 170), 0, B
LINE (150, 230)-(195, 230), 0
LINE (150, 281)-(150, 231), 3
LINE (195, 179)-(195, 229), 3
_DELAY time_delay_unit*4

LINE (210, 290)-(255, 170), 0, B
LINE (210, 230)-(255, 230), 0
LINE (210, 281)-(210, 231), 3
LINE (255, 179)-(255, 229), 3
_DELAY time_delay_unit*4

LINE (270, 290)-(315, 170), 0, B
LINE (270, 240)-(315, 240), 0
LINE (271, 290)-(314, 290), 3
LINE (271, 170)-(314, 170), 3
_DELAY time_delay_unit*4

LINE (330, 290)-(375, 170), 0, B
_DELAY time_delay_unit*4

LINE (390, 290)-(390, 170), 0
LINE (390, 290)-(435, 290), 0
LINE (435, 290)-(435, 280), 0
_DELAY time_delay_unit*4

LINE (455, 290)-(500, 170), 0, B
LINE (455, 230)-(500, 230), 0
LINE (500, 289)-(500, 171), 3
_DELAY time_delay_unit*4

LINE (527, 170)-(527, 275), 0
LINE (526, 288)-(528, 290), 0, B
_DELAY time_delay_unit*4

LINE (550, 170)-(550, 275), 0
LINE (549, 288)-(551, 290), 0, B
_DELAY time_delay_unit*32
GOSUB PromptKeyOrExit
RETURN

' Crosshair display for self format
SelfFormatCrosshair: 

CIRCLE (320, 240), 220, circColor!
CIRCLE (320, 240), 221, circColor!
CIRCLE (320, 240), 120, circColor!
CIRCLE (320, 240), 121, circColor!
CIRCLE (320, 240), 40, circColor!
CIRCLE (320, 240), 41, circColor!

LINE (320, 20)-(320, 460), circColor!
LINE (100, 240)-(540, 240), circColor!
RETURN

' Oops - self formatted!
SelfFormat: 
  SCREEN 12
  CLS 0
  SOUND 1600, 1
  LINE (0, 0)-(640, 480), 3, BF
_DELAY time_delay_unit*8
  
  LINE (120, 300)-(520, 420), 0, B
  LINE (121, 301)-(519, 419), 7, BF
  LINE (140, 20)-(500, 260), 0, B
  LINE (141, 21)-(499, 259), 7, BF
  LINE (271, 261)-(369, 299), 7, BF
  LINE (270, 260)-(370, 300), 0, B
  LINE (160, 40)-(480, 230), 0, BF
  LINE (280, 310)-(440, 410), 0, BF
  LINE (282, 312)-(438, 408), 8, BF
  LINE (300, 330)-(410, 333), 0, BF
  LINE (280, 346)-(440, 347), 0, B
  LINE (330, 360)-(380, 363), 0, BF
  LINE (280, 376)-(440, 377), 0, B
  LINE (394, 385)-(398, 388), 10, BF
  LINE (150, 340)-(210, 365), 0, B
  LINE (460, 237)-(480, 253), 0, BF
  LINE (450, 249)-(454, 252), 10, BF
  LINE (160, 237)-(190, 250), 0, B
  LINE (480, 357)-(500, 370), 0, BF
  LINE (470, 350)-(510, 377), 0, B
  LINE (474, 367)-(477, 370), 10, BF
  COLOR 7
  LOCATE 4, 23
  PRINT "Hi!  My name is SKUA"
_DELAY time_delay_unit*8
  LOCATE 6, 23
  PRINT "> format c:"
  LOCATE 7, 23
  PRINT "Oh, no......"
  
  LOCATE 9, 23
  CIRCLE (320, 240), 220, 15
  CIRCLE (320, 240), 221, 15
  SOUND 1600, 1
_DELAY time_delay_unit*8
  CIRCLE (320, 240), 120, 15
  PRINT "My mind is going....."
  LOCATE 11, 23
  CIRCLE (320, 240), 121, 15
  SOUND 1600, 1
_DELAY time_delay_unit*8
  CIRCLE (320, 240), 40, 15
  PRINT "I can feel it......"
  LOCATE 13, 23
  CIRCLE (320, 240), 41, 15
  SOUND 1600, 1
_DELAY time_delay_unit*8
  LINE (320, 20)-(320, 460), 15
  LINE (100, 240)-(540, 240), 15
  SOUND 1600, 1
_DELAY time_delay_unit*8
  
  
  FOR flashCounter! = 1 TO 5
    PRINT "aaa";
    circColor! = 12
    GOSUB SelfFormatCrosshair
    SOUND 1200, 1
    circColor! = 14
    GOSUB SelfFormatCrosshair
    SOUND 800, 1
  NEXT flashCounter!
  PRINT "rrrrgh!!!"
  GOSUB SelfFormatCrosshair
  
  
  FOR soundCounter! = 1000 TO 100 STEP -50
    SOUND soundCounter!, 1
  NEXT soundCounter!
  
  SCREEN 12
  LINE (0, 0)-(640, 480), 7, BF
  SCREEN 12
  SOUND 100, 4
  SCREEN 12
  LINE (0, 0)-(640, 480), 14, BF
  SCREEN 12
  SOUND 200, 3
  SCREEN 12
  LINE (0, 0)-(640, 480), 1, BF
  SCREEN 12
  SOUND 500, 3
  SCREEN 12
  LINE (0, 0)-(640, 480), 15, BF
  SCREEN 12
  SOUND 300, 5
  SCREEN 12
  LINE (0, 0)-(640, 480), 7, BF
  SCREEN 12
  LINE (0, 0)-(640, 480), 0, BF
_DELAY time_delay_unit*24
  REM
  LOCATE 5, 32
  PRINT "You stupid SHIT!!"
_DELAY time_delay_unit*32
  REM
  LOCATE 13, 22
  PRINT "You reformatted your own hard disk."
_DELAY time_delay_unit*32
  LOCATE 19, 29
  PRINT "Real smooth move, geek."
  
  
_DELAY time_delay_unit*48
  
  messageRow! = 15
  loseFlag! = 1

' Game ended, either by time or by meeting victory / failure criteria
GameOver: 
  IF score! > 1000 THEN GOSUB Victory
  IF score! > 1000 THEN victoryFlag! = 1
  IF score! > 1000 THEN GOTO ShowFinalScores

  LOCATE 27, 6 + messageRow!
  COLOR 10
  PRINT "     GAME OVER !! "
  SOUND 500, 4
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                    "
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  COLOR 13
  PRINT "     GAME OVER !!"
  SOUND 500, 4
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                    "
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  COLOR 9
  PRINT "     GAME OVER !! "
  SOUND 500, 4
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                    "
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  COLOR 14
  PRINT "     GAME OVER !!"
  SOUND 500, 4
_DELAY time_delay_unit*24
  IF score! >= 60 THEN GOTO ShowFinalScores
  IF messageRow! = 15 THEN GOTO ShowLoseMessage

' Player didn't score enough points to avoid a loss
  messageRow! = 0
_DELAY time_delay_unit*8
  COLOR 10
  SOUND 800, 1
  LOCATE 27, 6
  PRINT "       NOT ENOUGH POINTS !!"
_DELAY time_delay_unit*8
  LOCATE 27, 6
  PRINT "                           "
_DELAY time_delay_unit*4
  LOCATE 27, 6
  SOUND 800, 1
  PRINT "       NOT ENOUGH POINTS !!"
_DELAY time_delay_unit*8
  LOCATE 27, 6
  PRINT "                           "
_DELAY time_delay_unit*4
  LOCATE 27, 6
  SOUND 800, 1
  PRINT "       NOT ENOUGH POINTS !!"
_DELAY time_delay_unit*8
  LOCATE 27, 6
  PRINT "                            "
_DELAY time_delay_unit*4
  LOCATE 27, 6
  SOUND 800, 1
  PRINT "       NOT ENOUGH POINTS !!"
_DELAY time_delay_unit*8
  LOCATE 27, 6
  PRINT "                           "
_DELAY time_delay_unit*16

' Insult the player
ShowLoseMessage:
  SOUND 200, 3
  SOUND 120, 5
  COLOR 13
  LOCATE 27, 6 + messageRow!
  PRINT " ***** YOU LOSE, WEENIE !!! *******"
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                                   "
_DELAY time_delay_unit*8
  SOUND 200, 3
  SOUND 120, 5
  LOCATE 27, 6 + messageRow!
  PRINT " ***** YOU LOSE, WEENIE !!! *******"
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                                   "
_DELAY time_delay_unit*8
  SOUND 200, 3
  SOUND 120, 5
  LOCATE 27, 6 + messageRow!
  PRINT " ***** YOU LOSE, WEENIE !!! *******"
_DELAY time_delay_unit*8
  LOCATE 27, 6 + messageRow!
  PRINT "                                   "
_DELAY time_delay_unit*8
  SOUND 200, 3
  SOUND 120, 5
  LOCATE 27, 6 + messageRow!
  PRINT " ***** YOU LOSE, WEENIE !!! *******"
_DELAY time_delay_unit*32
  messageRow! = 0

' Calculate the score change and update stats
ShowFinalScores:
  CLS 0
  
  GamesPlayed! = playTbl!(slotNum!, 6)
  IF score! < 60 THEN loseFlag! = 1
  
  playTbl!(slotNum!, 3) = playTbl!(slotNum!, 3) + victoryFlag!
  playTbl!(slotNum!, 4) = playTbl!(slotNum!, 4) + loseFlag!
  
  IF victoryFlag! = 1 THEN score! = score! + 2000
  IF loseFlag! = 1 THEN score! = score! - 2000
  
  IF score! > playTbl!(slotNum!, 2) THEN playTbl!(slotNum!, 2) = score!

  AverageScore! = AverageScore! * GamesPlayed!
  GamesPlayed! = GamesPlayed! + 1
  playTbl!(slotNum!, 6) = GamesPlayed!
  AverageScore! = AverageScore! + score!
  AverageScore! = AverageScore! / GamesPlayed!
  playTbl!(slotNum!, 5) = AverageScore!
  GOSUB ShowHighScoreTable
  GOSUB SavePlayersFile
  GOSUB PromptKeyOrExit

' We got the OK to play again, reset things  
  victoryFlag! = 0
  loseFlag! = 0
    
  FOR CompReset! = 1 TO 10
    FOR StatReset! = 1 TO 4
      compStat!(CompReset!, StatReset!) = 0
    NEXT StatReset!
  NEXT CompReset!
  cmdBuf$ = ""
  GOTO StartIntro

' I/O to load existing player stats
LoadPlayersFile:
  OPEN "players" FOR INPUT AS #1
  INPUT #1, numPlayers!

  FOR PlayerNum! = 1 TO numPlayers!
    INPUT #1, compName$
    playTbl!(PlayerNum!, 1) = CSNG(LEN(compName$))
    namesBuf$ = namesBuf$ + compName$
    INPUT #1, histHiSc!
    playTbl!(PlayerNum!, 2) = histHiSc!
    INPUT #1, GamesPlayed!
    playTbl!(PlayerNum!, 6) = GamesPlayed!
    INPUT #1, Wins!
    playTbl!(PlayerNum!, 3) = Wins!
    INPUT #1, Losses!
    playTbl!(PlayerNum!, 4) = Losses!
    INPUT #1, AverageScore!
    playTbl!(PlayerNum!, 5) = AverageScore!
  NEXT PlayerNum!
  CLOSE #1
  RETURN

' I/O to save player stats
SavePlayersFile: 
  
  OPEN "players" FOR OUTPUT AS #1
  WRITE #1, numPlayers!
  namePos! = 1

  FOR PlayerNum! = 1 TO numPlayers!
    
    nameLen! = playTbl!(PlayerNum!, 1)
    
    compName$ = MID$(namesBuf$, namePos!, nameLen!)
    namePos! = namePos! + nameLen!
    WRITE #1, compName$
    WRITE #1, playTbl!(PlayerNum!, 2)
    WRITE #1, playTbl!(PlayerNum!, 6)
    WRITE #1, playTbl!(PlayerNum!, 3)
    WRITE #1, playTbl!(PlayerNum!, 4)
    WRITE #1, playTbl!(PlayerNum!, 5)
  NEXT PlayerNum!
  
  CLOSE #1
  RETURN

' Display the player/scores table
ShowHighScoreTable: 
  namePos! = 1
  COLOR 3
  LOCATE 1, 1
  PRINT " #  name      max   |---games---| mean   #  name      max   |---games---| mean"
  PRINT "             score  #   won  lost score              score  #   won  lost score";
  PRINT ""
  PRINT ""

  bestAvg! = -999999
  champSlot! = 0

  FOR PlayerNum! = 1 TO numPlayers!

    IF PlayerNum! < 22 THEN
      colBase! = 1
    ELSE
      colBase! = 41
    END IF
    
    hiScSlot! = playTbl!(PlayerNum!, 2)
    winsSlot! = playTbl!(PlayerNum!, 3)
    lossSlot! = playTbl!(PlayerNum!, 4)
    GamesPlayed! = playTbl!(PlayerNum!, 6)
    AverageScore! = playTbl!(PlayerNum!, 5)

    IF AverageScore! > bestAvg! THEN
      champSlot! = PlayerNum!
    END IF

    IF PlayerNum! > 21 THEN
      LOCATE PlayerNum! - 18, 40
    END IF

    nameLen! = playTbl!(PlayerNum!, 1)

    COLOR 15
    PRINT TAB(colBase!); PlayerNum!;


    IF PlayerNum! > 9 THEN
      PRINT "";
    ELSE
      PRINT " ";
    END IF


    COLOR 10
    PRINT MID$(namesBuf$, namePos!, nameLen!);

    IF champSlot! = PlayerNum! THEN
      champName$ = MID$(namesBuf$, namePos!, nameLen!)
    END IF
    IF AverageScore! > bestAvg! THEN
      bestAvg! = AverageScore!
    END IF

    COLOR 9
    PRINT TAB(13 + colBase!); hiScSlot!;
    COLOR 7
    PRINT TAB(colBase! + 19); GamesPlayed!;
    COLOR 13
    PRINT TAB(colBase! + 24); winsSlot!;
    COLOR 12
    PRINT TAB(colBase! + 29); lossSlot!;
    COLOR 14
    PRINT TAB(34 + colBase!); INT(AverageScore!)

    namePos! = namePos! + nameLen!
  NEXT PlayerNum!

  LOCATE 26, 10
  COLOR 2
  PRINT "Current champion player is ";
  COLOR 12
  PRINT champName$;
  COLOR 2
  PRINT ", with a mean score of";
  COLOR 13
  PRINT bestAvg!

  LINE (0, 0)-(639, 460), 14, B
  LINE (320, 0)-(320, 392), 14
  LINE (2, 392)-(637, 420), 11, B
  LINE (0, 40)-(640, 40), 14
  LINE (2, 422)-(637, 458), 14, B
  RETURN

' Prompt player to choose their player ID
SelectPlayer: 
  compName$ = ""
  LOCATE 28, 5
  COLOR 15
  INPUT "Enter player # (99 for new player):"; slotNum!
  slotNum! = INT(slotNum!)
  
  IF slotNum! < 1 THEN GOTO SelectPlayer
  
  LOCATE 28, 5
  PRINT "                                                   "

  IF slotNum! > numPlayers! THEN GOTO SelectPlayerNew

  namePos! = 1
  FOR PlayerNum! = 1 TO slotNum!
    nameLen! = playTbl!(PlayerNum!, 1)
    playerName$ = MID$(namesBuf$, namePos!, nameLen!)
    namePos! = namePos! + nameLen!
  NEXT PlayerNum!
  
  AverageScore! = playTbl!(slotNum!, 5)
  RETURN

' Player asked to make a new slot  
SelectPlayerNew: 
  
  IF numPlayers! >= 43 THEN
    SOUND 800, 2
    SOUND 400, 2
    SOUND 800, 2
    SOUND 400, 2
    SOUND 800, 2
    SOUND 400, 2
    LOCATE 28, 5
    PRINT "PLAYER FILE FULL.  USE EXISTING NAME."
_DELAY time_delay_unit*24
    GOTO SelectPlayer
  END IF

  slotNum! = numPlayers! + 1
  numPlayers! = slotNum!

  LOCATE 28, 5
  INPUT "Enter player name: ", playerName$
  IF LEN(playerName$) > 9 THEN
    playerName$ = LEFT$(playerName$, 9)
  END IF
  
  namesBuf$ = namesBuf$ + playerName$
  playTbl!(slotNum!, 1) = CSNG(LEN(playerName$))
  
  GOTO ShowHighScoreTable

' Player bricked their machine, make them wait
RepairWait:
  LOCATE 27, 6
  COLOR 13
  PRINT lockMsg$
RepairTimeLoop:
  curTime! = TIMER
  FOR compI! = 1 TO 10
    drawX! = compStat!(compI!, 4)
    drawY! = compStat!(compI!, 3)
    IF compStat!(compI!, 1) = 0 THEN 
	  GOSUB AnimateComputerScreenLines
	ELSE
      curTime! = TIMER
      alTarget! = compI!
      IF compStat!(alTarget!, 2) < curTime! THEN GOSUB AlFixedAMachine
	END IF
  NEXT compI!
  IF TIMER < repairEnd! THEN GOTO RepairTimeLoop
  
' Player's machine is fixed, let them know
  SOUND 3000, 4
  LOCATE 27, 6
  COLOR 2
  PRINT rstMsg$
  cmdBuf$ = ""
  _DELAY time_delay_unit*12
  LOCATE 27, 6
  PRINT "                                           "
  RETURN

PromptKeyOrExit: 
  COLOR 15
  keyIn$ = ""
  LOCATE 30, 35
  PRINT "Hit any key to continue, or <Esc> to quit";
PromptKeyOrExitWait:
  keyIn$ = INKEY$
  IF keyIn$ = CHR$(27) THEN END
  IF LEN(keyIn$) = 0 THEN GOTO PromptKeyOrExitWait
  keyIn$ = ""
  RETURN

