def menit_ke_hhmm(menit: int) -> str:
    """570 -> '09:30'"""
    return f"{menit // 60:02d}:{menit % 60:02d}"