# Privacy-i 테스트 자동화 운영 가이드

## 목차
1. [환경 요구사항](#환경-요구사항)
2. [사전 준비 체크리스트](#사전-준비-체크리스트)
3. [TC별 사전 조건](#tc별-사전-조건)
4. [테스트 실행 방법](#테스트-실행-방법)
5. [트러블슈팅](#트러블슈팅)

---

## 환경 요구사항

### 하드웨어
- [x] Mac (Apple Silicon 또는 Intel)
- [x] USB Hub (uhubctl 지원)
- [x] USB 드라이브 (DLP Prevent 테스트용)
- [x] iPhone (DLP Control 테스트용)
- [x] LG Android Phone (DLP Control 테스트용)

### 소프트웨어
- [x] Python 3.12+
- [x] Chrome 브라우저
- [x] ChromeDriver (프로젝트 내 `drivers/chromedriver`)
- [x] Privacy-i 에이전트 설치 및 실행 중
- [x] uhubctl 설치 (`brew install uhubctl`)
- [x] blueutil 설치 (`brew install blueutil`)

### 계정
| 계정 | 용도 | 비밀번호 |
|------|------|----------|
| aqa | Discover, DLP Prevent 테스트 | sms980502! |
| aqa2 | DLP Control 테스트 | sms980502! |
| somansa | DLPCenter 관리자 | Qa2xlarhksfl1! |

---

## 사전 준비 체크리스트

### 1. 테스트 환경 확인

```bash
# 가상환경 활성화
cd /Users/aqa/pv_test_v2
source venv/bin/activate

# 의존성 확인
pip list | grep -E "selenium|pytest"

# ChromeDriver 버전 확인
drivers/chromedriver --version

# Chrome 버전 확인
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version
```

### 2. Privacy-i 에이전트 상태 확인
- [ ] Privacy-i 에이전트가 실행 중인지 확인
- [ ] http://127.0.0.1:7081/Privacyi/ 접속 가능 여부 확인

### 3. USB 장치 연결 확인

```bash
# USB Hub 상태 확인
sudo uhubctl

# 예상 출력:
# hub 0-1 [05e3:0610 USB3.0 Hub]
#   port 2: Android Phone
#   port 3: iPhone
# hub 1-2 [05e3:0610 USB2.0 Hub]
#   port 3: USB Drive
```

### 4. 테스트 데이터 준비
- [ ] `/Users/aqa/test_data_org/` 폴더에 테스트용 파일 존재
- [ ] 개인정보 패턴이 포함된 파일들 (주민번호, 전화번호 등)

---

## TC별 사전 조건

### Discover 테스트

| TC | 테스트명 | 사전 조건 |
|----|----------|-----------|
| ED_6922_1 | 기본 검사 | - Privacy-i 로그인 가능<br>- 검사 대상 파일 존재 |
| ED_6923_1 | 암호화 | - ED_6922_1 완료 (검사 결과 존재)<br>- 1페이지에 암호화할 파일 존재 |
| ED_6923_2 | 복호화 | - ED_6923_1 완료 (암호화된 파일 존재) |
| ED_6924_2 | 영구 삭제 | - 2페이지에 삭제할 파일 존재 |
| ED_6925_2 | 정보 유형 변경 | - 3페이지에 파일 4개 이상 존재 |
| ED_6926_2 | 파일 보관 승인 | - 4페이지에 파일 존재<br>- DLPCenter 접속 가능 |

**주의**: `inspectHistoryFileList.sms` URL의 실제 페이지 구조 확인 필요

---

### DLP Prevent 테스트

| TC | 테스트명 | 사전 조건 | 정책 설정 |
|----|----------|-----------|-----------|
| ED_6927_1 | 복사 허용 | USB 드라이브 연결 (hub 1-2, port 3) | Copy: 허용 |
| ED_6927_2 | 복사 차단 | USB 드라이브 연결 | Copy: 차단 |
| ED_6928_1 | 이동 허용 | USB 드라이브 연결 | Move: 허용 |
| ED_6928_2 | 이동 차단 | USB 드라이브 연결 | Move: 차단 |
| ED_6929_1 | 출력 허용 | 프린터 설정 완료 | Print: 허용 |
| ED_6929_2 | 출력 차단 | 프린터 설정 완료 | Print: 차단 |

**USB 드라이브 포트 정보**:
- Hub: `1-2`
- Port: `3`
- 제어 명령: `sudo uhubctl -l 1-2 -p 3 -a [on|off|cycle]`

---

### DLP Control 테스트

| TC | 테스트명 | 사전 조건 | 정책 설정 |
|----|----------|-----------|-----------|
| ED_6968_1 | CD/DVD 차단 | CD/DVD 드라이브 연결 | Media > CD: 차단 |
| ED_6934_1 | 애플리케이션 차단 | 카카오톡 설치됨 | Application: 카카오톡 차단 |
| ED_6935_1 | WWAN 테더링 차단 | WWAN 인터페이스 존재 | Media > WWAN: 차단 |
| ED_6961_1 | 유선 네트워크 차단 | (skip) | - |
| ED_6962_1 | 무선 AP 차단 | (skip) | - |
| ED_6963_1 | Bluetooth 차단 | Bluetooth 사용 가능 | Media > Bluetooth: 차단 |
| ED_6964_1 | File Sharing 차단 | - | Media > FileSharing: 차단 |
| ED_6965_1 | Remote Management 차단 | - | Media > RemoteManagement: 차단 |
| ED_6967_1 | WiFi 차단 | WiFi 인터페이스 존재 | Media > WLAN: 차단 |
| ED_6969_1 | iPhone 모바일 저장소 차단 | iPhone 연결 (hub 0-1, port 3) | Media > MobileStorage: 차단 |
| ED_6969_2 | Android 모바일 저장소 차단 | Android 연결 (hub 0-1, port 2) | Media > MobileStorage: 차단 |

**모바일 장치 포트 정보**:
| 장치 | Hub | Port | 제어 명령 |
|------|-----|------|-----------|
| iPhone | 0-1 | 3 | `sudo uhubctl -l 0-1 -p 3 -a [on|cycle]` |
| Android (LG) | 0-1 | 2 | `sudo uhubctl -l 0-1 -p 2 -a [on|cycle]` |

---

## 테스트 실행 방법

### 전체 테스트 실행

```bash
cd /Users/aqa/pv_test_v2
source venv/bin/activate

# 전체 테스트
python -m pytest tests/ -v

# HTML 리포트 생성
python -m pytest tests/ -v --html=report.html
```

### 개별 테스트 모듈 실행

```bash
# Discover 테스트만
python -m pytest tests/test_discover.py -v

# DLP Prevent 테스트만
python -m pytest tests/test_dlp_prevent.py -v

# DLP Control 테스트만
python -m pytest tests/test_dlp_control.py -v
```

### 특정 TC 실행

```bash
# 특정 TC 실행
python -m pytest tests/test_discover.py::TestDiscover::test_ED_6922_1_basic_inspection -v

# 마커로 실행
python -m pytest -m discover -v
python -m pytest -m dlp_prevent -v
python -m pytest -m dlp_control -v
```

### Skip된 테스트 제외하고 실행

```bash
python -m pytest tests/ -v --ignore-glob="*skip*"
```

---

## 트러블슈팅

### 1. ChromeDriver 버전 불일치

```
selenium.common.exceptions.SessionNotCreatedException:
Message: session not created: This version of ChromeDriver only supports Chrome version XXX
```

**해결**: [CHROMEDRIVER_UPDATE_GUIDE.md](./CHROMEDRIVER_UPDATE_GUIDE.md) 참조

### 2. USB 장치 인식 안됨

```bash
# uhubctl로 USB 포트 확인
sudo uhubctl

# 장치 강제 재연결
sudo uhubctl -l [hub] -p [port] -a cycle
```

### 3. Privacy-i 로그인 실패

- Privacy-i 에이전트 재시작
- http://127.0.0.1:7081/Privacyi/ 직접 접속하여 수동 로그인 테스트

### 4. 테스트 데이터 없음

```bash
# 테스트 데이터 복사
cp -r /Users/aqa/test_data_org /Users/aqa/test_data_discover
```

### 5. Bluetooth/WiFi 제어 실패

```bash
# blueutil 설치 확인
which blueutil

# 권한 확인 (시스템 환경설정 > 보안 및 개인정보보호)
# 터미널에 Bluetooth 제어 권한 부여 필요
```

### 6. sudo 비밀번호 입력 필요

테스트에서 사용하는 sudo 비밀번호: `Aqarhksfl1!`

비밀번호 없이 실행하려면 sudoers 설정 필요:
```bash
sudo visudo
# 추가: aqa ALL=(ALL) NOPASSWD: /opt/homebrew/bin/uhubctl
```

---

## 정책 설정 참고

DLPCenter에서 정책 설정 시:
1. https://10.216.192.154/DLPCenter/ 접속
2. 정책 관리 > 정책 설정
3. 해당 채널(Copy, Print, Media 등) 선택
4. 허용/차단 설정
5. 정책 배포

**정책 적용 대기 시간**: 약 5-20초

---

## 버전 히스토리

| 날짜 | 버전 | 변경 내용 |
|------|------|-----------|
| 2025-12-31 | 1.0 | 초기 작성 |

---

## 문의

테스트 자동화 관련 문의: QA팀
