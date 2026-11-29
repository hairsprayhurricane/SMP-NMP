"""Конфиг Gunicorn для СМП/НМП.

Боевой запуск:

    gunicorn -c gunicorn.conf.py -w 2 -b 0.0.0.0:8000 app:app

when_ready выполняется в мастере до fork'а рабочих процессов и «проворачивает»
метку поколения сессий (data/boot.epoch): все входы, выданные до этого запуска
сервера, перестают действовать (замечание «сайт после перезапуска не должен
сохранять вход»). Отключается SESSION_INVALIDATE_ON_RESTART=0 в .env.
"""
import boot_epoch


def when_ready(server):
    boot_epoch.rotate()
