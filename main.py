from fastapi import FastAPI
import sqlite3

app = FastAPI(title="내 첫 선착순 티켓 예매 서버 (DB 버전)")
DB_FILE = "tickets.db"

# 1. 서버가 켜질 때 DB 파일과 테이블 만들기 (없으면 생성)
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY,
            remaining INTEGER NOT NULL,
            sold INTEGER NOT NULL
        )
    """)
    # 처음 데이터가 없으면 10장 / 판매 0장으로 세팅
    cur.execute("SELECT COUNT(*) FROM stock WHERE id = 1")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO stock (id, remaining, sold) VALUES (1, 10, 0)")
    conn.commit()
    conn.close()

init_db()

@app.get("/tickets", summary="남은 티켓 조회 (DB)")
def get_tickets():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT remaining, sold FROM stock WHERE id = 1")
    remaining, sold = cur.fetchone()
    conn.close()
    return {"남은_티켓": remaining, "팔린_티켓": sold}

@app.post("/buy", summary="티켓 1장 구매 (DB 트랜잭션 안전 버전)")
def buy_ticket():
    conn = sqlite3.connect(DB_FILE, timeout=10.0)  # 동시 요청 시 최대 10초 대기
    cur = conn.cursor()
    try:
        # 핵심: 남은 티켓이 0보다 클 때만 한 번에 깎음 (Atomic Update)
        cur.execute("""
            UPDATE stock
            SET remaining = remaining - 1,
                sold = sold + 1
            WHERE id = 1 AND remaining > 0
        """)
        conn.commit()

        # 실제로 수정된 줄(row)이 있으면 구매 성공, 없으면 매진!
        if cur.rowcount == 1:
            cur.execute("SELECT remaining, sold FROM stock WHERE id = 1")
            remaining, sold = cur.fetchone()
            return {"결과": "구매 성공!", "남은_티켓": remaining, "팔린_티켓": sold}
        else:
            return {"결과": "매진되었습니다.", "남은_티켓": 0}
    finally:
        conn.close()

@app.post("/reset", summary="테스트용 초기화 (10장으로 리셋)")
def reset_tickets():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("UPDATE stock SET remaining = 10, sold = 0 WHERE id = 1")
    conn.commit()
    conn.close()
    return {"결과": "티켓이 10장으로 초기화되었습니다."}
