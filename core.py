from contextlib import contextmanager, closing
import sqlite3
import pathlib
import os
import json
import urllib.request
import datetime
import ast
import operator
import shutil

ROOT = pathlib.Path(
    os.getenv('LOCALAPPDATA', str(pathlib.Path.home()))
) / 'Nexorium' / 'Genesis'


class Memory:
    def __init__(self, path=None):
        self.path = path or ROOT / 'memory.db'
        pathlib.Path(self.path).parent.mkdir(
            parents=True, exist_ok=True
        )

        with self.db() as c:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS chats(
                    id INTEGER PRIMARY KEY,
                    title TEXT
                );

                CREATE TABLE IF NOT EXISTS messages(
                    id INTEGER PRIMARY KEY,
                    chat INTEGER,
                    role TEXT,
                    content TEXT
                );

                CREATE TABLE IF NOT EXISTS facts(
                    id INTEGER PRIMARY KEY,
                    content TEXT
                );
            """)

    @contextmanager
    def db(self):
        with closing(sqlite3.connect(self.path)) as c:
            with c:
                yield c

    def new(self, title='Nova conversa'):
        with self.db() as c:
            return c.execute(
                'INSERT INTO chats(title) VALUES(?)',
                (title,)
            ).lastrowid

    def chats(self):
        with self.db() as c:
            return c.execute(
                'SELECT id,title FROM chats ORDER BY id DESC'
            ).fetchall()

    def rename(self, i, title):
        with self.db() as c:
            c.execute(
                'UPDATE chats SET title=? WHERE id=?',
                (title, i)
            )

    def delete(self, i):
        with self.db() as c:
            c.execute(
                'DELETE FROM messages WHERE chat=?',
                (i,)
            )
            c.execute(
                'DELETE FROM chats WHERE id=?',
                (i,)
            )

    def add(self, i, role, content):
        with self.db() as c:
            c.execute(
                'INSERT INTO messages(chat,role,content) VALUES(?,?,?)',
                (i, role, content)
            )

    def history(self, i, limit=100):
        with self.db() as c:
            rows = c.execute(
                'SELECT role,content FROM messages '
                'WHERE chat=? ORDER BY id DESC LIMIT ?',
                (i, limit)
            ).fetchall()

            return [
                dict(role=r, content=t)
                for r, t in reversed(rows)
            ]

    def facts(self):
        with self.db() as c:
            return c.execute(
                'SELECT id,content FROM facts'
            ).fetchall()

    def save_fact(self, t):
        with self.db() as c:
            c.execute(
                'INSERT INTO facts(content) VALUES(?)',
                (t,)
            )

    def delete_fact(self, i):
        with self.db() as c:
            c.execute(
                'DELETE FROM facts WHERE id=?',
                (i,)
            )

    def backup(self, path):
        with self.db() as src:
            with closing(sqlite3.connect(path)) as dst:
                src.backup(dst)

                result = dst.execute(
                    'PRAGMA integrity_check'
                ).fetchone()[0]

                if result != 'ok':
                    raise RuntimeError('Backup inválido.')


def hardware():
    import psutil
    import platform
    import subprocess

    m = psutil.virtual_memory()

    disk_path = (
        ROOT.parent
        if ROOT.parent.exists()
        else pathlib.Path.home()
    )

    result = dict(
        os=platform.platform(),
        cpu=platform.processor(),
        threads=os.cpu_count(),
        ram=round(m.total / 2**30, 2),
        available=round(m.available / 2**30, 2),
        disk=round(
            shutil.disk_usage(disk_path).free / 2**30,
            2
        ),
        gpu='Não verificada'
    )

    if os.name == 'nt':
        try:
            result['gpu'] = subprocess.check_output(
                [
                    'powershell',
                    '-NoProfile',
                    '-Command',
                    'Get-CimInstance Win32_VideoController | '
                    'Select-Object Name,AdapterRAM | '
                    'ConvertTo-Json -Compress'
                ],
                timeout=12,
                creationflags=0x08000000
            ).decode(errors='replace')

        except Exception:
            pass

    return result


def profile(h, mode='auto'):
    if h['available'] < 4:
        raise RuntimeError(
            'RAM disponível insuficiente '
            '(mínimo conservador: 4 GiB).'
        )

    size = (
        '1.5B'
        if h['available'] < 10 or mode == 'eco'
        else '7B'
    )

    return dict(
        size=size,
        context=2048 if size == '1.5B' else 4096,
        threads=max(
            1,
            min(8, (h['threads'] or 2) // 2)
        )
    )


def stream(url, messages, stop):
    body = json.dumps(dict(
        messages=messages,
        stream=True,
        max_tokens=1024,
        temperature=0.6
    )).encode()

    request = urllib.request.Request(
        url + '/v1/chat/completions',
        data=body,
        headers={
            'Content-Type': 'application/json'
        }
    )

    with urllib.request.urlopen(
        request, timeout=60
    ) as r:
        for line in r:
            if stop.is_set():
                break

            if not line.startswith(b'data: '):
                continue

            data = line[6:].strip()

            if data == b'[DONE]':
                break

            yield json.loads(data)[
                'choices'
            ][0]['delta'].get('content') or ''
