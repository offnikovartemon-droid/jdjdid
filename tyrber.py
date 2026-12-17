#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VK domain setter.
6 потоков -> в каждом: запрос -> 0.5s -> запрос -> 0.5s ... бесконечно.
Никаких других пауз, никаких остановок по OK, никакой валидации.

pip install requests
python3 vk_domain_setter.py
"""

import sys
import time
import threading

import requests

API = "https://api.vk.com/method/groups.edit"
V = "5.199"

THREADS = 6      # 6 запросов за такт
DELAY = 0.5      # пауза между запросами внутри потока, сек


def mask(s):
    return (s[:6] + "..." + s[-4:]) if len(s) > 12 else "***"


def worker(num, token, group_id, domain, stop):
    s = requests.Session()
    n = 0
    while not stop.is_set():
        n += 1
        try:
            r = s.post(
                API,
                data={
                    "group_id": group_id,
                    "screen_name": domain,
                    "access_token": token,
                    "v": V,
                },
                timeout=15,
            )
            data = r.json()
            if "error" in data:
                e = data["error"]
                print("[%d] #%d ERR %s %s" % (num, n, e.get("error_code"), e.get("error_msg")), flush=True)
            else:
                print("[%d] #%d OK response=%s" % (num, n, data.get("response")), flush=True)
        except Exception as exc:
            print("[%d] #%d EXC %s: %s" % (num, n, type(exc).__name__, exc), flush=True)
        time.sleep(DELAY)


def main():
    print("Vk Token:", flush=True)
    token = sys.stdin.readline().strip()

    print("Group_id:", flush=True)
    group_id = sys.stdin.readline().strip()

    print("Id:", flush=True)
    domain = sys.stdin.readline().strip()

    print("", flush=True)
    print("token   : %s" % mask(token), flush=True)
    print("group_id: %s" % group_id, flush=True)
    print("id      : %s" % domain, flush=True)
    print("потоков : %d | пауза: %.1fs | ~%d req/s" % (THREADS, DELAY, int(THREADS / DELAY)), flush=True)
    print("", flush=True)

    stop = threading.Event()
    for i in range(THREADS):
        t = threading.Thread(target=worker, args=(i + 1, token, group_id, domain, stop), daemon=True)
        t.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        stop.set()
        print("\nостановлено", flush=True)


if __name__ == "__main__":
    main()
