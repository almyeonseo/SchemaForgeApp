# 1. 시작하기

[목차](README.md) · 다음: [1.2 화면 구성](getting-started-screen.md)

- [1.1 설치](#11-설치)
- [1.2 화면 구성](getting-started-screen.md#12-화면-구성)
- [1.3 DB 연결 만들기](getting-started-connect.md#13-db-연결-만들기)
- [1.4 DB 탐색기 쓰기](getting-started-explorer.md#14-db-탐색기-쓰기)
- [1.5 연결 정리와 검색](getting-started-search.md#15-연결-정리와-검색)
- [1.6 MariaDB 연결](getting-started-dbms.md#16-mariadb-연결)
- [1.7 MySQL 연결](getting-started-mysql.md#17-mysql-연결)
- [1.8 PostgreSQL 연결](getting-started-postgresql-oracle.md#18-postgresql-연결)
- [1.9 Oracle 연결](getting-started-oracle.md#19-oracle-연결)

## 1.1 설치

[최신 릴리스](https://github.com/almyeonseo/SchemaForgeApp/releases/latest)의 **Assets**에서 OS에 맞는
파일을 받으세요. .NET 런타임이 들어 있어 따로 설치할 것이 없습니다.

| OS | 받을 파일 | 설치 |
|---|---|---|
| Windows (x64) | `SchemaForge-<버전>-win-x64-setup.exe` | 실행하면 관리자 권한 없이 설치되고 시작 메뉴에 등록됩니다. 제거는 설정 > 앱. 앱이 켜져 있으면 설치·제거가 파일을 지우기 전에 멈추고 앱을 닫으라고 알립니다 |
| macOS (Apple Silicon) | `SchemaForge-<버전>-osx-arm64.dmg` | dmg를 열어 앱을 Applications로 끌어 넣으세요 |
| macOS (Intel) | `SchemaForge-<버전>-osx-x64.dmg` | 위와 같습니다 |
| Linux (x64) | `SchemaForge-<버전>-x86_64.AppImage` | 실행 권한을 주고(`chmod +x`) 실행하세요 |

서명·공증하지 않은 앱이라 처음 실행할 때 Windows SmartScreen이나 macOS가 경고할 수 있습니다. 여는 법은 [6.1](troubleshooting.md#61-설치와-연결)에 있습니다.

설치 없이 쓰려면 같은 버전의 zip을 받으세요.

- **Windows zip**: 압축을 풀고 `SchemaForge.UI.exe`를 실행하세요.
- **macOS zip**: Finder에서 더블클릭해 푸세요. 터미널 `unzip`으로 풀면 앱 서명이 깨져 실행이 막힙니다.
- **Linux zip**: 압축을 푼 자리에서 처음 한 번 `sh install.sh`를 실행하세요. 실행 권한이 붙고 앱 메뉴에 등록됩니다.

### 처음 켤 때

앱을 처음 켜면 [사용 조건](https://schemaforge.wde.kr/terms/) 창이 먼저 뜹니다. 읽고 **동의**를 누르면 앱이 열립니다. 동의하지 않으면 앱이 꺼지고, 다음에 켤 때 다시 묻습니다.

- 0.17.0까지 쓰던 앱을 업데이트해도 한 번 묻습니다.
- 한 번 동의하면 새 버전을 설치해도 다시 묻지 않습니다. 사용 조건의 시행일이 바뀐 버전에서만 다시 묻습니다.
- **오픈 소스 라이선스**를 누르면 앱에 들어 있는 구성 요소의 라이선스 전문을 볼 수 있습니다.

> [!NOTE]
> macOS에서 처음 실행이 막히면 시스템 설정 > 개인정보 보호 및 보안에서 **그래도 열기**를 누르세요.
> 서명·공증을 하지 않은 앱이라 처음 한 번은 이 단계를 거쳐야 합니다.
