"""OmniVoice M11. Reduce steady noise and rebalance speech without changing pitch."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, uniform_filter1d
from scipy.signal import stft, istft, butter, sosfilt

def studio(samples, rate):
    x = np.asarray(samples, dtype=np.float64).reshape(-1)
    if rate < 22050 or x.size < rate // 10 or not np.isfinite(x).all():
        raise ValueError("Invalid studio voice segment")
    x = sosfilt(butter(2, 48, 'highpass', fs=rate, output='sos'), x)
    n = 4 * round(.008*rate)
    f, _, z = stft(x, rate, nperseg=n, noverlap=3*n//4)
    power = abs(z)**2
    frame = power.sum(0)
    peak = max(1e-14, np.percentile(frame, 95))
    db = 10 * np.log10(np.maximum(1e-15, frame / peak))
    # Padded zeros are not samples of the noise floor. Use only the quiet
    # audible frames and limit how far a breath can raise the noise estimate.
    quiet = (db > -49) & (db < -22)
    local = gaussian_filter(power/peak, (1.4, .85))
    floor = np.interp(f, [0,180,600,1250,2500,4000,6200,10000,12000],
                         [-58,-60,-59,-55,-57,-64,-69,-71,-78])
    if np.count_nonzero(quiet) >= 5:
        bg = np.median(local[:, quiet],axis=1)
        bg_db = gaussian_filter1d(10*np.log10(np.maximum(bg,1e-15)), 3)
        floor = np.minimum(floor+3, bg_db)
    else:
        floor -= 4
    # Soft spectral attenuation, smoothed in time and frequency. Preserve
    # brief consonants and the low harmonics of the original male voice.
    snr = 10*np.log10(np.maximum(local,1e-15)) - floor[:,None]
    attenuation = np.interp(snr, [-12,0,4,10,17,24],[18,16,12,5,1.4,0])
    attenuation *= np.interp(f,[0,300,750,1500,4300,10500],[.27,.37,.72,1,1.10,1.12])[:,None]
    attenuation = gaussian_filter(attenuation,(1.65,.9))
    # Tilt away from the boxy midrange. Keep treble extension.
    centres = [0,75,125,180,260,360,530,800,1250,1600,2100,3000,3850,5200,7100,9800,12000]
    # Some generations are already full and clean. Estimate the tilt from
    # speech energy instead of imposing a second fixed bass or presence boost.
    body = power[(f>=78)&(f<350)].sum()
    upper = power[(f>=2200)&(f<4200)].sum()
    tilt = 10*np.log10((upper+1e-14)/(body+1e-14))
    amount = np.clip((tilt+13)/11, 0, 1)
    base = np.array([0, .7, 1.25, 1, .45, .15, -.3, -.65, -.55, -.3, 0, -.35, -.15, .3, .6, .9, 0])
    full = np.array([3, 4.8, 6.1, 5.1, 3.6, 1.3, -.55, -1.3, -2, -1, -1.3, -3.1, -3.2, -2, -1.1, -.25, -.8])
    levels = base + amount*(full-base)
    # A quiet take needs only a light touch. Protect sibilants and breath.
    noise = np.median(floor[(f>=4500)&(f<8500)])
    attenuation *= np.clip(.52 + (noise+78)*.055, .46, 1)
    eq = np.interp(f,centres,levels)
    treble = power[f>=5100].sum(0)
    loud_s = 10*np.log10(np.maximum(1e-14,treble/peak))
    deess = gaussian_filter1d(np.clip((loud_s+15)*.57,0,5),1.3)
    s_band = np.interp(f,[2800,5400,12000],[0,1,.75])
    shape = eq[:,None]-attenuation-s_band[:,None]*deess
    _, y = istft(z * 10**(shape/20), rate, nperseg=n, noverlap=3*n//4)
    y = y[:len(x)]
    env = np.sqrt(np.maximum(1e-14,uniform_filter1d(y*y, round(.036*rate))))
    top = max(1e-7, np.percentile(env,95))
    level = env/top
    quiet_gain = .15 + .85*np.clip((level-.005)/.038,0,1)
    gain = quiet_gain*np.maximum(1,level/.62)**(-.22)
    return y * uniform_filter1d(gain, round(.022*rate))
