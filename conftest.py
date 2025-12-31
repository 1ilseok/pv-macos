"""
Pytest configuration file for Privacy-i test automation

This file provides:
- Browser setup and teardown fixtures
- Login session management
- Screenshot capture on failure
- Test data setup
"""

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from helpers.setup import setup_discover_tests, login_privacyi, login_dlpcenter, logout_privacyi


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """
    Session-level fixture for test environment setup
    Runs once before all tests
    """
    setup_discover_tests()


def create_driver():
    """Chrome WebDriver 생성 (공통 로직)"""
    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    options.add_argument('--window-size=1920,1080')

    prefs = {
        "profile.default_content_setting_values.popups": 1
    }
    options.add_experimental_option("prefs", prefs)

    # ChromeDriver 경로 설정
    import os
    project_root = os.path.dirname(os.path.abspath(__file__))
    driver_path = os.path.join(project_root, 'drivers', 'chromedriver')

    if os.path.exists(driver_path):
        # 프로젝트 내부의 chromedriver 사용 (사내망 환경)
        print(f"✓ 로컬 ChromeDriver 사용: {driver_path}")
        service = Service(driver_path)
    else:
        # fallback: webdriver-manager 사용 (외부망 환경)
        print("⚠️  로컬 ChromeDriver 없음. webdriver-manager 사용...")
        try:
            cached_driver = '/Users/aqa/.wdm/drivers/chromedriver/mac64/143.0.7499.169/chromedriver-mac-arm64/chromedriver'
            if os.path.exists(cached_driver):
                service = Service(cached_driver)
            else:
                service = Service(ChromeDriverManager().install())
        except:
            service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(service=service, options=options)
    driver.maximize_window()
    return driver


@pytest.fixture(scope="module")
def driver_discover():
    """Discover 테스트용 드라이버 (aqa 계정)"""
    print("\n🔐 Discover 로그인 세션 생성 중... (aqa)\n")
    driver = create_driver()

    try:
        # 먼저 로그아웃 수행 (세션 초기화)
        logout_privacyi(driver)
        login_privacyi(driver, username="aqa", password="sms980502!")
        login_dlpcenter(driver)
        print("\n✓ Discover 로그인 세션 준비 완료\n")
        yield driver
    finally:
        print("\n🔒 Discover 브라우저 종료 중...")
        driver.quit()


@pytest.fixture(scope="module")
def driver_dlp_prevent():
    """DLP Prevent 테스트용 드라이버 (aqa 계정)"""
    print("\n🔐 DLP Prevent 로그인 세션 생성 중... (aqa)\n")
    driver = create_driver()

    try:
        # 먼저 로그아웃 수행 (세션 초기화)
        logout_privacyi(driver)
        login_privacyi(driver, username="aqa", password="sms980502!")
        login_dlpcenter(driver)
        print("\n✓ DLP Prevent 로그인 세션 준비 완료\n")
        yield driver
    finally:
        print("\n🔒 DLP Prevent 브라우저 종료 중...")
        driver.quit()


@pytest.fixture(scope="module")
def driver_dlp_control():
    """DLP Control 테스트용 드라이버 (aqa2 계정)"""
    print("\n🔐 DLP Control 로그인 세션 생성 중... (aqa2)\n")
    driver = create_driver()

    try:
        # 먼저 로그아웃 수행 (세션 초기화)
        logout_privacyi(driver)
        login_privacyi(driver, username="aqa2", password="sms980502!")
        # login_dlpcenter(driver)  # DLP Control 테스트에서는 DLPCenter 로그인 불필요
        print("\n✓ DLP Control 로그인 세션 준비 완료\n")
        yield driver
    finally:
        print("\n🔒 DLP Control 브라우저 종료 중...")
        driver.quit()


@pytest.fixture
def driver(request):
    """자동으로 적절한 드라이버 선택"""
    if "dlp_control" in request.keywords:
        return request.getfixturevalue("driver_dlp_control")
    elif "dlp_prevent" in request.keywords:
        return request.getfixturevalue("driver_dlp_prevent")
    elif "discover" in request.keywords:
        return request.getfixturevalue("driver_discover")
    else:
        # 기본값: discover
        return request.getfixturevalue("driver_discover")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture screenshots on test failure

    This hook is called after each test phase (setup, call, teardown).
    If a test fails, it captures a screenshot and attaches it to the HTML report.
    """
    outcome = yield
    report = outcome.get_result()

    # Only capture screenshot on test failure during 'call' phase
    if report.when == "call" and report.failed:
        # Get the driver fixture if available
        driver = item.funcargs.get('driver')
        if driver:
            try:
                # Capture screenshot as base64
                screenshot = driver.get_screenshot_as_base64()

                # Add screenshot to report extras
                if not hasattr(report, 'extra'):
                    report.extra = []

                # extras.png() expects base64 string
                report.extra.append(extras.png(screenshot))
            except Exception as e:
                print(f"스크린샷 캡처 실패: {e}")
