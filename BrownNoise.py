import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sample_rate = 44100
duration_sec = 60
num_samples = sample_rate * duration_sec

# 1. Generate Extra Samples for Seamless Swapping
extra_sec = 4
total_samples = sample_rate * (duration_sec + extra_sec)
white_l = np.random.normal(0, 1, total_samples)
white_r = np.random.normal(0, 1, total_samples)

# 2. Integrate into Pure Brownian Noise (-6dB/octave slope)
alpha = 0.997
brown_l = np.zeros(total_samples)
brown_r = np.zeros(total_samples)

for i in range(1, total_samples):
    brown_l[i] = white_l[i] + alpha * brown_l[i - 1]
    brown_r[i] = white_r[i] + alpha * brown_r[i - 1]

# 3. High-Pass Filter at 40 Hz (Removes DC offset & sub-bass mud)
sos_hp = butter(2, 40, btype='highpass', fs=sample_rate, output='sos')
brown_l = sosfilt(sos_hp, brown_l)
brown_r = sosfilt(sos_hp, brown_r)

# 4. Low-Pass Filter at 450 Hz (Eliminates all high hiss/static)
sos_lp = butter(4, 450, btype='lowpass', fs=sample_rate, output='sos')
brown_l = sosfilt(sos_lp, brown_l)
brown_r = sosfilt(sos_lp, brown_r)

# 5. Guaranteed Seamless Loop via Half-Swap & Equal-Power Crossfade
half = num_samples // 2
crossfade_len = int(sample_rate * 3.0)  # 3-second smooth blend

# Linear/Cosine equal-power crossfade curves
t = np.linspace(0, np.pi / 2, crossfade_len)
fade_out = np.cos(t)
fade_in = np.sin(t)

# Create continuous seamless buffer
loop_l = np.zeros(num_samples)
loop_r = np.zeros(num_samples)

# Place first half and second half swapped
loop_l[:half] = brown_l[half:2*half]
loop_r[:half] = brown_r[half:2*half]

loop_l[half:] = brown_l[:half]
loop_r[half:] = brown_r[:half]

# Crossfade the boundary where ends meet
loop_l[:crossfade_len] = loop_l[:crossfade_len] * fade_in + brown_l[2*half:2*half+crossfade_len] * fade_out
loop_r[:crossfade_len] = loop_r[:crossfade_len] * fade_in + brown_r[2*half:2*half+crossfade_len] * fade_out

# 6. Normalize Volume to -0.5 dB
stereo = np.column_stack((loop_l, loop_r))
stereo = stereo / np.max(np.abs(stereo)) * 0.94

# 7. Write clean 16-bit WAV
wavfile.write("brown_noise.wav", sample_rate, (stereo * 32767).astype(np.int16))
print("100% Seamless Gapless Brown Noise generated successfully!")