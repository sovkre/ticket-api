import concurrent.futures
import urllib.request

URL = "http://127.0.0.1:8000/buy"

def buy_once(_):
    req = urllib.request.Request(URL, method="POST")
    with urllib.request.urlopen(req) as res:
        return res.read().decode("utf-8")

# 스레드 50개가 동시에 /buy 요청 50번 발사!
with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
    results = list(executor.map(buy_once, range(50)))

success_count = sum(1 for r in results if "구매 성공" in r)
print(f"총 요청: 50명")
print(f"구매 성공한 사람 수: {success_count}명")