"""Метка «поколения» сессий (файл рядом с базой, обычно data/boot.epoch).

Замечание «сайт после перезапуска не требует повторного логина» решается так:
сессия подписана стабильным SECRET_KEY, поэтому сама по себе переживает
рестарт. Чтобы вход закрывался при каждом запуске сервера, сессия метается
номером поколения, а поколение меняется один раз на старт сервера:

  * gunicorn — хук when_ready в gunicorn.conf.py (мастер, до fork'ов);
  * python app.py — прямо перед запуском dev-сервера (конец app.py).

Рабочие процессы читают одно и то же значение после старта мастера, поэтому
с несколькими worker'ами вход работает. Отключается переменной
SESSION_INVALIDATE_ON_RESTART=0 в .env.
"""
import os
import secrets

import config

_CURRENT = None


def _path():
    return os.path.join(os.path.dirname(config.DB_PATH) or ".", "boot.epoch")


def rotate():
    """Новое поколение. Вызывается один раз на запуск сервера."""
    global _CURRENT
    try:
        os.makedirs(os.path.dirname(_path()), exist_ok=True)
        value = secrets.token_hex(16)
        tmp = _path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(value)
        os.replace(tmp, _path())
        _CURRENT = value
    except OSError:
        _CURRENT = ""  # файл не пишется — проверку отключаем (см. auth.py)


def current():
    """Текущее поколение (кэшируется в памяти процесса)."""
    global _CURRENT
    if _CURRENT is None:
        try:
            with open(_path(), encoding="utf-8") as fh:
                _CURRENT = fh.read().strip()
        except OSError:
            _CURRENT = ""
    return _CURRENT
