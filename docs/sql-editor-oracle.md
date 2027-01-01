# 4. SQL 편집기: Oracle 연결

[목차](README.md) · 이전: [4.12 PostgreSQL 연결](sql-editor-postgresql.md) · 다음: [5.1 설정](settings-shortcuts.md)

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
- [4.11 MariaDB·MySQL 연결](sql-editor-dbms.md#411-mariadbmysql-연결)
- [4.12 PostgreSQL 연결](sql-editor-postgresql.md#412-postgresql-연결)
- [4.13 Oracle 연결](#413-oracle-연결)

## 4.13 Oracle 연결

Oracle 연결에서도 같은 편집기를 씁니다. SQL Server 연결과 다른 점은 다음과 같습니다.

![Oracle 편집기: 조회 전용 탭에서 q'[…]' 문자열과 FETCH FIRST를 쓴 조회를 실행한 모습](../images/sql-editor-oracle.png)

### 기본은 조회만 합니다

실행할 때마다 세션과 트랜잭션을 함께 읽기 전용으로 엽니다. `INSERT`·`UPDATE`·`DELETE`, `CREATE`·`DROP` 같은 DDL, SQL 안의 `COMMIT`까지 서버가 거부하고
메시지 탭에 `조회 전용 연결이라 쓰기·DDL·COMMIT은 실행하지 않았습니다.`가 보입니다. 쓰기가 들어 있는 프로시저를 실행해도 같습니다. 실행 전 규모 확인은 없습니다.

### 쓰기 허용

탭 툴바의 `쓰기 허용`을 켜면 그 탭에서 쓰기와 DDL을 실행합니다. 성공하면 커밋하고 실패·중단하면 롤백합니다. 지연 제약 위반처럼 서버가 마지막 커밋을 거부하면 거부 사유가 함께 보입니다.

> [!WARNING]
> **DDL과 SQL 안의 `COMMIT`은 그 앞의 쓰기까지 바로 반영합니다.** 그 뒤에 실패하면 앞부분은 되돌릴 수 없고 메시지 탭에 그 사실을 알립니다.

### 여러 문장과 PL/SQL 블록

- `;`로 이은 여러 문장을 차례로 실행하고 결과 집합마다 결과 탭이 생깁니다.
- `DECLARE`·`BEGIN`이나 `CREATE OR REPLACE PROCEDURE·FUNCTION·PACKAGE·TRIGGER`로 시작하는 블록은 `/`만 있는 줄까지 한 문장입니다. 앞에 이름표(`<<outer>>`)가 붙어도 같습니다. 본문 안의 `;`에서 끊지 않습니다.
- 컴파일 오류가 있는 프로시저·함수·뷰를 만들면 개체는 만들어지지만 쓸 수 없는 상태로 남습니다. 상태바에 경고가 나오고 `메시지` 탭에 서버 알림이 보입니다.
- PL/SQL 블록을 실행하는 동안에는 서버가 `중단`을 늦게 받습니다. 몇 초 더 걸리거나 그 호출이 끝나야 멈출 수 있습니다. 멈춘 뒤에는 똑같이 되돌립니다.
- 문장이 실패하면 서버가 알려 준 오류 위치의 줄을 칠합니다. 위치가 없으면(실행 중 오류 대부분) 그 문장의 첫 줄을 칠합니다.

### 문법

- 이름은 큰따옴표(`"SCHEMA"."TABLE"`)로 감싸고, `V$SESSION`처럼 `$`·`#`가 든 이름도 한 이름으로 읽습니다.
- 문자열은 작은따옴표이고 `q'[…]'` 같은 대체 따옴표도 씁니다. 역슬래시는 이스케이프가 아닙니다.
- `--`·`/* */`가 주석입니다. 구문 강조, 괄호 짝, 접기가 이 규칙을 따릅니다.

### 결과 칸

- 28자리를 넘는 수(`1/3` 같은 계산 값 포함)는 서버 값 그대로의 글자로 보입니다. Excel로 저장하면 그 칸은 글자로 들어갑니다.
- `INTERVAL YEAR TO MONTH`는 `+01-02`처럼, 하루를 넘는 `INTERVAL DAY TO SECOND`는 `+01 02:03:04.5`처럼 보입니다.
- 기원전 날짜, 컬렉션·개체 타입, `BFILE`은 그 칸만 `(읽을 수 없는 형식 …: TO_CHAR 등으로 바꿔 조회하세요)`로 채우고 나머지는 보입니다.
- `DBMS_OUTPUT` 메시지는 보이지 않습니다.

### 트리에서 채우는 문장

| 메뉴 | 채워지는 모양 |
|---|---|
| `상위 1000개 행 선택 ▸ 모든 컬럼 (*)` | `SELECT * FROM "스키마"."표" FETCH FIRST 1000 ROWS ONLY;` |
| `실행문 만들기`(프로시저) | `BEGIN "스키마"."이름"(인자 => NULL, …); END;` 블록. OUT·IN OUT 인자는 `DECLARE`한 변수로 넘깁니다 |
| `실행문 만들기`(함수) | `SELECT "스키마"."이름"(인자 => NULL) FROM SYS.DUAL;` |

기본 스키마에 고른 스키마와 이름이 같은 패키지·타입·동의어가 있으면 다른 루틴이 실행될 수 있어, `실행문 만들기`는 탭을 열지 않고 상태바에 알립니다.

### 정의 열기

테이블·뷰·구체화 뷰·프로시저·함수의 정의를 실행할 수 없는 읽기 전용 문서로 엽니다. 테이블은 `CREATE TABLE` 문과 `COMMENT` 문이 함께 보이며,
자기 스키마의 테이블이 아니면 `SELECT_CATALOG_ROLE` 권한이 있어야 합니다.
