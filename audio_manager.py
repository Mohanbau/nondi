"""
NONDI: Digitizing Traditional Tamil Hopscotch Through Grid-Based Game Development
Audio Narration & Sound Effects Module (audio_manager.py)
Synthesizes offline WAV sound effects and supports external ElevenLabs Tamil voice clips.
"""

import math
import os
import struct
import wave
import pygame
from config import AUDIO_DIR, AUDIO_CONFIG

SAMPLE_RATE = 22050

def generate_sine_wave(freq, duration, volume=0.5, fade_out=True):
    """Generates 16-bit PCM samples for a sine wave with optional envelope."""
    n_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        val = math.sin(2 * math.pi * freq * t)
        if fade_out:
            envelope = 1.0 - (i / n_samples)
        else:
            envelope = 1.0
        val = int(val * volume * 32767 * envelope)
        samples.append(val)
    return samples

def write_wav_file(filepath, samples):
    """Writes raw samples to a 16-bit mono WAV file."""
    with wave.open(str(filepath), 'wb') as wav_file:
        wav_file.setnchannels(1)      # Mono
        wav_file.setsampwidth(2)      # 2 bytes = 16 bit
        wav_file.setframerate(SAMPLE_RATE)
        data = struct.pack(f'<{len(samples)}h', *samples)
        wav_file.writeframes(data)


def create_procedural_sound_effects():
    """Generates all offline sound effect assets if not already provided."""
    # 1. Hop Sound (Earthen foot thud)
    hop_path = AUDIO_DIR / "hop.wav"
    if not hop_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.12)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            freq = 150 - (i / n_samples) * 90 # Pitch drop from 150Hz to 60Hz
            env = math.exp(-18 * t)
            val = int(math.sin(2 * math.pi * freq * t) * 0.45 * 32767 * env)
            samples.append(val)
        write_wav_file(hop_path, samples)

    # 2. Whoosh Sound (Stone toss)
    whoosh_path = AUDIO_DIR / "whoosh.wav"
    if not whoosh_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.28)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            # Frequency swells and falls
            freq = 280 + math.sin(math.pi * (i / n_samples)) * 400
            env = math.sin(math.pi * (i / n_samples))
            val = int(math.sin(2 * math.pi * freq * t) * 0.35 * 32767 * env)
            samples.append(val)
        write_wav_file(whoosh_path, samples)

    # 3. Stone Landing Tap (Kattakoi stone clack)
    land_path = AUDIO_DIR / "stone_land.wav"
    if not land_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.15)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            # Dual click resonance
            val1 = math.sin(2 * math.pi * 580 * t)
            val2 = math.sin(2 * math.pi * 840 * t)
            env = math.exp(-25 * t)
            combined = int(((val1 + val2) / 2.0) * 0.5 * 32767 * env)
            samples.append(combined)
        write_wav_file(land_path, samples)

    # 4. Temple Bell Chime (Safe Haven / Malai reach)
    bell_path = AUDIO_DIR / "bell.wav"
    if not bell_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.8)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            # Rich bronze harmonics: 660Hz (fundamental), 1320Hz, 1980Hz
            h1 = math.sin(2 * math.pi * 659.25 * t)
            h2 = 0.5 * math.sin(2 * math.pi * 1318.5 * t)
            h3 = 0.25 * math.sin(2 * math.pi * 1975.5 * t)
            env = math.exp(-4.5 * t)
            val = int(((h1 + h2 + h3) / 1.75) * 0.45 * 32767 * env)
            samples.append(val)
        write_wav_file(bell_path, samples)

    # 5. Foul Buzzer (Line touch / out of bounds)
    foul_path = AUDIO_DIR / "foul.wav"
    if not foul_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.4)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            # Dissonant tritone buzz (185Hz and 260Hz)
            v1 = 1.0 if math.sin(2 * math.pi * 185 * t) > 0 else -1.0 # Square wave
            v2 = math.sin(2 * math.pi * 260 * t)
            env = math.exp(-6 * t)
            val = int(((v1 * 0.4 + v2 * 0.6) / 2.0) * 0.4 * 32767 * env)
            samples.append(val)
        write_wav_file(foul_path, samples)

    # 6. Stone Pickup Chime
    pickup_path = AUDIO_DIR / "pickup.wav"
    if not pickup_path.exists():
        samples = []
        n_samples = int(SAMPLE_RATE * 0.22)
        for i in range(n_samples):
            t = i / SAMPLE_RATE
            freq = 440 + (i / n_samples) * 440 # Rising arpeggio
            env = math.exp(-12 * t)
            val = int(math.sin(2 * math.pi * freq * t) * 0.4 * 32767 * env)
            samples.append(val)
        write_wav_file(pickup_path, samples)

    # 7. Victory Fanfare (Carnatic Mohanam pentatonic cadence)
    victory_path = AUDIO_DIR / "victory.wav"
    if not victory_path.exists():
        # Mohanam notes: Sa (523Hz), Ri (587Hz), Ga (659Hz), Pa (784Hz), Dha (880Hz), Sa' (1046Hz)
        notes = [523.25, 659.25, 783.99, 1046.50]
        samples = []
        note_dur = 0.16
        for note_f in notes:
            n_sub = int(SAMPLE_RATE * note_dur)
            for j in range(n_sub):
                t = j / SAMPLE_RATE
                val = int(math.sin(2 * math.pi * note_f * t) * 0.4 * 32767 * (1.0 - j / n_sub))
                samples.append(val)
        write_wav_file(victory_path, samples)


class AudioManager:
    """Manages audio playback, volume controls, and Tamil narration clips."""
    def __init__(self):
        self.enabled = AUDIO_CONFIG["sound_enabled"]
        self.volume = AUDIO_CONFIG["sfx_volume"]
        self.sounds = {}

        # Initialize pygame mixer safely
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
        except Exception as e:
            print(f"[AudioManager] Audio init warning: {e}")

        # Ensure synthesized sounds exist
        try:
            create_procedural_sound_effects()
            self.load_sounds()
        except Exception as e:
            print(f"[AudioManager] Could not load sound files: {e}")

    def load_sounds(self):
        """Loads WAV sound effects into pygame mixer Sound objects."""
        sound_names = ["hop", "whoosh", "stone_land", "bell", "foul", "pickup", "victory"]
        for name in sound_names:
            path = AUDIO_DIR / f"{name}.wav"
            if path.exists():
                try:
                    snd = pygame.mixer.Sound(str(path))
                    snd.set_volume(self.volume)
                    self.sounds[name] = snd
                except Exception as e:
                    print(f"[AudioManager] Error loading {path}: {e}")

    def play(self, sound_name):
        """Plays the designated sound effect if audio is enabled."""
        if not self.enabled:
            return
        snd = self.sounds.get(sound_name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass

    def toggle_mute(self):
        """Toggles sound on or off."""
        self.enabled = not self.enabled
        return self.enabled

    def set_volume(self, vol):
        """Updates sound effect volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, vol))
        for snd in self.sounds.values():
            snd.set_volume(self.volume)
