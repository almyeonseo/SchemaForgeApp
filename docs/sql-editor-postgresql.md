# 4. SQL 편집기: PostgreSQL 편집기

[목차](README.md) · 이전: [4.11 MariaDB·MySQL 편집기](sql-editor-dbms.md) · 다음: [4.13 Oracle 편집기](sql-editor-oracle.md)

이 장의 단축키는 Windows·Linux 기준으로 적고 괄호에 macOS 키를 붙입니다. 전체 표는 [5.2 단축키](shortcuts.md#52-단축키)에 있습니다.

- [4.1 열기](sql-editor.md#41-열기)
- [4.2 실행하기](sql-editor-run.md#42-실행하기)
- [4.3 예상 규모 줄](sql-editor-estimate.md#43-예상-규모-줄)
- [4.4 결과 보기](sql-editor-results.md#44-결과-보기)
- [4.5 결과 다루기](sql-editor-handling.md#45-결과-다루기)
- [4.6 정렬·거르기·열 정리](sql-editor-arrange.md#46-정렬거르기열-정리)
- [4.7 결과 저장](sql-editor-save.md#47-결과-저장)
- [4.8 편집 기능](sql-editor-editing.md#48-편집-기능)
- [4.9 개체와 코멘트 연결](sql-editor-objects.md#49-개체와-코멘트-연결)
- [4.10 파일로 저장·지난 탭](sql-editor-files.md#410-파일로-저장지난-탭)
- [4.11 MariaDB·MySQL 편집기](sql-editor-dbms.md#411-mariadbmysql-편집기)
- [4.12 PostgreSQL 편집기](#412-postgresql-편집기)
- [4.13 Oracle 편집기](sql-editor-oracle.md#413-oracle-편집기)

## 4.12 PostgreSQL 편집기

PostgreSQL 연결에서도 같은 편집기를 씁니다. 기본은 [4.11](sql-editor-dbms.md#411-mariadbmysql-편집기)처럼 조회만 합니다. SQL Server 연결과 다른 점은 다음과 같습니다.

- 조회 전용 탭에서 쓰기·DDL·`COMMENT`는 서버가 거부하고 `조회 전용 연결이라 쓰기·DDL·COMMENT는 실행하지 않았습니다.`가 보입니다.
- 조회 전용 탭의 위 줄은 `조회 전용 — 쓰기·DDL·COMMENT는 서버가 막습니다.`이고, `쓰기 허용`을 켜면 `쓰기 허용 — 실패하면 DDL까지 모두 롤백합니다(SQL 안의 COMMIT 제외)`로 바뀝니다.
- `쓰기 허용`을 켜면 SQL 전체를 트랜잭션으로 감싸 성공하면 커밋, 실패하면 **DDL까지 모두 되돌립니다.** SQL 안의 `COMMIT`·`ROLLBACK`이 트랜잭션을 끝냈으면 그 사실을 알립니다.
- 지연 제약 위반처럼 서버가 마지막 커밋을 거부하면 `트랜잭션은 롤백되었습니다.`와 거부 사유가 보입니다.
- `VACUUM`·`CREATE INDEX CONCURRENTLY`처럼 트랜잭션 안에서 쓸 수 없는 문장은 실행하지 않습니다.
- 이름은 큰따옴표(`"스키마"."표"`)로 감싸고, `$$ … $$`·`$body$ … $body$`는 함수 본문 문자열입니다. 구문 강조와 괄호 짝이 이 규칙을 따릅니다.
- `;`로 이은 여러 문장을 한 번에 보냅니다. 오류가 난 줄은 그 줄이 하나로 정해질 때만 칠합니다. 같은 문장이 둘이거나 실행 중 오류(`1/0` 등)는 메시지만 보입니다.
- 드라이버가 읽지 못하는 형식(`regclass` 등)은 그 칸만 `::text로 바꿔 조회하세요`라는 안내로 채웁니다. 배열은 `{1,2}`로 보입니다. 앱을 켜 둔 채 만든 열거형·도메인도 다음 실행부터 값이 보입니다. 직접 만든 복합 타입은 안내 문구로 남습니다.
- 값은 서버 표기를 따릅니다. 무한 날짜는 `infinity`·`-infinity`이고, `timestamptz`는 이 PC의 시간대로 바꿔 `2024-03-02 10:00:00 +09:00`처럼 보입니다. 하루를 넘는 `interval`은 `2 days 03:04:05`처럼 보입니다. 돌려줄 값이 없는 함수(`void`)의 칸은 빈칸입니다.
- `정의 열기`는 뷰·구체화 뷰·함수·프로시저를 읽기 전용 정의 문서로 엽니다. 테이블은 `CREATE TABLE` 문을 주는 서버 기능이 없어 상태바에 이유만 보입니다.
- `실행문 만들기`는 프로시저를 `CALL "스키마"."이름"(NULL::integer, …);`처럼 형식을 붙여 채우고, 함수는 `SELECT`로 채웁니다.
- `상위 1000개 행 선택 ▸ 모든 컬럼 (*)`은 `SELECT * FROM "스키마"."표" LIMIT 1000;`을 채웁니다.
