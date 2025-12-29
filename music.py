import numpy as np
import sounddevice as sd

# Generate full piano note frequencies with rounding
def generate_piano_notes():
    notes = {}
    key_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    for i in range(88):
        octave = (i + 9) // 12
        name = key_names[i % 12] + str(octave)
        freq = 27.5 * 2 ** (i / 12)
        notes[name] = round(freq, 2)  # round frequency to 2 decimal places
    return notes

class Piano():
    sample_rate = 44100

    # Generate all piano notes
    piano_notes = generate_piano_notes()

    @classmethod
    def piano_note(cls, frequency, duration):
        # Function to generate piano-like note
        t = np.linspace(0, duration, int(cls.sample_rate * duration), endpoint=False)

        # Add harmonics for a piano-like timbre
        wave = (np.sin(2*np.pi*frequency*t) + 
                0.5*np.sin(2*np.pi*frequency*2*t) + 
                0.25*np.sin(2*np.pi*frequency*3*t))

        # Normalize
        wave = wave / np.max(np.abs(wave))

        # Apply piano-like envelope (fast attack, exponential decay)
        envelope = np.exp(-3 * t)
        wave = wave * envelope

        return wave

    @classmethod
    def playSong(cls, melody):
        # Create the audio
        song = np.array([], dtype=np.float32)
        for note_name, duration in melody:
            freq = cls.piano_notes[note_name]
            note_wave = cls.piano_note(freq, duration)
            song = np.concatenate((song, note_wave))

        # Play the melody
        sd.play(song, cls.sample_rate)
        sd.wait()