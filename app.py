"""SIAKAD Cyber Audit Monitor: backend FastAPI.

Jalankan:  uvicorn app:app --reload   lalu buka http://localhost:8000
"""
import csv, io, time
from collections import Counter, OrderedDict
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

import model

app = FastAPI(title='SIAKAD Cyber Audit Monitor API', version='1.0',
              description='Deteksi anomali trafik SIAKAD dengan Isolation Forest untuk pemantauan audit TI (COBIT 2019 DSS05).')
STATIC = Path(__file__).parent / 'static'

# Log insiden disimpan di memori per sesi browser, sehingga tiap pengunjung punya data sendiri.
MAKS_SESI, MAKS_LOG = 200, 5000
SESI: 'OrderedDict[str, list]' = OrderedDict()
KOLOM = ['Waktu', 'IP Sumber', 'Asal', 'Req/Menit', 'Gagal Login', 'Volume (MB)',
         'IP Lokal', 'Skor Risiko', 'Jenis', 'Tingkat']


def log_sesi(sesi: str) -> list:
    if sesi not in SESI:
        SESI[sesi] = []
        while len(SESI) > MAKS_SESI:
            SESI.popitem(last=False)
    SESI.move_to_end(sesi)
    return SESI[sesi]


class Trafik(BaseModel):
    sesi: str = Field(..., min_length=4, max_length=64)
    waktu: str = Field(..., max_length=20)
    ip: str = Field(..., max_length=45)
    asal: str = Field('', max_length=40)
    req: int = Field(..., ge=0, le=100000)
    gagal: int = Field(..., ge=0, le=10000)
    vol: float = Field(..., ge=0, le=1e6)
    lokal: int = Field(..., ge=0, le=1)


@app.get('/', include_in_schema=False)
def halaman():
    return FileResponse(STATIC / 'index.html')


@app.get('/api/info', tags=['Model'], summary='Informasi model deteksi')
def info():
    return {'model': 'Isolation Forest (scikit-learn)', 'fitur': model.FITUR,
            'data_latih': model.N_LATIH, 'contamination': 0.01, 'n_estimators': 200}


@app.post('/api/nilai', tags=['Deteksi'], summary='Menilai satu catatan trafik')
def nilai(t: Trafik):
    t0 = time.perf_counter()
    h = model.nilai(t.req, t.gagal, t.vol, t.lokal)
    h['ms_server'] = round((time.perf_counter() - t0) * 1000, 2)
    if h['anomali']:
        log = log_sesi(t.sesi)
        log.append([t.waktu, t.ip, t.asal, t.req, t.gagal, t.vol, 'Ya' if t.lokal else 'VPN/Luar',
                    h['skor'], h['jenis'], h['tingkat']])
        del log[:-MAKS_LOG]
    return h


@app.get('/api/ringkasan', tags=['Audit'], summary='Rekap insiden per jenis dan tingkat')
def ringkasan(sesi: str = Query(..., min_length=4, max_length=64)):
    log = SESI.get(sesi, [])
    return {'insiden': len(log),
            'ip_unik': len({r[1] for r in log}),
            'per_jenis': Counter(r[8] for r in log),
            'per_tingkat': Counter(r[9] for r in log),
            'rata_skor': round(sum(r[7] for r in log) / len(log), 1) if log else 0}


@app.get('/api/log.csv', tags=['Audit'], summary='Unduh log insiden (CSV)')
def unduh_log(sesi: str = Query(..., min_length=4, max_length=64)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(KOLOM)
    w.writerows(SESI.get(sesi, []))
    return StreamingResponse(iter(['\ufeff' + buf.getvalue()]), media_type='text/csv',
                             headers={'Content-Disposition': 'attachment; filename="log_insiden_siakad.csv"'})


@app.post('/api/reset', tags=['Audit'], summary='Menghapus log insiden satu sesi')
def reset(sesi: str = Query(..., min_length=4, max_length=64)):
    SESI.pop(sesi, None)
    return {'ok': True}
