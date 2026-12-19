# 선착순 티켓 예매 백엔드 서버 (FastAPI)

운영체제(OS)에서 배운 동시성 제어 개념을 실제 백엔드 서버와 데이터베이스에 적용해 본 첫 토이 프로젝트입니다.

## 핵심 기능 및 트러블슈팅
1. **기본 API 구현**: `GET /tickets` (재고 조회), `POST /buy` (구매), `POST /reset` (초기화)
2. **동시성 버그 재현**: `test_attack.py`로 50개 스레드 동시 요청 시, 티켓 10장 중 **40명이 구매 성공(오버셀링)**하는 Race Condition 재현
3. **1차 해결 (OS 락)**: `threading.Lock`으로 임계 구역 보호 → 정확히 10명만 구매 성공
4. **2차 해결 (DB 영구 저장 및 원자적 연산)**: SQLite 도입 및 `WHERE id = 1 AND remaining > 0` 조건부 `UPDATE`로 서버 재시작 후에도 데이터 유지 및 동시성 제어 완료

## 실행 방법
```bash
python3 -m venv venv
source venv/bin/activate
pip install "fastapi[standard]"
fastapi dev main.py