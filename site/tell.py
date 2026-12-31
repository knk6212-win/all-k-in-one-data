#!/usr/bin/env python3
"""바뀐 쪽을 빙 같은 검색 회사에 알린다(IndexNow). main에 올라간 뒤 GitHub Actions가 부른다.

사용: python3 site/tell.py 앞의_커밋 지금의_커밋 [--dry]
1. 두 판의 홈페이지를 만들어 달라진 쪽을 찾는다. 앞의 판을 만들 수 없으면 모든 쪽으로 본다.
2. 새 판이 인터넷에 올라올 때까지 기다린다. 올라간 판은 version.txt에 적혀 있다.
3. 달라진 쪽의 주소만 보낸다. 보내는 것은 우리 홈페이지의 주소뿐이다.
--dry를 붙이면 달라진 쪽만 적고 끝난다. 구글은 이 방법을 쓰지 않으므로 서치 콘솔에 사이트 지도를 따로 넣는다.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import BASE, INDEXNOW  # noqa: E402

WAIT, STEP = 15 * 60, 20


def git(*words):
    return subprocess.run(["git", "-C", str(HERE.parent), *words], capture_output=True, text=True)


def pages(commit, folder):
    """그 판의 {주소: 내용}. 파일의 내용이 바뀌면 붙는 ?v= 표시는 떼고 본다. 만들 수 없으면 None"""
    if git("worktree", "add", "--detach", str(folder), commit).returncode:
        return None
    try:
        if subprocess.run([sys.executable, "site/build.py"], cwd=folder, capture_output=True).returncode:
            return None
        dist = folder / "site/dist"
        known = re.findall("<loc>(.*?)</loc>", (dist / "sitemap.xml").read_text(encoding="utf-8"))
        return {u: re.sub(r"\?v=[0-9a-f]{8}", "", (dist / urllib.parse.urlparse(u).path.lstrip("/") / "index.html").read_text(encoding="utf-8")) for u in known}
    finally:
        git("worktree", "remove", "--force", str(folder))


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": f"all-k-in-one ({BASE}/about/)", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(ask, timeout=20) as r:
        return r.read().decode("utf-8").strip()


def is_up(now):
    """지금의 판이나 그 뒤의 판이 올라왔는가. 모르는 커밋이면 뒤에 올린 것이다."""
    try:
        up = get(f"{BASE}/version.txt?t={int(time.time())}")
    except (urllib.error.URLError, TimeoutError):
        return False
    return bool(re.fullmatch("[0-9a-f]{40}", up)) and (up == now or git("cat-file", "-e", up).returncode != 0)


def main():
    before, now = sys.argv[1], git("rev-parse", sys.argv[2]).stdout.strip()
    with tempfile.TemporaryDirectory() as t:
        new = pages(now, pathlib.Path(t) / "new")
        if new is None:
            sys.exit("홈페이지를 만들지 못해 알리지 않았습니다.")
        old = pages(before, pathlib.Path(t) / "old") or {}
    changed = sorted(u for u in new if old.get(u) != new[u]) + sorted(u for u in old if u not in new)
    print(f"모두 {len(new)}쪽 가운데 {len(changed)}쪽이 달라졌습니다.")
    if "--dry" in sys.argv or not changed:
        print("\n".join(changed[:12]))
        return
    end = time.time() + WAIT
    while not is_up(now):
        if time.time() > end:
            print("새 판이 올라오지 않아 알리지 않았습니다. Cloudflare Pages를 보세요.")
            return
        time.sleep(STEP)
    body = {"host": urllib.parse.urlparse(BASE).hostname, "key": INDEXNOW, "keyLocation": f"{BASE}/{INDEXNOW}.txt", "urlList": changed}
    ask = urllib.request.Request("https://api.indexnow.org/indexnow", json.dumps(body).encode(), {"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(ask, timeout=30) as r:
        print(f"{len(changed)}쪽을 알렸습니다. 답 {r.status}")


if __name__ == "__main__":
    main()
