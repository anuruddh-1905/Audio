import numpy as np
from scipy.io import wavfile

sample_rate = 44100
transition_sec = 30  # 30-second preview of the 80% to 100% curve
num_samples = sample_rate * transition_sec

# 1. Load generated masters
_, brown_data = wavfile.read("brown_noise.wav")
_, wind_data = wavfile.read("evening_wind.wav")

brown_slice = brown_data[:num_samples].astype(np.float32) / 32767.0
wind_slice = wind_data[:num_samples].astype(np.float32) / 32767.0

t = np.linspace(0, 1, num_samples)

# 2. Smooth crossfade curves (Cosine / Equal-power)
# Brown noise fades out from 100% to 0%
brown_fade = np.cos(t * np.pi / 2)
# Evening wind fades in to 60%, then gently rolls off towards silence
wind_fade = np.sin(t * np.pi) * 0.65

mixed = (brown_slice * brown_fade[:, np.newaxis]) + (wind_slice * wind_fade[:, np.newaxis])
mixed = mixed / np.max(np.abs(mixed)) * 0.90

wavfile.write("transition_preview.wav", sample_rate, (mixed * 32767).astype(np.int16))
print("transition_preview.wav created! Play it to hear the full 30s sunset decompression.")