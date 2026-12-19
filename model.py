"""Model deteksi anomali trafik SIAKAD berbasis Isolation Forest."""
import numpy as np
from sklearn.ensemble import IsolationForest

FITUR = ['req_menit', 'gagal_login', 'volume_mb', 'ip_lokal']
N_LATIH = 3000


def _data_normal(n=N_LATIH, seed=7):
    """Trafik normal mahasiswa: 10% memakai VPN, gagal login jarang terjadi."""
    rng = np.random.default_rng(seed)
    return np.column_stack([
        np.clip(rng.normal(20, 8, n), 3, 45).round(),
        rng.poisson(0.08, n),
        rng.uniform(0.5, 8, n).round(2),
        (rng.random(n) < 0.9).astype(int),
    ])


model = IsolationForest(n_estimators=200, contamination=0.01, random_state=42).fit(_data_normal())


def jenis_serangan(req, gagal, vol):
    if gagal >= 5:
        return 'Brute Force Login'
    if vol >= 40:
        return 'Eksfiltrasi Data'
    if req >= 100:
        return 'DDoS / Flooding'
    return 'Anomali Lain'


def tingkat(skor):
    return 'Kritis' if skor >= 85 else 'Tinggi' if skor >= 70 else 'Sedang'


def nilai(req, gagal, vol, lokal):
    """Menilai satu catatan trafik. Skor risiko 0-100, makin besar makin berbahaya."""
    x = np.array([[req, gagal, vol, lokal]], dtype=float)
    d = model.decision_function(x)[0]
    skor = int(np.clip(round(50 - d * 450), 0, 100))
    anomali = bool(model.predict(x)[0] == -1)
    return {
        'skor': skor,
        'anomali': anomali,
        'jenis': jenis_serangan(req, gagal, vol) if anomali else 'Normal',
        'tingkat': tingkat(skor) if anomali else 'Aman',
    }
