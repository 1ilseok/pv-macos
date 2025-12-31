# ChromeDriver 업데이트 가이드

## 현재 환경

- **Chrome 버전**: 143.0.7499.170
- **ChromeDriver 버전**: 143.0.7499.169
- **위치**: `drivers/chromedriver`
- **자동 업데이트**: 차단됨 ✓

---

## Chrome/ChromeDriver 버전 불일치 시 업데이트 방법

### 1. 현재 Chrome 버전 확인

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version
```

### 2. 새로운 ChromeDriver 다운로드

**방법 A: Chrome for Testing 사이트**
1. https://googlechromelabs.github.io/chrome-for-testing/ 접속
2. Chrome 버전에 맞는 ChromeDriver 찾기
3. macOS (arm64 또는 x64) 버전 다운로드

**방법 B: 직접 다운로드 (예시)**
```bash
# Chrome 버전이 144.0.7626.121 이라면
# https://edgedl.me.gvt1.com/edgedl/chrome/chrome-for-testing/144.0.7626.121/mac-arm64/chromedriver-mac-arm64.zip
```

### 3. ChromeDriver 교체

```bash
cd /Users/aqa/pv_test_v2

# 기존 driver 백업
mv drivers/chromedriver drivers/chromedriver.backup

# 새 driver 복사 (다운로드한 파일의 압축 해제 후)
cp ~/Downloads/chromedriver-mac-arm64/chromedriver drivers/

# 실행 권한 부여
chmod +x drivers/chromedriver

# 버전 확인
drivers/chromedriver --version
```

### 4. 테스트 실행

```bash
source venv/bin/activate
python -m pytest tests/test_discover.py -k test_ED_6926_2 -v
```

---

## Chrome 자동 업데이트 재차단 (외부망 연결 후)

Chrome이 다시 자동 업데이트를 시도할 경우:

```bash
# 1. LaunchAgent 비활성화
launchctl unload -w ~/Library/LaunchAgents/com.google.keystone.agent.plist

# 2. 업데이트 간격 비활성화
defaults write com.google.Keystone.Agent checkInterval 0

# 3. 확인
# Chrome > 설정 > Chrome 정보 > "업데이트 확인" 버튼 비활성화 확인
```

---

## 트러블슈팅

### 문제: "ChromeDriver version 불일치" 오류

```
selenium.common.exceptions.SessionNotCreatedException:
Message: session not created: This version of ChromeDriver only supports Chrome version 143
Current browser version is 144.0.7626.121
```

**해결**: 위 가이드대로 ChromeDriver 업데이트

### 문제: "Permission denied" 오류

```bash
chmod +x drivers/chromedriver
```

### 문제: macOS "개발자를 확인할 수 없음" 경고

```bash
xattr -d com.apple.quarantine drivers/chromedriver
```

---

## 버전 히스토리

| 날짜 | Chrome 버전 | ChromeDriver 버전 | 비고 |
|------|------------|------------------|------|
| 2025-12-31 | 143.0.7499.170 | 143.0.7499.169 | 초기 설정 |

---

## 참고 링크

- Chrome for Testing: https://googlechromelabs.github.io/chrome-for-testing/
- ChromeDriver 공식 문서: https://chromedriver.chromium.org/downloads
- Selenium 공식 문서: https://www.selenium.dev/documentation/
