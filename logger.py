import html
import logging
import os
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler

UZB_TZ = timezone(timedelta(hours=5))
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot_logs.log")


class UzbFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None):
        dt = datetime.fromtimestamp(record.created, UZB_TZ)
        return dt.strftime(datefmt or "%Y-%m-%d %H:%M:%S")


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("SaroylarJangi")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        fmt = UzbFormatter("%(asctime)s | %(levelname)-7s | %(message)s", "%Y-%m-%d %H:%M:%S")
        fh = RotatingFileHandler(LOG_FILE, maxBytes=5_000_000, backupCount=3, encoding="utf-8")
        fh.setFormatter(fmt)
        sh = logging.StreamHandler()
        sh.setFormatter(fmt)
        logger.addHandler(fh)
        logger.addHandler(sh)
    return logger


def get_recent_logs(limit: int = 20, level_filter: str | None = None) -> str:
    if not os.path.exists(LOG_FILE):
        return "📜 Log fayli hali yaratilmagan."
    with open(LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    if level_filter:
        lines = [ln for ln in lines if f"| {level_filter}" in ln]
    recent = lines[-limit:]
    if not recent:
        return f"📜 '{level_filter}' bo'yicha loglar topilmadi."
    escaped = html.escape("".join(recent))
    return escaped[-3400:]


def clear_logs():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("")


game_log = setup_logger()
