import sys
import os
import subprocess

# Auto-install dependency if missing
try:
    from midiutil import MIDIFile
except ImportError:
    print("The 'midiutil' package is required to generate the MIDI file.")
    print("Attempting to install 'midiutil' automatically via pip...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "midiutil"])
        from midiutil import MIDIFile
        print("midiutil successfully installed!\n")
    except Exception as e:
        print(f"Failed to auto-install midiutil: {e}")
        print("Please install it manually by running: pip install midiutil")
        sys.exit(1)


def generate_midi():
    filename = "russian_gypsy_rubato_waltz.mid"
    
    # Create MIDIFile object with 2 tracks:
    # Track 0: Weeping Violin (Channel 0)
    # Track 1: Heavy Russian Accordion (Channel 1)
    # NOTE: deinterleave=False prevents the common midiutil error "IndexError: pop from empty list"
    MyMIDI = MIDIFile(numTracks=2, adjust_origin=True, deinterleave=False)
    
    # Initialize Time Signatures (3/4 time signature)
    MyMIDI.addTimeSignature(0, 0, 3, 2, 24)
    MyMIDI.addTimeSignature(1, 0, 3, 2, 24)
    
    # Track 0: Violin (Program 40)
    MyMIDI.addProgramChange(0, 0, 0, 40)
    # Track 1: Accordion (Program 21)
    MyMIDI.addProgramChange(1, 1, 0, 21)
    
    # C Hungarian Minor Steps (C Gypsy Scale): C, D, Eb, F#, G, Ab, B, C
    # Indices mapped to MIDI notes to allow programmatic virtuoso runs
    GYPSY_SCALE_MAP = [0, 2, 3, 6, 7, 8, 11]
    
    def get_gypsy_pitch(scale_index):
        """Helper to get pitch in Hungarian Minor based on scale step index"""
        octave = scale_index // 7
        step = scale_index % 7
        return 48 + (octave * 12) + GYPSY_SCALE_MAP[step]

    # Chord profiles containing base root, alternating dominant, and mid-range chords
    CHORDS = {
        'Cm':   {'bass': 48, 'alt': 43, 'notes': [51, 55, 60]}, # C minor
        'Fm':   {'bass': 41, 'alt': 48, 'notes': [53, 56, 60]}, # F minor
        'G7':   {'bass': 43, 'alt': 50, 'notes': [47, 50, 53, 59]}, # G dominant 7
        'Ab':   {'bass': 44, 'alt': 51, 'notes': [48, 51, 56]}, # Ab Major
        'Ddim':{'bass': 50, 'alt': 44, 'notes': [53, 56, 59]}  # D diminished (crying chord)
    }

    # We write tempo events on nearly every beat to create organic, elastic timing.
    # Section 1: Intro Lament (Beats 0 - 24) -> Heavy Rubato, fluctuating dramatically
    # Section 2: Main Waltz (Beats 24 - 72) -> Slow Burn, steady-ish with slight phrase pull-backs
    # Section 3: Accelerando (Beats 72 - 120) -> Dynamic speed increase from 125 up to 230 BPM!
    # Section 4: Outro Conflagration (Beats 120 - 150) -> Presto Frenzy, ending with a deep slow-down crash
    
    # --- WRITE TEMPO EVENTS ---
    # Section 1: Intro Lament (Beats 0-24)
    lament_tempos = [60, 68, 54, 62, 70, 50, 58, 64, 48, 65, 72, 55, 63, 69, 52, 60, 70, 45, 60, 70, 80, 75, 60, 40]
    for b in range(24):
        MyMIDI.addTempo(0, b, lament_tempos[b])
        MyMIDI.addTempo(1, b, lament_tempos[b])
        
    # Section 2: Main Waltz (Beats 24-72)
    # 16 measures, minor phrase accelerations and ritardandos
    for measure in range(16):
        m_start = 24 + (measure * 3)
        # Push forward slightly on beats 1 & 2, hold back dramatically on beat 3 (classic gypsy lilt)
        MyMIDI.addTempo(0, m_start, 126)
        MyMIDI.addTempo(1, m_start, 126)
        MyMIDI.addTempo(0, m_start + 1, 130)
        MyMIDI.addTempo(1, m_start + 1, 130)
        MyMIDI.addTempo(0, m_start + 2, 114) # Weeping ritardando on beat 3
        MyMIDI.addTempo(1, m_start + 2, 114)

    # Section 3: The Accelerando - Burning on Fire (Beats 72-120)
    # Smooth, continuous speed buildup from 125 BPM up to 225 BPM!
    start_accel_tempo = 125
    end_accel_tempo = 225
    for b in range(48):
        beat_idx = 72 + b
        temp = int(start_accel_tempo + (end_accel_tempo - start_accel_tempo) * (b / 47))
        MyMIDI.addTempo(0, beat_idx, temp)
        MyMIDI.addTempo(1, beat_idx, temp)

    # Section 4: Final Climax and Crash (Beats 120-150)
    # Absolute Presto (230 BPM), collapsing into a massive sudden ritardando at the very end
    for b in range(24):
        beat_idx = 120 + b
        MyMIDI.addTempo(0, beat_idx, 230)
        MyMIDI.addTempo(1, beat_idx, 230)
    # Sudden tragic collapse for the final 2 measures (6 beats)
    for b in range(6):
        beat_idx = 144 + b
        temp = int(180 - (b * 25)) # Plunge tempo down to ~55 BPM
        MyMIDI.addTempo(0, beat_idx, max(temp, 45))
        MyMIDI.addTempo(1, beat_idx, max(temp, 45))

    # Note format: (pitch, duration, start_offset, volume)
    # Violin Lamenting Solo (Beats 0-24)
    lament_violin = [
        # M1 (Cm feels)
        (get_gypsy_pitch(7), 2.5, 0.0, 95),  # G4
        # M2
        (get_gypsy_pitch(8), 1.0, 3.0, 100), # Ab4
        (get_gypsy_pitch(7), 1.0, 4.0, 85),  # G4
        (get_gypsy_pitch(6), 1.0, 5.0, 95),  # F#4 (The painful gypsy interval!)
        # M3
        (get_gypsy_pitch(7), 3.0, 6.0, 105), # G4 swell
        # M4
        (get_gypsy_pitch(5), 1.5, 9.0, 90),  # Eb4
        (get_gypsy_pitch(4), 0.5, 10.5, 75), # D4
        (get_gypsy_pitch(3), 1.0, 11.0, 95), # C4
        # M5 (Dm dim feels)
        (get_gypsy_pitch(2), 2.0, 12.0, 98), # B3
        (get_gypsy_pitch(3), 1.0, 14.0, 85), # C4
        # M6
        (get_gypsy_pitch(4), 1.5, 15.0, 102),# D4
        (get_gypsy_pitch(5), 0.5, 16.5, 90), # Eb4
        (get_gypsy_pitch(6), 1.0, 17.0, 110),# F#4
        # M7 (Heavy landing)
        (get_gypsy_pitch(7), 3.0, 18.0, 115),# G4 weeping sustain
        # M8 (Violent rapid sweep downward)
        (get_gypsy_pitch(8), 0.375, 21.0, 105), # Ab4
        (get_gypsy_pitch(7), 0.375, 21.375, 100),# G4
        (get_gypsy_pitch(6), 0.375, 21.75, 95),  # F#4
        (get_gypsy_pitch(5), 0.375, 22.125, 95), # Eb4
        (get_gypsy_pitch(4), 0.375, 22.5, 90),   # D4
        (get_gypsy_pitch(3), 0.375, 22.875, 105),# C4
    ]

    for pitch, duration, offset, vol in lament_violin:
        MyMIDI.addNote(0, 0, pitch, offset, duration, vol)

    # Accordion Accompaniment during Intro (Heavy, breathing bellows)
    intro_chords = ['Cm', 'Cm', 'Cm', 'Cm', 'Ddim', 'Ddim', 'G7', 'G7']
    for m in range(8):
        beat_p = m * 3
        chord = CHORDS[intro_chords[m]]
        # Staggered chord entry (arpeggiating up to simulate bellow push)
        MyMIDI.addNote(1, 1, chord['bass'], beat_p, 3.0, 75)
        for i, note in enumerate(chord['notes']):
            # Stagger each note by 0.08 beats
            MyMIDI.addNote(1, 1, note, beat_p + (i * 0.08), 2.5, 58)

    # Beats 24 - 72. Violin starts a sweeping Gypsy Waltz melody.
    waltz_chords = [
        'Cm', 'Cm', 'Fm', 'Fm', 'G7', 'G7', 'Cm', 'Cm',
        'Cm', 'Cm', 'Fm', 'Fm', 'Ddim', 'G7', 'Cm', 'Cm'
    ]
    
    # Melody notes for Section 2
    # Formatted: (pitch, duration, beat_position, volume)
    sec2_melody = [
        # M1 (Cm)
        (get_gypsy_pitch(3), 1.5, 24.0, 95),  # C4
        (get_gypsy_pitch(4), 0.5, 25.5, 85),  # D4
        (get_gypsy_pitch(5), 1.0, 26.0, 100), # Eb4
        # M2
        (get_gypsy_pitch(6), 2.0, 27.0, 105), # F#4
        (get_gypsy_pitch(7), 1.0, 29.0, 110), # G4
        # M3 (Fm)
        (get_gypsy_pitch(10), 2.0, 30.0, 115),# C5
        (get_gypsy_pitch(9), 1.0, 32.0, 100), # B4
        # M4
        (get_gypsy_pitch(8), 3.0, 33.0, 112), # Ab4 (crying hang-over)
        # M5 (G7)
        (get_gypsy_pitch(7), 1.5, 36.0, 98),  # G4
        (get_gypsy_pitch(6), 0.5, 37.5, 90),  # F#4
        (get_gypsy_pitch(7), 1.0, 38.0, 105), # G4
        # M6
        (get_gypsy_pitch(5), 2.0, 39.0, 95),  # Eb4
        (get_gypsy_pitch(4), 1.0, 41.0, 98),  # D4
        # M7 (Cm)
        (get_gypsy_pitch(3), 3.0, 42.0, 110), # C4
        # M8
        (get_gypsy_pitch(2), 1.5, 45.0, 90),  # B3
        (get_gypsy_pitch(3), 0.5, 46.5, 85),  # C4
        (get_gypsy_pitch(4), 1.0, 47.0, 100), # D4
        # M9 (Cm repeat sweep higher!)
        (get_gypsy_pitch(5), 1.5, 48.0, 102), # Eb4
        (get_gypsy_pitch(6), 0.5, 49.5, 95),  # F#4
        (get_gypsy_pitch(7), 1.0, 50.0, 112), # G4
        # M10
        (get_gypsy_pitch(10), 2.0, 51.0, 118),# C5
        (get_gypsy_pitch(9), 1.0, 53.0, 110), # B4
        # M11 (Fm)
        (get_gypsy_pitch(11), 2.0, 54.0, 120),# D5
        (get_gypsy_pitch(10), 1.0, 56.0, 115),# C5
        # M12
        (get_gypsy_pitch(8), 3.0, 57.0, 112), # Ab4
        # M13 (Ddim)
        (get_gypsy_pitch(7), 1.5, 60.0, 105), # G4
        (get_gypsy_pitch(6), 0.5, 61.5, 100), # F#4
        (get_gypsy_pitch(7), 1.0, 62.0, 110), # G4
        # M14 (G7)
        (get_gypsy_pitch(5), 1.0, 63.0, 105), # Eb4
        (get_gypsy_pitch(4), 1.0, 64.0, 100), # D4
        (get_gypsy_pitch(2), 1.0, 65.0, 108), # B3
        # M15 (Cm)
        (get_gypsy_pitch(3), 3.0, 66.0, 115), # C4
        # M16 (Tension build-up notes)
        (get_gypsy_pitch(7), 1.0, 69.0, 95),  # G4 staccato
        (get_gypsy_pitch(7), 1.0, 70.0, 105), # G4 staccato
        (get_gypsy_pitch(7), 1.0, 71.0, 118), # G4 staccato (igniting the fire!)
    ]

    for pitch, duration, beat_p, vol in sec2_melody:
        # Give the violin a beautiful phrasing lag (0.02 beats late) to feel deeply authentic
        MyMIDI.addNote(0, 0, pitch, beat_p + 0.02, duration, vol)

    # Waltz Accompaniment for Section 2 (Classic Gypsy Oom-Pah-Pah with Alternating Bass)
    prev_chord = None
    use_alt_bass = False
    
    for m in range(16):
        beat_pointer = 24 + (m * 3)
        chord_name = waltz_chords[m]
        chord_info = CHORDS[chord_name]
        
        if chord_name != prev_chord:
            use_alt_bass = False
        
        bass_note = chord_info['alt'] if use_alt_bass else chord_info['bass']
        use_alt_bass = not use_alt_bass
        prev_chord = chord_name
        
        # Beat 1: Strong Accordion Bass
        MyMIDI.addNote(1, 1, bass_note, beat_pointer, 1.0, 85)
        # Beats 2 & 3: Double Strum Triads (Staggered to simulate bellows dragging)
        for chord_beat in [1.0, 2.0]:
            stagger_time = beat_pointer + chord_beat
            for idx, note in enumerate(chord_info['notes']):
                # Beautiful accordion roll effect
                MyMIDI.addNote(1, 1, note, stagger_time + (idx * 0.04), 0.9, 62 - int(chord_beat * 5))

    # Beats 72 - 120 (16 measures). The Tempo accelerates violently!
    # Accompaniment shifts to frantic drive.
    # Violin plays sweeping arpeggios/scale runs scaling higher and higher.
    accel_chords = [
        'Cm', 'Fm', 'G7', 'Cm', 'Cm', 'Fm', 'G7', 'Cm',
        'Ab', 'Fm', 'Cm', 'G7', 'Cm', 'Ddim', 'G7', 'G7'
    ]
    
    for m in range(16):
        beat_pointer = 72 + (m * 3)
        chord_name = accel_chords[m]
        chord_info = CHORDS[chord_name]
        
        # Accompaniment velocity scales up as speed increases
        current_volume = int(60 + (m * 2.2))
        
        # Accordion drive becomes aggressive
        MyMIDI.addNote(1, 1, chord_info['bass'], beat_pointer, 1.0, current_volume + 15)
        # Accelerando chord strokes are more manic and dry (staccato)
        for chord_beat in [1.0, 2.0]:
            stagger_time = beat_pointer + chord_beat
            for idx, note in enumerate(chord_info['notes']):
                MyMIDI.addNote(1, 1, note, stagger_time + (idx * 0.02), 0.7, current_volume)

        # Programmable Fast Gypsy Runs for Violin:
        # We programmatically craft sweeping runs based on the measure count to keep code compact but highly complex.
        scale_start_index = 3 + (m % 4) * 2  # Sweeps start progressively higher
        run_vol = int(95 + (m * 1.8))
        
        if m % 2 == 0:
            # Ascending Run (6 eighth-notes in gypsy minor)
            for step in range(6):
                note_pitch = get_gypsy_pitch(scale_start_index + step)
                MyMIDI.addNote(0, 0, note_pitch, beat_pointer + (step * 0.5), 0.45, run_vol)
        else:
            # Jagged, Weeping Arpeggiated Jumps (staccato and fiery)
            pitches = [
                get_gypsy_pitch(scale_start_index + 4),
                get_gypsy_pitch(scale_start_index + 2),
                get_gypsy_pitch(scale_start_index + 3),
                get_gypsy_pitch(scale_start_index + 1),
                get_gypsy_pitch(scale_start_index + 2),
                get_gypsy_pitch(scale_start_index)
            ]
            for step, pitch in enumerate(pitches):
                MyMIDI.addNote(0, 0, pitch, beat_pointer + (step * 0.5), 0.4, run_vol + 5)

    # Beats 120 - 150. Absolute Presto (230 BPM). 
    # Heaviest accentuation of the waltz rhythm.
    climax_chords = [
        'Cm', 'Cm', 'Fm', 'Fm', 'G7', 'G7', 'Cm', 'Cm', # 8m
        'Ab', 'Ab', 'Cm', 'Cm', 'Ddim', 'G7'            # 6m -> total 14m (ends at beat 144)
    ]
    
    for m in range(14):
        beat_pointer = 120 + (m * 3)
        chord_name = climax_chords[m]
        chord_info = CHORDS[chord_name]
        
        # Heavy, crashing beats
        MyMIDI.addNote(1, 1, chord_info['bass'], beat_pointer, 1.0, 115)
        for chord_beat in [1.0, 2.0]:
            stagger_time = beat_pointer + chord_beat
            for idx, note in enumerate(chord_info['notes']):
                MyMIDI.addNote(1, 1, note, stagger_time, 0.8, 98) # Dry, unified strikes (no stagger)

        # Violin Screaming Melody (High registry octaves, shrieking and burning)
        # Playing double-stop leaps (playing octaves)
        high_pitch = get_gypsy_pitch(10 + (m % 3) * 2) # High C5, Eb5, G5 ranges
        low_pitch = high_pitch - 12
        MyMIDI.addNote(0, 0, high_pitch, beat_pointer, 2.0, 122)
        MyMIDI.addNote(0, 0, low_pitch, beat_pointer, 2.0, 110)
        # Intense double-stop eighth-note pickups on beat 3
        pickup_pitch = get_gypsy_pitch(11 + (m % 3) * 2)
        MyMIDI.addNote(0, 0, pickup_pitch, beat_pointer + 2.0, 0.9, 125)

    # BEATS 144 - 150: THE COLLAPSE (Grand Ritardando into Silence and tragic end-crash)
    # Beat 144: G7 chord held as tempo plummets
    MyMIDI.addNote(1, 1, CHORDS['G7']['bass'] - 12, 144, 3.0, 110) # Ultra-deep bass
    for note in CHORDS['G7']['notes']:
        MyMIDI.addNote(1, 1, note, 144, 3.0, 85)
    
    # Weeping Violin final cadenza (Very slow, dying vibrato)
    MyMIDI.addNote(0, 0, get_gypsy_pitch(11), 144, 1.5, 120) # High D5
    MyMIDI.addNote(0, 0, get_gypsy_pitch(10), 145.5, 1.5, 110) # High C5
    
    # Beat 147: The ultimate tragical, violent crash (C minor chord + root bass, loud, short, dry)
    MyMIDI.addNote(1, 1, CHORDS['Cm']['bass'] - 12, 147, 1.0, 127) # Massive low C1-C2 crash
    for note in CHORDS['Cm']['notes']:
        MyMIDI.addNote(1, 1, note, 147, 1.0, 120)
    MyMIDI.addNote(0, 0, get_gypsy_pitch(10), 147, 1.0, 127) # Violins screaming high C5 crash

    # Write file
    try:
        with open(filename, "wb") as output_file:
            MyMIDI.writeFile(output_file)
        print(f"\nSuccess! Tragic Gypsy MIDI generated: '{os.path.abspath(filename)}'")
        print("Listen and watch your soul catch fire.")
    except Exception as e:
        print(f"Error saving MIDI file: {e}")


if __name__ == "__main__":
    generate_midi()
