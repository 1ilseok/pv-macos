# Privacy-i Selenium Test Automation

Privacy-i의 Discover 기능 및 결재 프로세스를 테스트하는 Selenium 기반 자동화 테스트입니다.

## 설치

```bash
# Python 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
source venv/bin/activate

# 패키지 설치
pip install --index-url https://pypi.org/simple selenium pytest pytest-html webdriver-manager pyautogui psutil
```

## 테스트 실행

### 전체 테스트 실행 (권장)
```bash
source venv/bin/activate
pytest tests/ -v
```

### 특정 테스트만 실행
```bash
# 기본 검사
pytest tests/test_discover.py::TestDiscover::test_ED_6922_1_basic_inspection -v

# 암호화 검사
pytest tests/test_discover.py::TestDiscover::test_ED_6923_1_encryption -v

# 복호화 검사 (⚠️ ED_6923_1을 먼저 실행해야 함)
pytest tests/test_discover.py::TestDiscover::test_ED_6923_2_decryption -v

# 영구 삭제
pytest tests/test_discover.py::TestDiscover::test_ED_6924_2_permanent_delete -v

# 정보 유형 변경
pytest tests/test_discover.py::TestDiscover::test_ED_6925_2_info_type_change -v

# 파일 보관 승인 (⚠️ Chrome 창 닫기 필요)
pytest tests/test_discover.py::TestDiscover::test_ED_6926_2_file_archive_approval -v
```

### 마커로 필터링하여 실행
```bash
# discover 테스트만
pytest -m discover -v

# approval 테스트만
pytest -m approval -v
```

### 순서대로 여러 테스트 실행
```bash
# 암호화 -> 복호화 순서대로 실행
pytest tests/test_discover.py::TestDiscover::test_ED_6923_1_encryption tests/test_discover.py::TestDiscover::test_ED_6923_2_decryption -v
```

## ⚠️ 중요 사항

### ED_6926_2 (파일 보관 승인) 테스트 실행 시 자동 Chrome 종료

**이 테스트는 Selenium Chrome을 제외한 다른 Chrome 창을 자동으로 종료합니다.**

- 결재 요청 시 승인 창이 새 창으로 열립니다
- macOS는 기본적으로 URL을 기존 Chrome 창에서 열려고 시도합니다
- 테스트 시작 시 `psutil`을 사용하여 Selenium 프로세스 트리를 제외한 다른 Chrome 앱만 자동으로 종료합니다
- Selenium Chrome과 모든 helper 프로세스는 안전하게 보호됩니다

**작동 방식:**
1. Selenium 프로세스 트리 전체를 수집하여 보호 대상으로 지정
2. `Google Chrome.app`의 메인 프로세스만 검색 (Helper 프로세스 제외)
3. `--enable-automation` 플래그가 없는 Chrome 프로세스만 종료
4. SIGTERM(-15)으로 정상 종료 수행

**수동으로 종료하고 싶은 경우:**
- 테스트 실행 전에 직접 Chrome 창을 닫으면 자동 종료가 실행되지 않습니다

## HTML 리포트

테스트 실행 후 `report.html` 파일이 생성됩니다.

```bash
open report.html
```

## 테스트 케이스

### ED_6922_1: 기본 검사
- Privacy-i에서 에이전트 그룹 선택 후 검사 실행
- 검사 상태 페이지에서 상태 확인

### ED_6923_1: 암호화 검사
- 검사 결과 페이지(1페이지)에서 파일 선택
- 암호화 버튼 클릭 후 비밀번호 입력
- 암호화 성공 확인

### ED_6923_2: 복호화 검사
- 조치 현황 페이지에서 암호화된 파일 선택
- 복호화 버튼 클릭 후 비밀번호 입력
- 복호화 실행
- ⚠️ **의존성**: ED_6923_1을 먼저 실행해야 함

### ED_6924_2: 영구 삭제
- 검사 결과 페이지(2페이지)에서 파일 선택
- 삭제 버튼 클릭 후 삭제 실행
- 삭제 성공 확인

### ED_6925_2: 정보 유형 변경
- 검사 결과 페이지(3페이지)에서 파일들 선택
- 각 파일의 정보 유형을 순서대로 변경:
  1. 고객 정보
  2. 직원 정보
  3. 개인 정보
  4. 예외 정보

### ED_6926_2: 파일 보관 승인 (첫 번째 파일)
- 검사 결과 페이지(4페이지)에서 첫 번째 암호화되지 않은 파일 선택
- 보관 승인 결재 요청
- 암호화 옵션 선택 및 비밀번호 입력
- DLPCenter 결재 페이지에서 승인 처리
- 테스트 완료 후 결재 창 자동 종료
- ⚠️ **자동 Chrome 종료**: Selenium Chrome을 제외한 다른 Chrome 창 자동 종료

### ED_6926_3: 파일 보관 승인 (두 번째 파일)
- 검사 결과 페이지(4페이지)에서 두 번째 암호화되지 않은 파일 선택
- 보관 승인 결재 요청
- 암호화 옵션 선택 및 비밀번호 입력
- DLPCenter 결재 페이지에서 승인 처리
- 테스트 완료 후 결재 창 자동 종료
- ⚠️ **자동 Chrome 종료**: Selenium Chrome을 제외한 다른 Chrome 창 자동 종료

## DLP 테스트

### ED_6930_1: USB 복사 차단
- USB 드라이브에 파일 복사 시도
- 에이전트 승인 요청 다이얼로그 확인
- DLPCenter 결재 요청 및 승인 처리
- 승인 후 파일 복사 성공 확인
- ⚠️ **사전 요구사항**:
  - USB 드라이브가 `/Volumes/RESTRICT` 경로에 마운트되어 있어야 함
  - pyautogui 패키지 설치 필요: `pip install pyautogui`
  - Privacy-i 에이전트가 실행 중이어야 함
  - DLPCenter에서 USB 복사 차단 정책이 적용되어 있어야 함

### DLP 테스트 실행

```bash
# DLP 테스트만 실행
pytest -m dlp -v

# 특정 DLP 테스트 실행
pytest tests/test_dlp.py::TestDLP::test_ED_6930_1_usb_copy_prevent -v
```

## 프로젝트 구조

```
pv_test_v2/
├── conftest.py              # pytest 설정 및 fixture
├── pytest.ini               # pytest 구성
├── helpers/                 # 테스트 헬퍼 함수들
│   ├── __init__.py
│   └── setup.py             # 테스트 데이터 세팅 및 환경 설정 함수
├── tests/
│   ├── test_discover.py     # @pytest.mark.discover (aqa 계정)
│   ├── test_dlp_prevent.py  # @pytest.mark.dlp_prevent (aqa 계정)
│   └── test_dlp_control.py  # @pytest.mark.dlp_control (aqa2 계정)
├── venv/                    # Python 가상환경
├── report.html              # 테스트 리포트 (생성됨)
└── README.md                # 프로젝트 문서
```

## 테스트 그룹별 계정

- **Discover** (`@pytest.mark.discover`): aqa 계정 사용
- **DLP Prevent** (`@pytest.mark.dlp_prevent`): aqa 계정 사용
  - USB Copy, Print, Shared Folder 차단 테스트
- **DLP Control** (`@pytest.mark.dlp_control`): aqa2 계정 사용
  - Application Control 테스트

## 로그인 세션

- module-scope fixture가 테스트 파일별로 한 번만 로그인합니다
- 같은 파일 내 테스트들은 동일한 브라우저 세션을 공유합니다
- 테스트 파일 종료 시 자동으로 브라우저를 종료합니다

## 실행 방법

```bash
# 전체 실행 (순서 보장)
pytest tests/test_discover.py tests/test_dlp_prevent.py tests/test_dlp_control.py

# 그룹별 실행
pytest -m discover
pytest -m dlp_prevent
pytest -m dlp_control

# 특정 파일만
pytest tests/test_dlp_prevent.py
```
