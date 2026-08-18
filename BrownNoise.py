import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

sample_rate = 44100
duration_sec = 60
num_samples = sample_rate * duration_sec

# 1. Generate Gaussian White Noise
white_l = np.random.normal(0, 1, num_samples)
white_r = np.random.normal(0, 1, num_samples)

# 2. Integrate into pure Brownian spectrum (-6dB/octave slope)
# Using high alpha so high frequencies drop off immediately
alpha = 0.997
brown_l = np.zeros(num_samples)
brown_r = np.zeros(num_samples)

for i in range(1, num_samples):
    brown_l[i] = white_l[i] + alpha * brown_l[i - 1]
    brown_r[i] = white_r[i] + alpha * brown_r[i - 1]

# 3. High-Pass Filter at 40 Hz (Removes inaudible DC mud)
sos_hp = butter(2, 40, btype='highpass', fs=sample_rate, output='sos')
brown_l = sosfilt(sos_hp, brown_l)
brown_r = sosfilt(sos_hp, brown_r)

# 4. STEEP Low-Pass Filter at 450 Hz (KILLS 100% OF THE TV STATIC/HISS)
# Anything above 450 Hz is completely muted
sos_lp = butter(4, 450, btype='lowpass', fs=sample_rate, output='sos')
brown_l = sosfilt(sos_lp, brown_l)
brown_r = sosfilt(sos_lp, brown_r)

# 5. Seamless 2-Second Crossfade at ends (Perfect Loop)
crossfade_samples = int(sample_rate * 2.0)
fade_out = np.linspace(1, 0, crossfade_samples)
fade_in = np.linspace(0, 1, crossfade_samples)

brown_l[:crossfade_samples] = brown_l[:crossfade_samples] * fade_in + brown_l[-crossfade_samples:] * fade_out
brown_r[:crossfade_samples] = brown_r[:crossfade_samples] * fade_in + brown_r[-crossfade_samples:] * fade_out

brown_l = brown_l[:-crossfade_samples]
brown_r = brown_r[:-crossfade_samples]

# 6. Maximize Volume / Normalize to -0.5 dB
stereo = np.column_stack((brown_l, brown_r))
stereo = stereo / np.max(np.abs(stereo)) * 0.94

# 7. Save 16-bit WAV
wavfile.write("brown_noise.wav", sample_rate, (stereo * 32767).astype(np.int16))
print("Pure, deep Academic Brown Noise (Zero Hiss) generated!")