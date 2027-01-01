# 6. 문제 해결

[목차](README.md) · 이전: [5.2 단축키](shortcuts.md) · 다음: [6.2 DB 탐색기](troubleshooting-explorer.md)

- [6.1 설치와 연결](#61-설치와-연결)
- [6.2 DB 탐색기](troubleshooting-explorer.md#62-db-탐색기)
- [6.3 코멘트 입력과 저장](troubleshooting-editing.md#63-코멘트-입력과-저장)
- [6.4 SQL 편집기](troubleshooting-sql.md#64-sql-편집기)
- [6.5 업데이트](troubleshooting-info.md#65-업데이트)
- [6.6 데이터 저장 위치](troubleshooting-data.md#66-데이터-저장-위치)
- [6.7 오류 로그](troubleshooting-log.md#67-오류-로그)
- [6.8 지원하지 않는 것](troubleshooting-unsupported.md#68-지원하지-않는-것)
- [6.9 문의·버그 제보](troubleshooting-contact.md#69-문의버그-제보)

## 6.1 설치와 연결

### Windows에서 설치 파일을 실행하면 SmartScreen 경고가 뜹니다

서명하지 않은 설치 파일이라 뜨는 경고입니다. `추가 정보`를 누른 뒤 `실행`을 누르세요.

### macOS에서 앱이 열리지 않습니다

시스템 설정 > 개인정보 보호 및 보안에서 **그래도 열기**를 누르세요. zip을 받았다면 터미널 `unzip`이 아니라 Finder에서 풀어야 합니다.

### Linux에서 `Cannot mount AppImage` 오류가 나고 앱이 열리지 않습니다

PC에서 FUSE를 쓸 수 없으면 나는 오류입니다. 터미널에서 다음과 같이 실행하세요.

```bash
./SchemaForge-<버전>-x86_64.AppImage --appimage-extract-and-run
```

### 연결 테스트가 인증서 오류로 실패합니다

서버가 자체 서명 인증서를 씁니다. 연결 대화상자에서 **서버 인증서 신뢰**를 켜세요.

### MariaDB 연결 테스트가 TLS 오류로 실패합니다

MariaDB 연결은 항상 암호화합니다. 서버에 TLS가 켜져 있지 않으면 연결하지 못하니 DB 관리자에게 TLS 설정을 요청하세요. 서버가 자체 서명
인증서를 쓰면 **서버 인증서 신뢰**를 켜세요.

서버에 TLS가 꺼져 있으면 MariaDB·MySQL 모두 오류 뒤에 `서버에서 SSL을 켜야 붙습니다. …`가 붙습니다.

### MySQL 연결 테스트가 인증서 오류로 실패합니다

서버가 자체적으로 만든 인증서를 쓰고 있습니다. 연결 창의 `서버 인증서 신뢰`를 켜고 다시 테스트하세요.

### PostgreSQL 연결 테스트가 `서버에서 SSL을 켜야 붙습니다`로 실패합니다

이 앱은 암호화 없이 연결하지 않습니다. DB 관리자에게 서버의 SSL 설정을 요청하세요.

### 인증서 오류 안내에 `비밀번호를 평문으로 받는 서버(LDAP 등)라면 신뢰를 켜지 말라`고 나옵니다

신뢰를 켜면 서버가 진짜인지 확인하지 않으므로 앱은 평문 비밀번호를 보내지 않습니다. 그런 서버라면 신뢰를 끈 채 서버 인증서를 이 PC에 등록하세요.

### MariaDB 연결에서 저장 프로시저·함수 폴더가 비어 있습니다

계정에 그 DB의 `EXECUTE` 권한이 없습니다. MariaDB는 `SELECT`만 있는 계정에 루틴을 보여 주지 않습니다. DB 관리자에게 `EXECUTE` 권한을 요청하세요.

### Oracle 연결에서 저장 프로시저·함수 폴더가 비어 있습니다

다른 스키마의 프로시저·함수는 그 루틴의 `EXECUTE` 권한이 있어야 보입니다. DB 관리자에게 권한을 요청하세요.
