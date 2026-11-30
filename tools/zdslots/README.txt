ZDSlots - 6 Gauntlet save slots

Files
  zdslots.c        DLL source (slot panel, save path per slot, delete dialog, hooks)
  patch_slots.py   adds LoadLibraryA("zdslots.dll") stub at the exe entry point
  make_slotbox.py  builds images/slotbox.jpg + images/_slotbox.gif from the dialog box
  zdis.py          small disassembler / xref helper (needs: pip install capstone)

Build DLL (needs zig: pip install ziglang)
  python -m ziglang cc -target x86-windows-gnu -shared -Os -s -o zdslots.dll zdslots.c -lkernel32 -luser32

Patch exe (run on an exe that does NOT have the stub yet)
  python patch_slots.py ZDPlus.exe.in ZDPlus.exe
  python patch_slots.py ZDPlusO.exe.in ZDPlusO.exe

Save files
  slot 1      userdata/prc<user>.sav       (same name as before, old save = slot 1)
  slot 2..6   userdata/prc<user>_<slot>.sav
  <save>.inf  1 byte: 1 = Survival, 0 = Practice
Log: zdslots.log in the game folder.

Special balls (also in zdslots.dll)
  make_balls.py    builds images/zdx_rainbow.png, zdx_skull.png, zdx_frog.png, zdx_minifrog.png (needs Pillow)
  zdballs.ini      (game folder) spawn rates, points, how many balls the skull frog eats
  Stored as Ball power types 5 rainbow / 6 skull / 7 frog (+0x60), so saves keep them.
  Hooks: Ball vtable Draw 0x4fe3c0, Board vtable Draw 0x4fe87c, CountGroup 0x405730 (jmp),
         call Board::ActivatePower at 0x4175e8.

Timeless mode (also in zdslots.dll)
  make_timeless.py builds images/gaunttimelessbutton.png (108x22 cells, sits on the ledge under the statue; needs Pillow)
  zdballs.ini      [Timeless] Seconds = time on the clock
  A Practice board plus a countdown; at 0 it calls Board::LoseLife 0x421430, the routine used
  when a ball reaches the hole. High scores use tables prefixed t_. Save slots: <save>.inf is
  now 5 bytes: mode (0 practice, 1 survival, 2 timeless) + frames left.
  Adventure Timeless: [Modes] Timeless lists adventure levels; seconds from [Timeless S-L] Seconds
  (else [Timeless] Seconds). The same countdown and HUD branch (it replaces the par time), at
  0.0 Board::LoseLife; a loaded adventure game starts the clock from full.
  Hooks: PracticeScreen vtable Added 0x502b08, Removed 0x502b0c, Resize 0x502b38, listener
  ButtonDepress 0x502af4; HUD cave 0x4fde90; label 0x439394; score prefix 0x42138c 0x43b713
  0x43b72b; refresh calls 0x43bee1 0x43bf83; save-score calls 0x421515 0x43553c.

Harder balls (also in zdslots.dll)
  Ball power types 8 bomb / 9 chameleon / 10 lock; sprites from make_balls.py
  (zdx_bomb, zdx_chameleon, zdx_lock, zdx_lock1). Tuning and first stage in zdballs.ini:
  stages 1-4 none, 5 rainbow + frog, 7 skull + chameleon, 9 bomb + lock (<Kind>FromStage).
  Type 11 time ball (zdx_time, up arrow, drawn upright): spawns only on Timeless boards
  ([Balls] TimeFreq); when it explodes (ActivatePower hook) the clock gets TimeBonus seconds.
  Stage = level object +0xa4 (+1), the N in "Level N-x". Timers/lock hits live in the DLL,
  so a loaded save starts them fresh.
  Hooks: call CurveMgr advance 0x41cb58 (bomb speed-up: settings +0x20 speed / +0x60 maxspeed
  scaled for that call, curve +0x64 = current speed), call CheckSet 0x41ba05 after a shot ball
  lands (locked neighbours take a hit first). Locked balls break runs in CountGroup.

Quiz and Condition modes (also in zdslots.dll), adventure levels listed in zdballs.ini [Modes]
  Quiz      [Quiz S-L] Chain (Chain2..) / Ammo / Stop. Uses the game's fixed-count mode: settings
            +0x2c (balls) = chain length, so StartLevel pre-makes exactly that many pending balls
            (recoloured in order) and never adds more; the level is won when they are gone.
            Power-up frequencies (+0x64..+0x70) are set out of reach. The chain rolls to Stop % and
            holds (CurveAdvance hook). The frog loads from Ammo; with no ammo left and nothing
            moving for 1.5 s, Board::LoseLife. Groove (1/3 size, shown once the board is playing, state 1): images/zdx_quizgroove +
            zdx_qballs. The chain waits during the level intro (state 0) and then rolls in fast.
            make_quiz.py designs a chain + ammo order that is solvable:
              make_quiz.py <balls> <colours> <seed> [spare] [front] [paths]
            front (0..1) = how often the solution takes the run nearest the stop next (high =
            easy); paths 2 makes Chain + Chain2 and mixes both solutions into Ammo. The 10
            puzzles (4-1 tutorial, 4-9 .. 12-9 easy to hard) name their command in zdballs.ini.
  Condition [Condition S-L] Goal = auto | color:B:120 | special:8 | coin:3. The gauge (+0x140)
            shows the goal; when it is met the stock "score reached" event runs (stop adding balls).
            Coins = board +0x1b8. Icons: images/zdx_goalicons (6 colours, special, coin).
            HUD: goal icon at the gauge's left end, then only the number still needed (target -
            count, counts down to 0), drawn like the clock: font 0x547f10, 8-way black outline,
            white, baseline y 17. The clock (cave 0x4fde00, centred in the gauge; table of
            {dx,dy,colour} at 0x4fdf00, y = dy + 0x11) moves right by 44 (H_ClockX at 0x4fde2d).
            Colour letters BYRGPW = 0..5 = ball +0x8.
  make_modes.py builds the images (uses mock_modes.py, which also draws the mockups).
  Instructions: zdballs.ini [Help] Quiz / Condition / Timeless / Balls1..3 = adventure levels
            that get the game's own HelpScreen with images/zdx_helpquiz / zdx_helpcond /
            zdx_helptime / zdx_helpballs1..3 (make_help.py: helpfront.jpg with a new title and
            panels). Shown when the level before is over, after "complete" and the fireworks and
            before the next map loads: the transition object's "timer done" step 0x429300
            (this +0x44 >= +0x40; this +4 = board, board +0xfc = next level, +0xf8 = current)
            is reached by the jmp at 0x429421, which now goes to H_TransDone; it waits while a
            help screen is up. A game started on such a level gets it at StartLevel instead (not
            on a retry, not on a loaded game). App::ShowHelp 0x43c4d0 (screen at app +0x5f4),
            OK -> App::HelpClosed 0x4403e0 (unpauses; also opens the "GO" dialog if board +0x158,
            set by LoadGame 0x41c1c0, so we skip then). While ours is up: HelpScreen Draw
            (0x50144c +0x40) draws our picture and the label "Don't show this again." for the
            checkbox (+0x70, checked = +0x60) with the stock label call 0x42a4d0 / font 0x547ef8;
            HelpBack 0x501374, HelpWidget1/2/3 0x501934/0x5011fc/0x5012bc draw nothing. The game
            writes the checkbox to the profile's help-at-startup flag (+0x614 -> +0x38) in
            RemovedFromManager (0x50144c +8, 0x4346a0): our hook keeps a ticked box in
            userdata/zdhelp.ini [Hidden] and hands the game back the profile's own value.
  Hooks: call CurveReset 0x41a7d5; Board::UpdateGun: Reload 0x40a288, NeedsLoad 0x40a1fb/0x40a293,
  SetNextColor 0x40a1f0; Curve explode-ball 0x417540 calls at 0x4148aa (bomb power pass) and
  0x41b1b7 (each ball of a matched group) count the goal; gauge update 0x421a6e; score check 0x421ae5
  (mov eax,[esi+0xb8] -> call stub). Counters are kept in userdata/adv<user>.sav.zdq on save.
  Exe facts: Gun +0x2c mouth bullet, +0x30 spare, +0x34 state; Gun::Reload 0x409900(colour, anim,
  power); win check 0x421930 (all paths: +0x34 balls and +0x40 pending = 0, no bullets +0x264);
  FONT_MONODIGIT 0x548054; gauge image 0x547e1c at (373, 2); ball image id = 0x4d + colour
  (blue, yellow, red, green, purple, white); level +0xa4 stage, +0xa8 level (0-based).
