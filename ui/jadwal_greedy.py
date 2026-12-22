"""Penyusunan jadwal kuliah mingguan dengan algoritma greedy.

Aturan:
1. Kuliah diurutkan berdasarkan jam selesai paling awal (Earliest Finish Time).
2. Tahap 1: setiap kuliah ditempatkan di hari yang diminta, jika hari itu masuk
   rentang kuliah, jamnya tidak bentrok, dan batas SKS belum terlampaui.
3. Tahap 2: yang belum mendapat tempat dipindah ke hari pertama dalam rentang
   yang memenuhi syarat, pada jam yang sama.
4. Jika tidak ada hari yang cukup, kuliah ditolak.
Ruangan dianggap tidak terbatas, jadi tidak pernah menjadi penyebab bentrok.
"""
from core.models import Activity

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BAWAAN = {"hari_awal": "Senin", "hari_akhir": "Jumat", "maks_sks": 12}


def pengaturan(data):
    """Pengaturan tersimpan, dilengkapi nilai bawaan."""
    atur = {**BAWAAN, **(data.get("pengaturan") or {})}
    if (atur["hari_awal"] not in HARI or atur["hari_akhir"] not in HARI
            or HARI.index(atur["hari_awal"]) > HARI.index(atur["hari_akhir"])):
        atur["hari_awal"], atur["hari_akhir"] = "Senin", "Jumat"
    atur["maks_sks"] = int(atur["maks_sks"])
    return atur


def hari_kuliah(data):
    atur = pengaturan(data)
    return HARI[HARI.index(atur["hari_awal"]):HARI.index(atur["hari_akhir"]) + 1]


def _menit(teks):
    jam, menit = teks.split(":")
    return int(jam) * 60 + int(menit)


def _bentrok(a, b):
    """Selesai tepat saat kuliah lain mulai tidak dianggap bentrok."""
    return (_menit(a["mulai"]) < _menit(b["selesai"])
            and _menit(b["mulai"]) < _menit(a["selesai"]))


def susun(data):
    """
    Mengembalikan daftar penempatan, satu per jadwal:
    {"item": jadwal asli, "hari": hari hasil (None jika ditolak),
     "sks": sks, "alasan": penjelasan}
    """
    sks_mk = {m.get("nama"): int(m.get("sks", 0)) for m in data["mata_kuliah"]}
    hari_aktif = hari_kuliah(data)
    maks = pengaturan(data)["maks_sks"]
    isi = {h: [] for h in hari_aktif}
    total = {h: 0 for h in hari_aktif}

    urut = sorted(
        data["jadwal"],
        key=lambda j: (_menit(j["selesai"]), _menit(j["mulai"]),
                       j.get("mata_kuliah", ""), str(j.get("id", ""))),
    )
    hasil = {}

    def halangan(item, hari):
        sks = sks_mk.get(item.get("mata_kuliah"), 0)
        for lain in isi[hari]:
            if _bentrok(item, lain):
                return (f"bentrok dengan {lain.get('mata_kuliah')} "
                        f"{lain['mulai']}-{lain['selesai']}")
        if total[hari] + sks > maks:
            return f"melebihi batas {maks} SKS"
        return None

    def tempatkan(item, hari, alasan):
        sks = sks_mk.get(item.get("mata_kuliah"), 0)
        isi[hari].append(item)
        total[hari] += sks
        hasil[id(item)] = {"item": item, "hari": hari, "sks": sks, "alasan": alasan}

    sisa = []
    for item in urut:  # tahap 1: hari yang diminta
        hari = item.get("hari")
        if hari not in isi:
            sisa.append((item, f"{hari} di luar hari kuliah"))
            continue
        masalah = halangan(item, hari)
        if masalah:
            sisa.append((item, f"{hari} {masalah}"))
        else:
            tempatkan(item, hari, "Sesuai hari yang diminta")

    for item, sebab in sisa:  # tahap 2: hari lain
        hari = next((h for h in hari_aktif if not halangan(item, h)), None)
        if hari:
            tempatkan(item, hari, f"Dipindah karena {sebab}")
        else:
            hasil[id(item)] = {
                "item": item, "hari": None,
                "sks": sks_mk.get(item.get("mata_kuliah"), 0),
                "alasan": f"Tidak ada hari yang cukup ({sebab})",
            }

    return [hasil[id(item)] for item in data["jadwal"]]


def status(baris):
    if baris["hari"] is None:
        return "❌ Ditolak"
    if baris["hari"] != baris["item"].get("hari"):
        return "↪ Dipindah"
    return "✅ Sesuai"


def jadwal_tampil(data):
    """
    Jadwal untuk kalender. Yang dipindah memakai hari barunya, yang ditolak
    tetap di hari yang diminta dengan penanda.
    """
    tampil = []
    for baris in susun(data):
        item = dict(baris["item"])
        item["tanda"] = {"❌ Ditolak": "❌ ", "↪ Dipindah": "↪ "}.get(status(baris), "")
        item["ditolak"] = baris["hari"] is None
        item["hari"] = baris["hari"] or item.get("hari")
        tampil.append(item)
    return tampil


def aktivitas_hari(jadwal, hari):
    """Jadwal kuliah pada satu hari -> list Activity dengan nama unik."""
    daftar, terpakai = [], set()
    for item in jadwal:
        if item.get("hari") != hari or item.get("ditolak"):
            continue
        dasar = f"{item.get('mata_kuliah', 'Kuliah')} {item['mulai']}-{item['selesai']}"
        nama, nomor = dasar, 2
        while nama in terpakai:
            nama, nomor = f"{dasar} ({nomor})", nomor + 1
        terpakai.add(nama)
        daftar.append(Activity(nama, _menit(item["mulai"]), _menit(item["selesai"])))
    return daftar
