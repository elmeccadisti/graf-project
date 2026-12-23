"""Penyusunan jadwal kuliah banyak mahasiswa dengan greedy (pewarnaan graf).

Simpul = kelas (mata kuliah + kelas). Dua kelas berkonflik jika punya mahasiswa
atau dosen yang sama, sehingga jamnya tidak boleh beririsan. Ruangan tidak
dibatasi. Kelas yang sama cukup dijadwalkan sekali untuk semua pesertanya.
"""
import json
import math
from functools import lru_cache
from itertools import combinations

from core.models import Activity

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BAWAAN = {
    "hari_awal": "Senin", "hari_akhir": "Jumat", "maks_sks": 12,
    "jam_awal": "07:00", "jam_akhir": "18:00", "minimal": True,
}
LANGKAH = 30  # jarak antar pilihan jam mulai, dalam menit


def pengaturan(data):
    atur = {**BAWAAN, **(data.get("pengaturan") or {})}
    atur["maks_sks"] = int(atur["maks_sks"])
    return atur


def hari_kuliah(data):
    atur = pengaturan(data)
    return HARI[HARI.index(atur["hari_awal"]):HARI.index(atur["hari_akhir"]) + 1]


def menit(teks):
    jam, sisa = teks.split(":")
    return int(jam) * 60 + int(sisa)


def teks_jam(nilai):
    return f"{nilai // 60:02d}:{nilai % 60:02d}"


def kunci_kelas(item):
    return (str(item.get("nama", "")).strip().casefold(),
            str(item.get("kelas", "")).strip().casefold())


def lengkap(item):
    """True jika data mata kuliah sudah punya mahasiswa, hari, dan jam."""
    return all(item.get(k) for k in ("mahasiswa", "nama", "hari", "mulai", "selesai"))


def daftar_mahasiswa(data):
    nama = {}
    for item in data["mata_kuliah"]:
        if lengkap(item):
            nama.setdefault(item["mahasiswa"].casefold(), item["mahasiswa"])
    return sorted(nama.values(), key=str.casefold)


def _daftar_kelas(data):
    """Menggabungkan isian semua mahasiswa menjadi daftar kelas unik."""
    kelas = {}
    for item in data["mata_kuliah"]:
        if not lengkap(item):
            continue
        k = kelas.setdefault(kunci_kelas(item), {
            "nama": item["nama"], "kelas": item.get("kelas", ""),
            "sks": int(item.get("sks", 0)), "dosen": item.get("dosen", ""),
            "ruang": item.get("ruang", ""), "hari_minta": item["hari"],
            "mulai_minta": menit(item["mulai"]),
            "durasi": menit(item["selesai"]) - menit(item["mulai"]),
            "mahasiswa": [],
        })
        k["mahasiswa"].append(item["mahasiswa"])
    for k in kelas.values():
        k["peserta"] = {m.casefold() for m in k["mahasiswa"]}
    return list(kelas.values())


def _konflik(a, b):
    dosen = a["dosen"].strip().casefold()
    return bool(a["peserta"] & b["peserta"]) or (
        bool(dosen) and dosen == b["dosen"].strip().casefold())


def _greedy(urutan, hari_boleh, atur):
    """Menempatkan kelas satu per satu di slot pertama yang memenuhi syarat."""
    awal, akhir = menit(atur["jam_awal"]), menit(atur["jam_akhir"])
    isi = {h: [] for h in hari_boleh}
    sks = {h: {} for h in hari_boleh}
    hasil = {}

    for i, k in urutan:
        hari_coba = [h for h in hari_boleh if isi[h]] + [h for h in hari_boleh if not isi[h]]
        if not atur["minimal"] and k["hari_minta"] in isi:
            hari_coba.remove(k["hari_minta"])
            hari_coba.insert(0, k["hari_minta"])
        jam_coba = [k["mulai_minta"]] + list(range(awal, akhir, LANGKAH))

        for hari in hari_coba:
            if any(sks[hari].get(m, 0) + k["sks"] > atur["maks_sks"] for m in k["peserta"]):
                continue
            mulai = next((
                s for s in jam_coba
                if awal <= s and s + k["durasi"] <= akhir
                and not any(
                    _konflik(k, lain) and s < t + lain["durasi"] and t < s + k["durasi"]
                    for lain, t in isi[hari])
            ), None)
            if mulai is None:
                continue
            isi[hari].append((k, mulai))
            for m in k["peserta"]:
                sks[hari][m] = sks[hari].get(m, 0) + k["sks"]
            hasil[i] = (hari, mulai)
            break
    return hasil


@lru_cache(maxsize=32)
def _susun(teks):
    data = json.loads(teks)
    atur = pengaturan(data)
    hari_aktif = hari_kuliah(data)
    jendela = menit(atur["jam_akhir"]) - menit(atur["jam_awal"])
    kelas = _daftar_kelas(data)

    muat = [(i, k) for i, k in enumerate(kelas)
            if k["sks"] <= atur["maks_sks"] and k["durasi"] <= jendela]
    derajat = {i: sum(_konflik(k, lain) for j, lain in muat if j != i) for i, k in muat}
    # Welsh-Powell: kelas dengan konflik terbanyak diproses lebih dulu.
    urutan = sorted(muat, key=lambda x: (-derajat[x[0]], -x[1]["sks"],
                                         x[1]["mulai_minta"] + x[1]["durasi"], x[1]["nama"]))

    terbaik = {}
    if atur["minimal"]:
        # Coba 1 hari, lalu 2 hari, dan seterusnya sampai semua kelas mendapat tempat.
        for jumlah in range(1, len(hari_aktif) + 1):
            pilihan = sorted(
                combinations(hari_aktif, jumlah),
                key=lambda c: -sum(k["hari_minta"] in c for _, k in muat))
            for hari_boleh in pilihan:
                hasil = _greedy(urutan, list(hari_boleh), atur)
                if len(hasil) > len(terbaik):
                    terbaik = hasil
                if len(terbaik) == len(muat):
                    break
            if len(terbaik) == len(muat):
                break
    else:
        terbaik = _greedy(urutan, hari_aktif, atur)

    for i, k in enumerate(kelas):
        minta = f"{k['hari_minta']} {teks_jam(k['mulai_minta'])}"
        if i in terbaik:
            hari, mulai = terbaik[i]
            k.update(hari=hari, mulai=teks_jam(mulai), selesai=teks_jam(mulai + k["durasi"]))
            sama = hari == k["hari_minta"] and mulai == k["mulai_minta"]
            k["alasan"] = ("Sesuai permintaan" if sama else
                           f"Dipindah dari {minta} untuk menghindari bentrok, "
                           "batas SKS, atau menghemat hari")
        else:
            k.update(hari=None, mulai=teks_jam(k["mulai_minta"]),
                     selesai=teks_jam(k["mulai_minta"] + k["durasi"]),
                     alasan="SKS atau durasi melebihi batas, atau semua slot sudah penuh")
        del k["peserta"]

    # Batas bawah jumlah hari, dilihat dari mahasiswa yang paling padat.
    batas = 0
    for nama in {m.casefold() for _, k in muat for m in k["mahasiswa"]}:
        milik = [k for _, k in muat if nama in {m.casefold() for m in k["mahasiswa"]}]
        batas = max(batas,
                    math.ceil(sum(k["sks"] for k in milik) / atur["maks_sks"]),
                    math.ceil(sum(k["durasi"] for k in milik) / jendela))

    return {
        "kelas": kelas,
        "hari_dipakai": [h for h in HARI if any(k["hari"] == h for k in kelas)],
        "batas_bawah": batas,
    }


def susun(data):
    """Jadwal lengkap: {"kelas": [...], "hari_dipakai": [...], "batas_bawah": n}."""
    return _susun(json.dumps(
        {"mata_kuliah": data["mata_kuliah"], "pengaturan": data.get("pengaturan")},
        sort_keys=True))


def status(k):
    if k["hari"] is None:
        return "❌ Ditolak"
    if k["hari"] == k["hari_minta"] and menit(k["mulai"]) == k["mulai_minta"]:
        return "✅ Sesuai"
    return "↪ Dipindah"


def jadwal_tampil(data, mahasiswa=None):
    """Jadwal untuk kalender. mahasiswa=None berarti semua mahasiswa."""
    tampil = []
    for k in susun(data)["kelas"]:
        if mahasiswa and mahasiswa.casefold() not in {m.casefold() for m in k["mahasiswa"]}:
            continue
        tampil.append({
            "mata_kuliah": f"{k['nama']} {k['kelas']}".strip(),
            "hari": k["hari"] or k["hari_minta"],
            "mulai": k["mulai"], "selesai": k["selesai"], "ruang": k["ruang"],
            "ditolak": k["hari"] is None,
            "tanda": {"❌ Ditolak": "❌ ", "↪ Dipindah": "↪ "}.get(status(k), ""),
        })
    # Jadwal dari tab "Jadwal Kuliah" (tanpa data mahasiswa).
    if not mahasiswa:
        for j in data.get("jadwal", []):
            tampil.append({
                "mata_kuliah": j.get("mata_kuliah", "Mata Kuliah"),
                "hari": j.get("hari"),
                "mulai": j.get("jam_mulai", ""), "selesai": j.get("jam_selesai", ""),
                "ruang": j.get("ruangan", ""), "ditolak": False, "tanda": "",
            })
    return tampil


def aktivitas_hari(jadwal, hari):
    """Jadwal kuliah pada satu hari -> list Activity dengan nama unik."""
    daftar, terpakai = [], set()
    for item in jadwal:
        if item.get("hari") != hari or item.get("ditolak"):
            continue
        dasar = f"{item['mata_kuliah']} {item['mulai']}-{item['selesai']}"
        nama, nomor = dasar, 2
        while nama in terpakai:
            nama, nomor = f"{dasar} ({nomor})", nomor + 1
        terpakai.add(nama)
        daftar.append(Activity(nama, menit(item["mulai"]), menit(item["selesai"])))
    return daftar
