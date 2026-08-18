import numpy as np
from scipy.io import wavfile

sample_rate = 44100
duration_sec = 180  # 3-minute master
num_samples = sample_rate * duration_sec

# Ensure even number of samples for symmetric FFT
if num_samples % 2 != 0:
    num_samples += 1

# 1. Frequency bins setup
freqs = np.fft.rfftfreq(num_samples, d=1.0 / sample_rate)

# 2. Amplitude response: Brownian (1/f) with steep low-pass at 400Hz and high-pass at 40Hz
amplitude = np.zeros_like(freqs)

# Active band: 40 Hz to 400 Hz
valid_idx = (freqs >= 40) & (freqs <= 400)
amplitude[valid_idx] = 1.0 / (freqs[valid_idx] ** 1.0)

# Smooth cosine roll-off at boundaries to prevent edge artifacts
hp_rolloff = (freqs >= 20) & (freqs < 40)
amplitude[hp_rolloff] = (0.5 - 0.5 * np.cos(np.pi * (freqs[hp_rolloff] - 20) / 20.0)) / (40.0 ** 1.0)

lp_rolloff = (freqs > 400) & (freqs <= 460)
amplitude[lp_rolloff] = (0.5 + 0.5 * np.cos(np.pi * (freqs[lp_rolloff] - 400) / 60.0)) / (freqs[lp_rolloff] ** 1.0)

# 3. Generate independent random phases for Left and Right channels
phases_l = np.random.uniform(0, 2 * np.pi, len(freqs))
phases_r = np.random.uniform(0, 2 * np.pi, len(freqs))

# Keep DC and Nyquist real
phases_l[0] = phases_r[0] = 0
phases_l[-1] = phases_r[-1] = 0

# 4. Construct Complex Spectrum
spec_l = amplitude * np.exp(1j * phases_l)
spec_r = amplitude * np.exp(1j * phases_r)

# 5. Inverse FFT (Inherently periodic -> zero seam at loop boundary)
audio_l = np.fft.irfft(spec_l, n=num_samples)
audio_r = np.fft.irfft(spec_r, n=num_samples)

# 6. Normalize peak amplitude to -0.5 dB
stereo = np.column_stack((audio_l, audio_r))
stereo = stereo / np.max(np.abs(stereo)) * 0.94

# 7. Save 16-bit WAV
wavfile.write("brown_noise.wav", sample_rate, (stereo * 32767).astype(np.int16))
print("Periodic FFT Brown Noise generated — 100% gapless.")