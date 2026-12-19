<div align="center">

# 🛡️ SIAKAD Cyber Audit Monitor

**Dashboard pemantauan serangan siber real-time untuk Manajer Audit TI**
Deteksi anomali dengan *machine learning* (Isolation Forest) dan pemetaan kontrol **COBIT 2019 DSS05**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6-F7931E?logo=scikitlearn&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4.4-FF6384?logo=chartdotjs&logoColor=white)
![COBIT 2019](https://img.shields.io/badge/COBIT%202019-DSS05-0B5394)

### 🌐 [Coba langsung: siakad.pupuri.com](https://siakad.pupuri.com) · [Dokumentasi API](https://siakad.pupuri.com/docs)

![Tampilan dashboard](docs/tampilan-dashboard.png)

</div>

## Tentang Proyek

Sistem akademik (SIAKAD) menyimpan data penting mahasiswa seperti nilai, biodata, dan keuangan, sehingga sering menjadi sasaran serangan. Proyek ini mensimulasikan pusat pemantauan keamanan (*Security Operations Center*) sederhana dari sudut pandang **Manajer Audit TI**: bukan hanya melihat apakah ada serangan, tetapi juga menilai apakah kontrol keamanan berjalan efektif dan menyusun temuan audit.

Setiap detik, dashboard membuat satu catatan trafik simulasi dan mengirimnya ke backend Python. Model **Isolation Forest** menilai catatan itu, lalu hasilnya ditampilkan sebagai skor risiko, jenis serangan, tingkat keparahan, dan tindakan respons.

## Fitur

| Fitur | Keterangan |
|---|---|
| 🤖 **Deteksi anomali ML** | Isolation Forest (scikit-learn) dilatih dengan 3.000 trafik normal dan menilai setiap event lewat API |
| 🎯 **Klasifikasi serangan** | DDoS / Flooding, Brute Force Login, Eksfiltrasi Data, dengan skor risiko 0–100 |
| 🚦 **Tingkat keparahan** | Sedang, Tinggi, Kritis, beserta tindakan otomatis (rate limit, blokir IP, kunci akun) |
| 📈 **Visualisasi real-time** | Grafik trafik dengan penanda anomali, gauge Security Score, komposisi serangan, Top IP penyerang |
| 🚨 **Live Threat Feed** | Tabel insiden terbaru lengkap dengan IP sumber, asal, skor, dan tindakan |
| 📋 **Pemetaan COBIT 2019** | Status kontrol DSS05.01, .02, .04, .06, dan .07 berubah otomatis sesuai insiden |
| 🧾 **Ringkasan audit** | Kondisi, ancaman dominan, respons kontrol, dan rekomendasi tersusun otomatis |
| ⬇️ **Ekspor log** | Unduh log insiden dalam format CSV sebagai bahan kertas kerja audit |
| 🎛️ **Skenario simulasi** | Normal, Campuran, DDoS, Brute Force, Eksfiltrasi, dengan pengatur kecepatan |

## Arsitektur

```mermaid
flowchart LR
    subgraph FE["Frontend · static/index.html"]
        A[Generator trafik simulasi] --> B[Kirim event]
        D[Grafik, threat feed,<br/>status COBIT, ringkasan audit]
    end
    subgraph BE["Backend · FastAPI"]
        M[(Isolation Forest<br/>scikit-learn)]
        L[(Log insiden<br/>per sesi)]
    end
    B -- "POST /api/nilai" --> M
    M -- "skor, anomali, jenis, tingkat" --> D
    M --> L
```

Jika backend tidak dapat dihubungi, dashboard otomatis beralih ke **mode mandiri** (aturan ambang JavaScript) sehingga tetap bisa didemokan.

## Cara Kerja Model

Isolation Forest mendeteksi anomali dengan cara mengisolasi data: data yang menyimpang dari pola normal lebih cepat terpisah dalam pohon acak, sehingga mendapat skor anomali tinggi. Model hanya dilatih dengan trafik **normal**, jadi tidak perlu contoh serangan berlabel.

| Fitur | Pola normal | Indikasi serangan |
|---|---|---|
| `req_menit` | ± 20 request/menit | DDoS: 200–320 |
| `gagal_login` | hampir selalu 0 | Brute force: 6–14 |
| `volume_mb` | 0,5–8 MB | Eksfiltrasi: 80–230 MB |
| `ip_lokal` | 90% dari jaringan kampus | Serangan dari luar/VPN |

Hasil pengujian dengan 300 sampel per kategori:

| Kategori | Terdeteksi sebagai anomali |
|---|---|
| Trafik normal | 0,7% (*false positive*) |
| DDoS / Flooding | 100% |
| Brute Force Login | 100% |
| Eksfiltrasi Data | 100% |

## Pemetaan Kontrol COBIT 2019

| Praktik | Indikator yang dipantau |
|---|---|
| **DSS05.01** Protect against malicious software | Lalu lintas berbahaya / flooding |
| **DSS05.02** Manage network and connectivity security | Akses dari IP luar atau VPN |
| **DSS05.04** Manage user identity and logical access | Percobaan gagal login berulang |
| **DSS05.06** Manage sensitive documents and output devices | Volume unduhan data tidak wajar |
| **DSS05.07** Manage vulnerabilities and monitor the infrastructure | Seluruh insiden keamanan |

Status setiap kontrol: **Efektif** (tidak ada insiden), **Perlu perhatian** (ada insiden), atau **Kritis** (ada insiden tingkat kritis).

## API

Dokumentasi interaktif tersedia di `/docs` (Swagger UI).

| Metode | Endpoint | Fungsi |
|---|---|---|
| `GET` | `/api/info` | Informasi model deteksi |
| `POST` | `/api/nilai` | Menilai satu catatan trafik |
| `GET` | `/api/ringkasan?sesi=` | Rekap insiden per jenis dan tingkat |
| `GET` | `/api/log.csv?sesi=` | Unduh log insiden (CSV) |
| `POST` | `/api/reset?sesi=` | Menghapus log insiden satu sesi |

Contoh permintaan:

```bash
curl -X POST http://localhost:8000/api/nilai \
  -H "Content-Type: application/json" \
  -d '{"sesi":"demo1234","waktu":"10:02","ip":"198.51.100.9","req":30,"gagal":11,"vol":1.0,"lokal":0}'
```

```json
{"skor": 86, "anomali": true, "jenis": "Brute Force Login", "tingkat": "Kritis", "ms_server": 11.75}
```

<details>
<summary>Tampilan dokumentasi API</summary>

![Dokumentasi API](docs/dokumentasi-api.png)

</details>

## Menjalankan di Komputer Sendiri

Prasyarat: Python 3.9 atau lebih baru.

```bash
git clone https://github.com/jihan-lab/siakad-cyber-audit-monitor.git
cd siakad-cyber-audit-monitor
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt      # Windows: .venv\Scripts\pip install -r requirements.txt
.venv/bin/uvicorn app:app --reload             # Windows: .venv\Scripts\uvicorn app:app --reload
```

Buka **http://localhost:8000**, pilih skenario, lalu tekan **Mulai Pemantauan**.

Pengguna macOS cukup klik dua kali `jalankan.command`.

## Deploy ke Server

Versi live berjalan di **https://siakad.pupuri.com** sebagai kontainer Docker di belakang reverse proxy Traefik dengan sertifikat HTTPS Let's Encrypt.

```bash
.venv/bin/uvicorn app:app --host 0.0.0.0 --port 8000
```

Untuk produksi, jalankan sebagai layanan `systemd` di belakang reverse proxy seperti Nginx. Berkas `render.yaml` juga tersedia untuk deploy ke [Render](https://render.com).

## Struktur Proyek

```
siakad-cyber-audit-monitor/
├── app.py              # Backend FastAPI: endpoint API dan log insiden
├── model.py            # Pelatihan dan penilaian Isolation Forest
├── static/
│   └── index.html      # Frontend dashboard (HTML, CSS, JavaScript, Chart.js)
├── docs/               # Gambar untuk README
├── requirements.txt
├── jalankan.command    # Peluncur sekali klik untuk macOS
└── render.yaml         # Konfigurasi deploy Render
```

## Catatan

- Seluruh trafik adalah **data simulasi** untuk tujuan pembelajaran, bukan data SIAKAD sungguhan.
- Alamat IP memakai rentang dokumentasi [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737) (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).
- Log insiden disimpan di memori server dan terhapus saat server dimulai ulang.

---

<div align="center">
Dibuat oleh <a href="https://github.com/jihan-lab">jihan-lab</a> · Proyek mata kuliah Audit dan Tata Kelola Teknologi Informasi
</div>
