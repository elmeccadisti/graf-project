import calendar
from datetime import date, datetime, time, timedelta
from html import escape
from uuid import uuid4

import pandas as pd
import streamlit as st

from core.algorithms import (
    greedy_earliest_finish,
    greedy_earliest_start,
    greedy_shortest_duration,
    interval_partitioning,
    welsh_powell_coloring,
)
from core.models import Activity
from ui.dashboard import BULAN, HARI, _maskot_banner
from ui.jadwal_greedy import jadwal_tampil, susun


ALGORITMA = {
    "Greedy EFT": greedy_earliest_finish,
    "Greedy EST": greedy_earliest_start,
    "Greedy SDF": greedy_shortest_duration,
    "Interval Partitioning": interval_partitioning,
    "Welsh-Powell": welsh_powell_coloring,
}


def _simpan(data):
    st.session_state["academic_data"] = data


def _inisialisasi(data):
    data.setdefault("activities", [])
    data.setdefault("tugas", [])
    data.setdefault("mata_kuliah", [])

    for item in data["activities"]:
        item.setdefault("id", str(uuid4()))
        item.setdefault("kategori", "Non-Akademik")
        item.setdefault("jenis_waktu", "Tetap")
        item.setdefault("prioritas", "Sedang")
        item.setdefault("status", "Aktif")
        item.setdefault("tag", "Lainnya")

    for item in data["tugas"]:
        item.setdefault("id", str(uuid4()))
        item.setdefault("status", "Belum selesai")
        item.setdefault("prioritas", "Sedang")
        item.setdefault("tag", "Tugas")

    return data


def _menit(jam):
    return jam.hour * 60 + jam.minute


def _waktu(teks):
    return datetime.strptime(teks, "%H:%M").time()


def _bentrok(a, b, c, d):
    return a < d and c < b


def _tanggal_berulang(item):
    awal = date.fromisoformat(item["tanggal_mulai"])
    akhir = date.fromisoformat(item["tanggal_selesai"])
    hari_item = item.get("hari", [])
    hasil = []

    while awal <= akhir:
        if HARI[awal.weekday()] in hari_item:
            hasil.append(awal)
        awal += timedelta(days=1)

    return hasil


def _tanggal_item(item):
    if item.get("berulang"):
        return _tanggal_berulang(item)

    return [date.fromisoformat(item["tanggal_mulai"])]


def _ditolak_pada_tanggal(data, tanggal):
    """Menentukan id kegiatan tetap yang ditolak algoritma pada suatu tanggal."""
    tetap = [
        item for item in data["activities"]
        if item.get("status") == "Aktif"
        and item.get("jenis_waktu") == "Tetap"
        and tanggal in _tanggal_item(item)
    ]

    if not tetap:
        return set()

    id_per_nama = {item["nama"]: item["id"] for item in tetap}
    daftar = [
        Activity(
            name=item["nama"],
            start=_menit(_waktu(item["jam_mulai"])),
            end=_menit(_waktu(item["jam_selesai"])),
            weight={"Rendah": 1, "Sedang": 2, "Tinggi": 3}.get(
                item.get("prioritas", "Sedang"), 2
            ),
        )
        for item in tetap
    ]

    nama_algo = st.session_state.get("algoritma_dashboard", "Greedy EFT")
    hasil = ALGORITMA[nama_algo](daftar)

    return {
        id_per_nama[a.name]
        for a in hasil.rejected
        if a.name in id_per_nama
    }


def _form_kegiatan(data):
    with st.form("form_kegiatan_terpadu", clear_on_submit=True):
        nama = st.text_input(
            "Nama kegiatan",
            placeholder="Contoh: Rapat organisasi",
        )

        col1, col2 = st.columns(2)

        kategori = col1.selectbox(
            "Kategori",
            ["Akademik", "Non-Akademik"],
        )

        jenis = col2.selectbox(
            "Jenis jadwal",
            ["Tetap", "Fleksibel"],
        )

        col3, col4 = st.columns(2)

        prioritas = col3.selectbox(
            "Prioritas",
            ["Rendah", "Sedang", "Tinggi"],
            index=1,
        )

        tag = col4.text_input(
            "Tag kegiatan",
            value="Lainnya",
            placeholder="Contoh: Kuliah, Organisasi, Pribadi",
        ).strip() or "Lainnya"

        col5, col6 = st.columns(2)

        tanggal_mulai = col5.date_input(
            "Tanggal mulai",
            value=date.today(),
        )

        tanggal_selesai = col6.date_input(
            "Tanggal selesai",
            value=date.today() + timedelta(days=7),
        )

        berulang = st.checkbox("Ulangi setiap minggu")

        hari = st.multiselect(
            "Hari kegiatan",
            HARI,
            disabled=not berulang,
        )

        st.divider()

        if jenis == "Tetap":
            col7, col8 = st.columns(2)

            jam_mulai = col7.time_input(
                "Jam mulai",
                value=time(8, 0),
            )

            jam_selesai = col8.time_input(
                "Jam selesai",
                value=time(9, 0),
            )

            durasi = 60
            jam_awal = None
            jam_akhir = None

        else:
            col7, col8 = st.columns(2)

            jam_awal = col7.time_input(
                "Boleh mulai dari",
                value=time(7, 0),
            )

            jam_akhir = col8.time_input(
                "Batas waktu selesai",
                value=time(21, 0),
            )

            durasi = st.number_input(
                "Durasi (menit)",
                min_value=15,
                max_value=1440,
                value=60,
                step=15,
            )

            jam_mulai = None
            jam_selesai = None

        catatan = st.text_area(
            "Catatan (opsional)",
            placeholder="Tambahkan detail kegiatan...",
        )

        simpan = st.form_submit_button(
            "Simpan Kegiatan",
            type="primary",
            use_container_width=True,
        )

        if not simpan:
            return

        nama = nama.strip()

        if not nama:
            st.error("Nama kegiatan wajib diisi.")
            return

        if tanggal_selesai < tanggal_mulai:
            st.error("Tanggal selesai tidak boleh sebelum tanggal mulai.")
            return

        if berulang and not hari:
            st.error("Pilih minimal satu hari kegiatan.")
            return

        if jenis == "Tetap" and jam_selesai <= jam_mulai:
            st.error("Jam selesai harus setelah jam mulai.")
            return

        if jenis == "Fleksibel" and jam_akhir <= jam_awal:
            st.error("Batas waktu harus setelah waktu mulai.")
            return

        if any(
            item.get("nama", "").casefold() == nama.casefold()
            for item in data["activities"]
        ):
            st.error("Nama kegiatan sudah digunakan.")
            return

        data["activities"].append({
            "id": str(uuid4()),
            "nama": nama,
            "kategori": kategori,
            "jenis_waktu": jenis,
            "prioritas": prioritas,
            "tag": tag,
            "tanggal_mulai": tanggal_mulai.isoformat(),
            "tanggal_selesai": tanggal_selesai.isoformat(),
            "berulang": berulang,
            "hari": hari if berulang else [],
            "durasi": int(durasi),
            "jam_mulai": (
                jam_mulai.strftime("%H:%M") if jam_mulai else None
            ),
            "jam_selesai": (
                jam_selesai.strftime("%H:%M") if jam_selesai else None
            ),
            "jam_awal": (
                jam_awal.strftime("%H:%M") if jam_awal else None
            ),
            "jam_akhir": (
                jam_akhir.strftime("%H:%M") if jam_akhir else None
            ),
            "catatan": catatan.strip(),
            "status": "Aktif",
        })

        _simpan(data)
        st.session_state["panel_tambah"] = None
        st.success("Kegiatan berhasil ditambahkan.")
        st.rerun()


def _form_tugas(data):
    mata_kuliah = sorted({
        item.get("nama", "")
        for item in data["mata_kuliah"]
        if item.get("nama")
    })

    with st.form("form_tugas_dashboard", clear_on_submit=True):
        nama = st.text_input(
            "Nama tugas",
            placeholder="Contoh: Laporan praktikum",
        )

        mk = st.selectbox(
            "Mata kuliah",
            ["Umum"] + mata_kuliah,
        )

        col1, col2 = st.columns(2)

        tenggat = col1.date_input(
            "Deadline",
            value=date.today() + timedelta(days=7),
        )

        prioritas = col2.selectbox(
            "Prioritas",
            ["Rendah", "Sedang", "Tinggi"],
            index=1,
        )

        tag = st.text_input(
            "Tag tugas",
            value="Tugas",
            placeholder="Contoh: Ujian, Proyek, Praktikum",
        ).strip() or "Tugas"

        catatan = st.text_area(
            "Catatan (opsional)",
            placeholder="Detail tugas...",
        )

        simpan = st.form_submit_button(
            "Simpan Tugas",
            type="primary",
            use_container_width=True,
        )

        if not simpan:
            return

        if not nama.strip():
            st.error("Nama tugas wajib diisi.")
            return

        data["tugas"].append({
            "id": str(uuid4()),
            "nama": nama.strip(),
            "mata_kuliah": mk,
            "tenggat": tenggat.isoformat(),
            "prioritas": prioritas,
            "tag": tag,
            "status": "Belum selesai",
            "catatan": catatan.strip(),
        })

        _simpan(data)
        st.session_state["panel_tambah"] = None
        st.success("Tugas berhasil ditambahkan.")
        st.rerun()


def _jadwalkan_fleksibel(data):
    tetap = [
        item for item in data["activities"]
        if item.get("status") == "Aktif"
        and item.get("jenis_waktu") == "Tetap"
    ]

    fleksibel = [
        item for item in data["activities"]
        if item.get("status") == "Aktif"
        and item.get("jenis_waktu") == "Fleksibel"
    ]

    prioritas = {"Tinggi": 3, "Sedang": 2, "Rendah": 1}

    fleksibel.sort(
        key=lambda x: (
            -prioritas.get(x.get("prioritas", "Sedang"), 2),
            x.get("tanggal_mulai", ""),
        )
    )

    hasil = []

    for item in fleksibel:
        awal = date.fromisoformat(item["tanggal_mulai"])
        akhir = date.fromisoformat(item["tanggal_selesai"])
        durasi = int(item.get("durasi", 60))

        batas_awal = _menit(_waktu(item["jam_awal"]))
        batas_akhir = _menit(_waktu(item["jam_akhir"]))

        kandidat = []
        tanggal = awal

        while tanggal <= akhir:
            if (
                not item.get("berulang")
                or HARI[tanggal.weekday()] in item.get("hari", [])
            ):
                kandidat.append(tanggal)

            tanggal += timedelta(days=1)

        ditempatkan = False

        for tanggal in kandidat:
            slot = batas_awal

            while slot + durasi <= batas_akhir:
                selesai = slot + durasi
                bentrok = False

                for kegiatan in tetap:
                    if tanggal not in _tanggal_item(kegiatan):
                        continue

                    mulai_tetap = _menit(_waktu(kegiatan["jam_mulai"]))
                    selesai_tetap = _menit(_waktu(kegiatan["jam_selesai"]))

                    if _bentrok(
                        slot, selesai, mulai_tetap, selesai_tetap
                    ):
                        bentrok = True
                        break

                if not bentrok:
                    for jadwal in hasil:
                        if jadwal["tanggal"] != tanggal:
                            continue

                        if _bentrok(
                            slot,
                            selesai,
                            jadwal["mulai"],
                            jadwal["selesai"],
                        ):
                            bentrok = True
                            break

                if not bentrok:
                    hasil.append({
                        "tanggal": tanggal,
                        "nama": item["nama"],
                        "tag": item.get("tag", "Lainnya"),
                        "prioritas": item.get("prioritas", "Sedang"),
                        "mulai": slot,
                        "selesai": selesai,
                    })
                    ditempatkan = True
                    break

                slot += 15

            if ditempatkan:
                break

        if not ditempatkan:
            hasil.append({
                "tanggal": None,
                "nama": item["nama"],
                "tag": item.get("tag", "Lainnya"),
                "prioritas": item.get("prioritas", "Sedang"),
                "mulai": None,
                "selesai": None,
            })

    return hasil


def _kalender_terpadu(data):
    hari_ini = date.today()

    tahun, bulan = st.session_state.setdefault(
        "bulan_tampil",
        (hari_ini.year, hari_ini.month),
    )

    col1, col2, col3 = st.columns(
        [6.5, 0.55, 0.55],
        vertical_alignment="center",
    )

    col1.subheader(f"Kalender · {BULAN[bulan - 1]} {tahun}")

    def geser(arah):
        total = tahun * 12 + bulan - 1 + arah
        st.session_state["bulan_tampil"] = (
            total // 12,
            total % 12 + 1,
        )

    col2.button(
        "‹",
        key="bulan_sebelumnya",
        on_click=geser,
        args=(-1,),
        use_container_width=True,
    )

    col3.button(
        "›",
        key="bulan_selanjutnya",
        on_click=geser,
        args=(1,),
        use_container_width=True,
    )

    header = "".join(f"<th>{hari[:3]}</th>" for hari in HARI)
    html = f"<tr>{header}</tr>"

    jadwal_kuliah = jadwal_tampil(data)
    jadwal_fleksibel = _jadwalkan_fleksibel(data)

    for minggu in calendar.Calendar().monthdatescalendar(tahun, bulan):
        html += "<tr>"

        for tanggal in minggu:
            if tanggal.month != bulan:
                html += f'<td class="luar">{tanggal.day}</td>'
                continue

            konten = f"<b>{tanggal.day}</b>"
            ditolak_ids = _ditolak_pada_tanggal(data, tanggal)
            chip_hari = []

            for jadwal in jadwal_kuliah:
                if jadwal.get("hari") != HARI[tanggal.weekday()]:
                    continue

                mulai = str(jadwal.get("mulai", ""))
                selesai = str(jadwal.get("selesai", ""))
                rentang = f"{mulai}-{selesai}" if selesai else mulai
                warna = "merah" if jadwal.get("ditolak") else "ungu"
                ikon = "✖ " if jadwal.get("ditolak") else ""

                chip_hari.append((
                    mulai,
                    f'<div class="chip {warna}">'
                    f'{ikon}{escape(rentang)} '
                    f'{escape(str(jadwal.get("mata_kuliah", "")))}'
                    "</div>",
                ))

            for item in data["activities"]:
                if item.get("status") != "Aktif":
                    continue
                if item.get("jenis_waktu") != "Tetap":
                    continue
                if tanggal not in _tanggal_item(item):
                    continue

                mulai = item.get("jam_mulai", "")
                selesai = item.get("jam_selesai", "")
                rentang = f"{mulai}-{selesai}" if selesai else mulai
                is_ditolak = item["id"] in ditolak_ids
                warna = "merah" if is_ditolak else "ungu"
                ikon = "✖ " if is_ditolak else ""

                chip_hari.append((
                    mulai,
                    f'<div class="chip {warna}">'
                    f'{ikon}{escape(rentang)} '
                    f'{escape(item.get("nama", ""))}'
                    "</div>",
                ))

            for item in jadwal_fleksibel:
                if item.get("tanggal") != tanggal:
                    continue

                mulai = (
                    f"{item['mulai'] // 60:02d}:"
                    f"{item['mulai'] % 60:02d}"
                )
                selesai = (
                    f"{item['selesai'] // 60:02d}:"
                    f"{item['selesai'] % 60:02d}"
                )

                chip_hari.append((
                    mulai,
                    '<div class="chip ungu">'
                    f'{mulai}-{selesai} {escape(item["nama"])}'
                    "</div>",
                ))

            for _, chip_html in sorted(chip_hari, key=lambda x: x[0]):
                konten += chip_html

            for tugas in data["tugas"]:
                if tugas.get("tenggat") != tanggal.isoformat():
                    continue

                ikon = "✅" if tugas.get("status") == "Selesai" else "📝"
                konten += (
                    '<div class="chip pink">'
                    f'{ikon} {escape(tugas.get("nama", "Tugas"))}'
                    "</div>"
                )

            kelas = ' class="kini"' if tanggal == hari_ini else ""
            html += f"<td{kelas}>{konten}</td>"

        html += "</tr>"

    st.markdown(
        """
        <style>
        .kal-terpadu {overflow-x:auto;}
        .kal-terpadu table {
            width:100%;
            min-width:520px;
            border-collapse:collapse;
            table-layout:fixed;
            background:white;
            color:#29233F;
        }
        .kal-terpadu th,.kal-terpadu td {
            border:1px solid #E4E0F0;
            padding:5px;
            vertical-align:top;
        }
        .kal-terpadu th {
            background:#F1EEFD;
            text-align:center;
        }
        .kal-terpadu td {
            height:75px;
            font-size:.76rem;
            overflow-wrap:anywhere;
        }
        .kal-terpadu .luar {
            color:#AAA;
            background:#F8F7FC;
        }
        .kal-terpadu .kini {
            background:#FFF7D6;
        }
        .kal-terpadu .kini>b {
            background:#8B7CF0;
            color:white;
            border-radius:50%;
            padding:1px 6px;
        }
        .kal-terpadu .chip {
            border-radius:5px;
            padding:2px 4px;
            margin-top:3px;
            font-size:.67rem;
            line-height:1.25;
        }
        .kal-terpadu .ungu {background:#EDE9FF; color:#29233F;}
        .kal-terpadu .merah {background:#FFE2E2; color:#9B2C2C; border-left:3px solid #E05252;}
        .kal-terpadu .pink {background:#FFE8F1; color:#7A284A;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="kal-terpadu"><table>{html}</table></div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Ungu: diterima · Merah: ditolak (bentrok) · Pink: deadline tugas"
    )


def _ringkasan(data):
    selesai = sum(
        item.get("status") == "Selesai"
        for item in data["tugas"]
    )

    try:
        kelas = susun(data)["kelas"]
        jumlah_mk = len({
            item["nama"].casefold()
            for item in kelas
        })
    except (KeyError, TypeError):
        jumlah_mk = len(data["mata_kuliah"])

    jumlah_kegiatan = sum(
        item.get("status") == "Aktif"
        for item in data["activities"]
    )

    kartu = [
        (jumlah_kegiatan, "Kegiatan Aktif", "#A8E6DA"),
        (jumlah_mk, "Mata Kuliah", "#FFC4D8"),
        (len(data["tugas"]) - selesai, "Tugas Aktif", "#C3DAFF"),
        (selesai, "Tugas Selesai", "#FFE393"),
    ]

    kolom = st.columns(4)

    for col, (jumlah, label, warna) in zip(kolom, kartu):
        with col:
            st.markdown(
                f"""
                <div style="
                    background:{warna};
                    padding:15px;
                    border-radius:14px;
                    min-height:90px;
                    color:#29405F;
                ">
                    <div style="font-size:1.7rem;font-weight:800">
                        {jumlah}
                    </div>
                    <div style="font-size:.8rem">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _daftar_hari_ini(data):
    hari_ini = date.today()
    nama_hari = HARI[hari_ini.weekday()]
    ditolak_ids = _ditolak_pada_tanggal(data, hari_ini)

    st.markdown("#### Agenda Hari Ini")

    agenda = []

    for jadwal in jadwal_tampil(data):
        if jadwal.get("hari") == nama_hari:
            mulai = jadwal.get("mulai", "")
            selesai = jadwal.get("selesai", "")
            agenda.append((
                mulai,
                selesai,
                jadwal.get("mata_kuliah", ""),
                "Kuliah",
                bool(jadwal.get("ditolak")),
            ))

    for item in data["activities"]:
        if (
            item.get("status") == "Aktif"
            and item.get("jenis_waktu") == "Tetap"
            and hari_ini in _tanggal_item(item)
        ):
            agenda.append((
                item.get("jam_mulai", ""),
                item.get("jam_selesai", ""),
                item.get("nama", ""),
                item.get("tag", "Kegiatan"),
                item["id"] in ditolak_ids,
            ))

    for item in _jadwalkan_fleksibel(data):
        if item.get("tanggal") == hari_ini and item.get("mulai") is not None:
            mulai = f"{item['mulai'] // 60:02d}:{item['mulai'] % 60:02d}"
            selesai = f"{item['selesai'] // 60:02d}:{item['selesai'] % 60:02d}"
            agenda.append((mulai, selesai, item["nama"], "Fleksibel", False))

    if not agenda:
        st.info("Belum ada agenda hari ini.")
        return

    for mulai, selesai, nama, jenis, is_ditolak in sorted(agenda):
        rentang = f"{mulai}-{selesai}" if selesai else mulai
        bg = "#FFF1F1" if is_ditolak else "#F8F7FC"
        border = "#E05252" if is_ditolak else "#8B7BFF"
        status_teks = " · ❌ Ditolak (bentrok)" if is_ditolak else ""
        warna_status = "color:#9B2C2C;" if is_ditolak else "color:#625C76;"
        gaya_judul = (
            "text-decoration:line-through; color:#9B2C2C;"
            if is_ditolak else ""
        )

        st.markdown(
            f"""
            <div style="
                padding:10px 12px;
                border-radius:10px;
                background:{bg};
                margin-bottom:6px;
                border-left:4px solid {border};
            ">
                <span style="{gaya_judul}"><b>{escape(str(rentang))}</b> · {escape(str(nama))}</span>
                <br><small style="{warna_status}">{escape(str(jenis))}{status_teks}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _analisis_greedy(data):
    daftar_per_tanggal = {}

    for item in data["activities"]:
        if (
            item.get("status") != "Aktif"
            or item.get("jenis_waktu") != "Tetap"
        ):
            continue

        for tanggal in _tanggal_item(item):
            daftar_per_tanggal.setdefault(tanggal, []).append(item)

    tanggal_tersedia = sorted(daftar_per_tanggal)

    if not tanggal_tersedia:
        st.info("Tambahkan kegiatan tetap untuk melihat analisis.")
        return

    tanggal_pilihan = st.selectbox(
        "Tanggal analisis",
        tanggal_tersedia,
        format_func=lambda x: x.strftime("%d %B %Y"),
    )

    daftar = []

    for item in daftar_per_tanggal[tanggal_pilihan]:
        mulai = _menit(_waktu(item["jam_mulai"]))
        selesai = _menit(_waktu(item["jam_selesai"]))

        daftar.append(
            Activity(
                name=item["nama"],
                start=mulai,
                end=selesai,
                weight={
                    "Rendah": 1,
                    "Sedang": 2,
                    "Tinggi": 3,
                }.get(item.get("prioritas", "Sedang"), 2),
            )
        )

    nama_algoritma = st.selectbox(
        "Pilih algoritma",
        list(ALGORITMA),
        key="algoritma_dashboard",
    )

    hasil = ALGORITMA[nama_algoritma](daftar)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total", len(daftar))
    col2.metric("Diterima", len(hasil.accepted))
    col3.metric("Ditolak", len(hasil.rejected))

    baris = []

    for item in hasil.accepted:
        baris.append({
            "Kegiatan": item.name,
            "Mulai": f"{item.start // 60:02d}:{item.start % 60:02d}",
            "Selesai": f"{item.end // 60:02d}:{item.end % 60:02d}",
            "Status": "Diterima",
        })

    for item in hasil.rejected:
        baris.append({
            "Kegiatan": item.name,
            "Mulai": f"{item.start // 60:02d}:{item.start % 60:02d}",
            "Selesai": f"{item.end // 60:02d}:{item.end % 60:02d}",
            "Status": "Ditolak",
        })

    st.dataframe(
        pd.DataFrame(baris),
        use_container_width=True,
        hide_index=True,
    )

    with st.expander("Penjelasan langkah algoritma"):
        for nomor, langkah in enumerate(hasil.steps, 1):
            ikon = (
                "✅"
                if langkah.decision == "accepted"
                else "❌"
            )
            st.write(f"{ikon} Langkah {nomor}: {langkah.reason}")


def render_dashboard(data):
    data = _inisialisasi(data)

    st.markdown(
        f"""
        <div class="hero" style="margin-bottom: 18px;">
            <div>
                <div class="judul">DASHBOARD<br>SCHEDULIFY</div>
                <p>Atur kuliah, tugas, dan kegiatan harianmu.</p>
            </div>
            {_maskot_banner()}
        </div>
        """,
        unsafe_allow_html=True,
    )

    _ringkasan(data)

    st.divider()
    _kalender_terpadu(data)

    st.divider()
    _daftar_hari_ini(data)

    with st.expander("Analisis Algoritma Greedy"):
        _analisis_greedy(data)


def _form_edit_kegiatan(data, item):
    with st.form(f"form_edit_kegiatan_{item['id']}", clear_on_submit=False):
        st.caption(f"Mengedit kegiatan: **{item['nama']}**")

        nama = st.text_input("Nama kegiatan", value=item.get("nama", ""))

        col1, col2 = st.columns(2)
        opsi_kat = ["Akademik", "Non-Akademik"]
        kategori = col1.selectbox(
            "Kategori",
            opsi_kat,
            index=opsi_kat.index(item["kategori"])
            if item.get("kategori") in opsi_kat else 0,
        )

        opsi_jenis = ["Tetap", "Fleksibel"]
        jenis = col2.selectbox(
            "Jenis jadwal",
            opsi_jenis,
            index=opsi_jenis.index(item["jenis_waktu"])
            if item.get("jenis_waktu") in opsi_jenis else 0,
        )

        col3, col4 = st.columns(2)
        opsi_prio = ["Rendah", "Sedang", "Tinggi"]
        prioritas = col3.selectbox(
            "Prioritas",
            opsi_prio,
            index=opsi_prio.index(item["prioritas"])
            if item.get("prioritas") in opsi_prio else 1,
        )

        tag = col4.text_input(
            "Tag kegiatan",
            value=item.get("tag", "Lainnya"),
        ).strip() or "Lainnya"

        col5, col6 = st.columns(2)
        tanggal_mulai = col5.date_input(
            "Tanggal mulai",
            value=date.fromisoformat(item["tanggal_mulai"]),
        )
        tanggal_selesai = col6.date_input(
            "Tanggal selesai",
            value=date.fromisoformat(item["tanggal_selesai"]),
        )

        berulang = st.checkbox(
            "Ulangi setiap minggu",
            value=bool(item.get("berulang", False)),
        )
        hari = st.multiselect(
            "Hari kegiatan",
            HARI,
            default=[h for h in item.get("hari", []) if h in HARI],
            disabled=not berulang,
        )

        if jenis == "Tetap":
            col7, col8 = st.columns(2)
            jam_mulai = col7.time_input(
                "Jam mulai",
                value=_waktu(item["jam_mulai"])
                if item.get("jam_mulai") else time(8, 0),
            )
            jam_selesai = col8.time_input(
                "Jam selesai",
                value=_waktu(item["jam_selesai"])
                if item.get("jam_selesai") else time(9, 0),
            )
            durasi = int(item.get("durasi", 60))
            jam_awal = None
            jam_akhir = None
        else:
            col7, col8 = st.columns(2)
            jam_awal = col7.time_input(
                "Boleh mulai dari",
                value=_waktu(item["jam_awal"])
                if item.get("jam_awal") else time(7, 0),
            )
            jam_akhir = col8.time_input(
                "Batas waktu selesai",
                value=_waktu(item["jam_akhir"])
                if item.get("jam_akhir") else time(21, 0),
            )
            durasi = st.number_input(
                "Durasi (menit)",
                min_value=15,
                max_value=1440,
                value=int(item.get("durasi", 60)),
                step=15,
            )
            jam_mulai = None
            jam_selesai = None

        catatan = st.text_area(
            "Catatan (opsional)",
            value=item.get("catatan", ""),
        )

        b1, b2 = st.columns(2)
        simpan = b1.form_submit_button(
            "Simpan Perubahan",
            type="primary",
            use_container_width=True,
        )
        batal = b2.form_submit_button(
            "Batal",
            use_container_width=True,
        )

        if batal:
            st.session_state["item_edit"] = None
            st.rerun()

        if not simpan:
            return

        nama = nama.strip()
        if not nama:
            st.error("Nama kegiatan wajib diisi.")
            return

        if tanggal_selesai < tanggal_mulai:
            st.error("Tanggal selesai tidak boleh sebelum tanggal mulai.")
            return

        if berulang and not hari:
            st.error("Pilih minimal satu hari kegiatan.")
            return

        if jenis == "Tetap" and jam_selesai <= jam_mulai:
            st.error("Jam selesai harus setelah jam mulai.")
            return

        if jenis == "Fleksibel" and jam_akhir <= jam_awal:
            st.error("Batas waktu harus setelah waktu mulai.")
            return

        if any(
            other["id"] != item["id"]
            and other.get("nama", "").casefold() == nama.casefold()
            for other in data["activities"]
        ):
            st.error("Nama kegiatan sudah digunakan.")
            return

        item.update({
            "nama": nama,
            "kategori": kategori,
            "jenis_waktu": jenis,
            "prioritas": prioritas,
            "tag": tag,
            "tanggal_mulai": tanggal_mulai.isoformat(),
            "tanggal_selesai": tanggal_selesai.isoformat(),
            "berulang": berulang,
            "hari": hari if berulang else [],
            "durasi": int(durasi),
            "jam_mulai": jam_mulai.strftime("%H:%M") if jam_mulai else None,
            "jam_selesai": jam_selesai.strftime("%H:%M") if jam_selesai else None,
            "jam_awal": jam_awal.strftime("%H:%M") if jam_awal else None,
            "jam_akhir": jam_akhir.strftime("%H:%M") if jam_akhir else None,
            "catatan": catatan.strip(),
        })

        _simpan(data)
        st.session_state["item_edit"] = None
        st.success("Kegiatan berhasil diperbarui.")
        st.rerun()


def _form_edit_tugas(data, item):
    mata_kuliah = sorted({
        mk.get("nama", "")
        for mk in data["mata_kuliah"]
        if mk.get("nama")
    })
    opsi_mk = ["Umum"] + mata_kuliah

    with st.form(f"form_edit_tugas_{item['id']}", clear_on_submit=False):
        st.caption(f"Mengedit tugas: **{item['nama']}**")

        nama = st.text_input("Nama tugas", value=item.get("nama", ""))
        mk = st.selectbox(
            "Mata kuliah",
            opsi_mk,
            index=opsi_mk.index(item["mata_kuliah"])
            if item.get("mata_kuliah") in opsi_mk else 0,
        )

        col1, col2 = st.columns(2)
        tenggat = col1.date_input(
            "Deadline",
            value=date.fromisoformat(item["tenggat"]),
        )
        opsi_prio = ["Rendah", "Sedang", "Tinggi"]
        prioritas = col2.selectbox(
            "Prioritas",
            opsi_prio,
            index=opsi_prio.index(item["prioritas"])
            if item.get("prioritas") in opsi_prio else 1,
        )

        opsi_status = ["Belum selesai", "Selesai"]
        status = st.selectbox(
            "Status",
            opsi_status,
            index=opsi_status.index(item["status"])
            if item.get("status") in opsi_status else 0,
        )

        tag = st.text_input(
            "Tag tugas",
            value=item.get("tag", "Tugas"),
        ).strip() or "Tugas"

        catatan = st.text_area(
            "Catatan (opsional)",
            value=item.get("catatan", ""),
        )

        b1, b2 = st.columns(2)
        simpan = b1.form_submit_button(
            "Simpan Perubahan",
            type="primary",
            use_container_width=True,
        )
        batal = b2.form_submit_button(
            "Batal",
            use_container_width=True,
        )

        if batal:
            st.session_state["item_edit"] = None
            st.rerun()

        if not simpan:
            return

        if not nama.strip():
            st.error("Nama tugas wajib diisi.")
            return

        item.update({
            "nama": nama.strip(),
            "mata_kuliah": mk,
            "tenggat": tenggat.isoformat(),
            "prioritas": prioritas,
            "status": status,
            "tag": tag,
            "catatan": catatan.strip(),
        })

        _simpan(data)
        st.session_state["item_edit"] = None
        st.success("Tugas berhasil diperbarui.")
        st.rerun()


def _daftar_berdasarkan_tag(data):
    st.markdown("#### Kegiatan & Tugas")

    semua_tag = sorted({
        item.get("tag", "Lainnya")
        for item in data["activities"] + data["tugas"]
    })

    if not semua_tag:
        st.info("Belum ada kegiatan atau tugas.")
        return

    filter_tag = st.multiselect(
        "Filter tag",
        semua_tag,
        default=semua_tag,
        key="filter_tag_dashboard",
    )

    gabungan = []

    for item in data["activities"]:
        if item.get("status") != "Aktif":
            continue

        tag = item.get("tag", "Lainnya")

        if tag not in filter_tag:
            continue

        gabungan.append({
            "id": item["id"],
            "nama": item["nama"],
            "tag": tag,
            "jenis": "Kegiatan",
            "detail": item.get("tanggal_mulai", ""),
            "status": item.get("status", "Aktif"),
            "ref": item,
        })

    for item in data["tugas"]:
        tag = item.get("tag", "Tugas")

        if tag not in filter_tag:
            continue

        gabungan.append({
            "id": item["id"],
            "nama": item["nama"],
            "tag": tag,
            "jenis": "Tugas",
            "detail": item.get("tenggat", ""),
            "status": item.get("status", "Belum selesai"),
            "ref": item,
        })

    if not gabungan:
        st.info("Tidak ada item untuk tag yang dipilih.")
        return

    sedang_edit = st.session_state.get("item_edit")

    for tag in filter_tag:
        item_tag = [
            item for item in gabungan
            if item["tag"] == tag
        ]

        if not item_tag:
            continue

        with st.expander(
            f"{tag} · {len(item_tag)} item",
            expanded=True,
        ):
            for item in item_tag:
                col1, col_done, col_edit, col_del = st.columns(
                    [3.2, 0.7, 0.7, 0.7],
                    vertical_alignment="center",
                )

                col1.markdown(f"**{item['nama']}**")
                col1.caption(
                    f"{item['jenis']} · {item['detail']} · {item['status']}"
                )

                if item["jenis"] == "Tugas":
                    if item["status"] != "Selesai":
                        if col_done.button(
                            "✓",
                            key=f"selesai_{item['id']}",
                            help="Tandai selesai",
                            use_container_width=True,
                        ):
                            item["ref"]["status"] = "Selesai"
                            _simpan(data)
                            st.rerun()
                    else:
                        col_done.write("✅")

                if col_edit.button(
                    "✏️",
                    key=f"edit_{item['jenis']}_{item['id']}",
                    help="Edit",
                    use_container_width=True,
                ):
                    target = (item["jenis"], item["id"])
                    st.session_state["item_edit"] = (
                        None if sedang_edit == target else target
                    )
                    st.rerun()

                if col_del.button(
                    "🗑️",
                    key=f"hapus_{item['jenis']}_{item['id']}",
                    help="Hapus",
                    use_container_width=True,
                ):
                    if item["jenis"] == "Kegiatan":
                        data["activities"] = [
                            a for a in data["activities"]
                            if a["id"] != item["id"]
                        ]
                    else:
                        data["tugas"] = [
                            t for t in data["tugas"]
                            if t["id"] != item["id"]
                        ]

                    if sedang_edit == (item["jenis"], item["id"]):
                        st.session_state["item_edit"] = None

                    _simpan(data)
                    st.rerun()

                if sedang_edit == (item["jenis"], item["id"]):
                    if item["jenis"] == "Kegiatan":
                        _form_edit_kegiatan(data, item["ref"])
                    else:
                        _form_edit_tugas(data, item["ref"])

                st.divider()


def render_activity_manager(data):
    data = _inisialisasi(data)

    st.markdown("### Kelola Aktivitas")
    st.caption("Tambahkan dan atur kegiatan serta tugasmu.")

    panel = st.session_state.get("panel_tambah")

    if st.button(
        "＋ Tambah Kegiatan",
        type="primary" if panel == "kegiatan" else "secondary",
        use_container_width=True,
        key="tombol_tambah_kegiatan",
    ):
        st.session_state["panel_tambah"] = (
            None if panel == "kegiatan" else "kegiatan"
        )
        st.rerun()

    if st.button(
        "＋ Tambah Tugas",
        type="primary" if panel == "tugas" else "secondary",
        use_container_width=True,
        key="tombol_tambah_tugas",
    ):
        st.session_state["panel_tambah"] = (
            None if panel == "tugas" else "tugas"
        )
        st.rerun()

    panel = st.session_state.get("panel_tambah")

    if panel == "kegiatan":
        st.divider()
        st.markdown("#### Form Kegiatan")
        _form_kegiatan(data)

    elif panel == "tugas":
        st.divider()
        st.markdown("#### Form Tugas")
        _form_tugas(data)

    st.divider()
    _daftar_berdasarkan_tag(data)
