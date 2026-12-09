# 06 – Script files, checksums and first English line in game

## Result
English text boots and displays in game (Yabause, patched copy of Disc 1).
Screenshot: output/poc_english_line.png (sequence: output/poc_sequence.png).
The original disc images were never modified; all patching was done on /root/tm/disc/t1.bin (copy).

Test line (GAME05.SZ, opening monologue), originally
「（俺の名前は#高見##公人#。きらめき高校3年生だ…）」 → `(My name is #..##..#. A Kirameki High senior)`

What the screenshot shows:
- Single-byte half-width ASCII (byte = 0x100 - ord(c)) renders cleanly, fixed width (half a kanji cell). About 26 characters fit per line, 2 lines visible per box.
- Player-name placeholders (#..##..#) still work inside English text; the game inserted the entered name.
- The box wraps automatically by character count, so words break mid-word ("Kirame / ki"). Reinsertion must insert its own breaks at word boundaries, or we patch the wrap routine. Need to find a forced line-break code (none confirmed yet).
- The speaker name box (top-left tab) is drawn from bytecode, not from the string; it showed the player's family name. Translating names in that box is a separate job.
- Lowercase, period, parentheses all present in the font.

## Corrections to earlier notes
- 2BA3 is the "…" glyph, not a line break. textcodec.py and both dump TSVs are updated ({n} → …).

## GAMExx.SZ layout (what's known)
- u16 at 0: H. String table base B = H + 4; strings start about H + 5.
- Bytes 2–3: unknown (not a checksum the game checks; the patched file loaded without touching them).
- Code region (bytecode) then null-terminated strings.
- No absolute u16/u32 pointers into the string table were found, so strings are likely consumed sequentially or by index. Our test kept the length identical (53 bytes, padded), so this is still unproven. Next test: change a string's length and see if later lines still display correctly.
- Opcode 0x80 with u16 operands around 0x0937: meaning unknown.

## DPK checksum (important)
Each DIRF entry's third u32 is CRC-32/BZIP2 of the file (poly 0x04C11DB7, init 0xFFFFFFFF, not reflected, xorout 0xFFFFFFFF). The game verifies it: a changed file without an updated CRC hangs at a black screen on load. Any reinsertion tool must rewrite it.

## Disc patching
tools/cdsector.py rewrites MODE1/2352 sectors and recomputes EDC/ECC (verified against untouched sectors). Final distribution should still be an xdelta patch against the original bin.

## Emulator workflow (container)
- Yabause 0.9.15 (qt), HLE BIOS, Xvfb :9 with GLX, data-track-only cue (one.cue). The two-track cue fails to load in Yabause.
- tools/press.sh: focus the window, press keys, screenshot. tools/run_to_scene.sh: boot to the opening scene (the name-entry cursor step is timing-fragile).
- For real testing, a better emulator (Mednafen/Kronos with a real BIOS) on Craig's machine would be faster and more accurate.

## Next steps
1. Length-changing test to learn whether strings are indexed or sequential.
2. Find a forced line-break code (or patch wrap), and the max chars per box.
3. Decode speaker opcodes so the name tab can be translated.
4. Optional: a proportional/narrower English font to fit more text per box.
