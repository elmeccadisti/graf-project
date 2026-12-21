import json

from streamlit_local_storage import LocalStorage


STORAGE_KEY = "schedulify_academic_planner_v1"


def simpan_data(data):
    """
    Menyimpan data Academic Planner ke Local Storage browser.
    Data disimpan sebagai JSON.
    """
    local_storage = LocalStorage()

    try:
        data_json = json.dumps(data, ensure_ascii=False)
        local_storage.setItem(STORAGE_KEY, data_json)
        return True
    except (TypeError, ValueError):
        return False


def baca_data():
    """
    Membaca data Academic Planner dari Local Storage browser.
    Mengembalikan None jika belum ada data atau formatnya tidak valid.
    """
    local_storage = LocalStorage()

    try:
        data_json = local_storage.getItem(STORAGE_KEY)

        if data_json is None:
            return None

        if isinstance(data_json, dict):
            return data_json

        return json.loads(data_json)

    except (TypeError, ValueError, json.JSONDecodeError):
        return None