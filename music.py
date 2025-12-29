import numpy as np
import io
import wave


# Generate full piano note frequencies with rounding
def generate_piano_notes():
    notes = {}
    # Start from A to match the standard 88-key piano
    key_names = ['A', 'A#', 'B', 'C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#']
    for i in range(88):
        octave = (i + 9) // 12  # Correct octave numbering
        name = key_names[i % 12] + str(octave)
        freq = 27.5 * 2 ** (i / 12)  # A0 = 27.5 Hz, standard formula
        notes[name] = round(freq, 2)
    return notes


class Piano:
    sample_rate = 44100
    piano_notes = generate_piano_notes()

    @classmethod
    def piano_note(cls, frequency, duration):
        t = np.linspace(0, duration, int(cls.sample_rate * duration), endpoint=False)

        # Piano-like waveform with harmonics
        wave_data = (
            np.sin(2 * np.pi * frequency * t)
            + 0.5 * np.sin(2 * np.pi * frequency * 2 * t)
            + 0.25 * np.sin(2 * np.pi * frequency * 3 * t)
        )

        # Normalize
        wave_data /= np.max(np.abs(wave_data))

        # Piano envelope (fast attack, decay)
        envelope = np.exp(-3 * t)
        return wave_data * envelope

    @classmethod
    def generate_song(cls, melody):
        song = np.array([], dtype=np.float32)

        for note_name, duration in melody:
            freq = cls.piano_notes[note_name]
            note_wave = cls.piano_note(freq, duration)
            song = np.concatenate((song, note_wave))

        return cls._to_wav_bytes(song)

    @classmethod
    def _to_wav_bytes(cls, audio: np.ndarray) -> bytes:
        audio_int16 = np.int16(audio * 32767)

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(cls.sample_rate)
            wf.writeframes(audio_int16.tobytes())

        return buffer.getvalue()
