import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sample_rate = 44100
duration_sec = 180  # 3-minute master
num_samples = sample_rate * duration_sec

if num_samples % 2 != 0:
    num_samples += 1

# 1. Frequency domain setup for periodic seamless loop
freqs = np.fft.rfftfreq(num_samples, d=1.0 / sample_rate)

# 2. Pink noise spectral shape (1/f^0.5) for natural air texture
amplitude = np.zeros_like(freqs)
valid_idx = (freqs >= 35) & (freqs <= 320)
amplitude[valid_idx] = 1.0 / (freqs[valid_idx] ** 0.5)

# Smooth cosine roll-offs to protect quiet ears
hp_roll = (freqs >= 20) & (freqs < 35)
amplitude[hp_roll] = (0.5 - 0.5 * np.cos(np.pi * (freqs[hp_roll] - 20) / 15.0)) / (35.0 ** 0.5)

lp_roll = (freqs > 320) & (freqs <= 380)
amplitude[lp_roll] = (0.5 + 0.5 * np.cos(np.pi * (freqs[lp_roll] - 320) / 60.0)) / (freqs[lp_roll] ** 0.5)

# 3. Independent phases for wide stereo atmosphere
phases_l = np.random.uniform(0, 2 * np.pi, len(freqs))
phases_r = np.random.uniform(0, 2 * np.pi, len(freqs))
phases_l[0] = phases_r[0] = 0
phases_l[-1] = phases_r[-1] = 0

spec_l = amplitude * np.exp(1j * phases_l)
spec_r = amplitude * np.exp(1j * phases_r)

base_l = np.fft.irfft(spec_l, n=num_samples)
base_r = np.fft.irfft(spec_r, n=num_samples)

# 4. Organic wind swell modulation (slow, rolling gusts)
t = np.linspace(0, 2 * np.pi, num_samples, endpoint=False)
# Periodic integer harmonics ensure zero seam across 3 minutes
swell_1 = 0.5 + 0.35 * np.sin(5 * t)       # 5 gentle waves across 3 mins
swell_2 = 0.15 * np.cos(11 * t + 0.8)     # subtle secondary movement
envelope_l = np.clip(swell_1 + swell_2, 0.2, 1.0)
envelope_r = np.roll(envelope_l, int(sample_rate * 3.0))  # spatial stereo drift

wind_l = base_l * envelope_l
wind_r = base_r * envelope_r

# 5. Normalize to gentle ambient level (-3 dB)
stereo = np.column_stack((wind_l, wind_r))
stereo = stereo / np.max(np.abs(stereo)) * 0.70

# 6. Save 16-bit WAV master
wavfile.write("evening_wind.wav", sample_rate, (stereo * 32767).astype(np.int16))
print("Warm evening wind master (evening_wind.wav) generated successfully!")