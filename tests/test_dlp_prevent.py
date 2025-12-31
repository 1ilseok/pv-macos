"""
DLP Prevent 기능 테스트 (Selenium)

Privacy-i의 DLP 유출통제 Prevent 기능 테스트
- USB Copy 차단
- Print 차단
- Shared Folder 차단

계정: aqa/sms980502!
"""

import pytest
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from helpers.setup import (
    close_non_selenium_chrome,
    show_up_finders_usb_and_local,
    drag_and_drop_file_to_usb,
    check_approval_request_dialog,
    close_all_finders,
    remove_file_in_usb,
    check_file_exists,
    open_file,
    open_print_dialog_and_print,
    close_print_error_alert,
    close_text_edit,
    check_print_queue,
    verify_privacyi_dlp_logs
)


@pytest.mark.dlp_prevent
class TestDLPPrevent:
    """DLP Prevent 기능 테스트 모음 (aqa 계정)"""

    def test_ED_6930_1_usb_copy_prevent(self, driver):
        """
        Scenario: ED_6930_1 - USB 복사 차단 및 승인 후 복사
          Given Privacy-i 에이전트가 실행 중이고 USB 복사 차단 정책이 적용되어 있다
          And USB 드라이브(/Volumes/RESTRICT)가 연결되어 있다

        Steps:
          1. Finder 창 2개 열기 (USB와 로컬 폴더)
          2. 로컬 폴더에서 USB로 파일 드래그 앤 드롭
          3. 에이전트 승인 요청 다이얼로그 확인
          4. DLPCenter 결재 페이지 열림 대기
          5. 결재 페이지에서 승인 처리
          6. 다시 파일 드래그 앤 드롭
          7. USB에 파일 복사 확인
          8. Privacy-i 로그 조회 확인
        """
        print("\n=== ED_6930_1 테스트 시작 ===\n")

        # USB 파일 경로
        usb_file = "/Volumes/RESTRICT/1.텍스트(ANSI).txt"

        # Selenium Chrome 외 다른 Chrome 종료
        close_non_selenium_chrome()

        # Chrome 드라이버 생성 (화면 밖에 숨김)
        options = webdriver.ChromeOptions()
        options.add_argument('--window-position=-2000,-2000')

        # DLP 테스트는 별도 드라이버 사용
        service = Service(ChromeDriverManager().install())
        dlp_driver = webdriver.Chrome(service=service, options=options)

        try:
            # Step 1: Finder 창 2개 열기
            show_up_finders_usb_and_local()
            time.sleep(2)

            # Step 2: 첫 번째 드래그 앤 드롭 (차단되어야 함)
            drag_and_drop_file_to_usb()
            time.sleep(3)

            # Step 3: 에이전트 승인 요청 다이얼로그 확인
            if not check_approval_request_dialog():
                raise AssertionError("승인 요청 다이얼로그가 나타나지 않음")

            # Step 4-5: DLPCenter 결재 페이지에서 승인
            print("\n--- DLPCenter 결재 페이지 대기 및 승인 ---")
            dlp_driver.get('https://10.216.192.154/DLPCenter/')
            time.sleep(5)

            try:
                # 로그인 필요시
                inputs = dlp_driver.find_elements(By.CSS_SELECTOR, 'input:not([style*="display: none"])')
                visible_inputs = [inp for inp in inputs if inp.is_displayed()]

                if len(visible_inputs) >= 2:
                    visible_inputs[0].send_keys('somansa')
                    visible_inputs[1].send_keys('Qa2xlarhksfl1!')
                    login_btn = dlp_driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                    login_btn.click()
                    time.sleep(3)
            except:
                print("✓ DLPCenter 이미 로그인된 상태")

            # 결재 페이지 이동
            dlp_driver.get('https://10.216.192.154/DLPCenter/approvalAgent/approvalRequest')
            time.sleep(3)

            # 첫 번째 결재 건의 승인 버튼 클릭
            try:
                approve_btn = WebDriverWait(dlp_driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '승인')]"))
                )
                approve_btn.click()
                print("✓ 승인 버튼 클릭")
                time.sleep(2)

                # 승인 사유 입력
                reason_input = dlp_driver.find_element(By.ID, 'approvalComment')
                reason_input.send_keys('테스트 승인')

                # 최종 승인 버튼 클릭
                final_approve = dlp_driver.find_element(By.XPATH, "//button[contains(text(), '승인')]")
                final_approve.click()
                print("✓ 최종 승인 완료")
                time.sleep(3)
            except Exception as e:
                print(f"⚠️  승인 처리 중 오류: {e}")

            # Step 6: 두 번째 드래그 앤 드롭 (이번에는 승인되어 복사되어야 함)
            drag_and_drop_file_to_usb()
            time.sleep(5)

            # Step 7: USB에 파일이 복사되었는지 확인
            if check_file_exists(usb_file):
                print("✓ USB에 파일 복사 성공 확인")
            else:
                raise AssertionError(f"USB에 파일이 복사되지 않음: {usb_file}")

            # Step 8: Privacy-i 로그 조회 확인
            verify_privacyi_dlp_logs(driver, channel="Copy", expect_blocked=1, expect_allowed=1)

        finally:
            # 드라이버 정리
            try:
                dlp_driver.quit()
                print("✓ 드라이버 종료 완료")
            except:
                pass

        # Postcondition: Finder 창 닫기, USB 파일 삭제
        try:
            close_all_finders()
            remove_file_in_usb(usb_file)
        except:
            pass

        print("\n=== ED_6930_1 테스트 완료 ===\n")

    def test_ED_6932_1_print_prevent(self, driver):
        """
        Scenario: ED_6932_1 - Print 차단 및 승인 후 프린트

        Steps:
          1. 테스트 파일 열기
          2. 프린트 시도 (차단되어야 함)
          3. 에이전트 승인 요청 다이얼로그 확인
          4. DLPCenter 결재 페이지에서 승인
          5. 다시 프린트 시도 (성공해야 함)
          6. Privacy-i 로그 조회 확인
        """
        print("\n=== ED_6932_1 테스트 시작 ===\n")

        close_non_selenium_chrome()
        test_file = "/Users/aqa/test_data_dlp/discover/1.basic/1.Contents/1.텍스트/1.텍스트(ANSI).txt"

        # 별도 드라이버 생성
        options = webdriver.ChromeOptions()
        options.add_argument('--window-position=-2000,-2000')
        service = Service(ChromeDriverManager().install())
        dlp_driver = webdriver.Chrome(service=service, options=options)

        try:
            # Step 1: 파일 열기
            open_file(test_file)
            time.sleep(2)

            # Step 2: 첫 번째 프린트 시도 (차단)
            open_print_dialog_and_print()
            time.sleep(3)

            # 프린트 에러 알림 닫기
            close_print_error_alert()
            time.sleep(2)

            # Step 3: 승인 요청 다이얼로그 확인
            if not check_approval_request_dialog():
                raise AssertionError("승인 요청 다이얼로그가 나타나지 않음")

            # Step 4: DLPCenter 승인
            dlp_driver.get('https://10.216.192.154/DLPCenter/')
            time.sleep(5)

            try:
                inputs = dlp_driver.find_elements(By.CSS_SELECTOR, 'input:not([style*="display: none"])')
                visible_inputs = [inp for inp in inputs if inp.is_displayed()]

                if len(visible_inputs) >= 2:
                    visible_inputs[0].send_keys('somansa')
                    visible_inputs[1].send_keys('Qa2xlarhksfl1!')
                    login_btn = dlp_driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                    login_btn.click()
                    time.sleep(3)
            except:
                print("✓ DLPCenter 이미 로그인된 상태")

            dlp_driver.get('https://10.216.192.154/DLPCenter/approvalAgent/approvalRequest')
            time.sleep(3)

            try:
                approve_btn = WebDriverWait(dlp_driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '승인')]"))
                )
                approve_btn.click()
                time.sleep(2)

                reason_input = dlp_driver.find_element(By.ID, 'approvalComment')
                reason_input.send_keys('프린트 테스트 승인')

                final_approve = dlp_driver.find_element(By.XPATH, "//button[contains(text(), '승인')]")
                final_approve.click()
                print("✓ 최종 승인 완료")
                time.sleep(3)
            except Exception as e:
                print(f"⚠️  승인 처리 중 오류: {e}")

            # Step 5: 두 번째 프린트 시도 (성공)
            open_print_dialog_and_print()
            time.sleep(3)

            # 프린트 대기열 확인
            if check_print_queue("1.텍스트(ANSI).txt"):
                print("✓ 프린트 작업이 대기열에 추가됨")
            else:
                print("⚠️  프린트 대기열에서 작업을 찾을 수 없습니다")

            # 텍스트 에디터 종료
            close_text_edit()

            # Step 6: Privacy-i 로그 조회 확인
            verify_privacyi_dlp_logs(driver, channel="Print", expect_blocked=1, expect_allowed=1)

        finally:
            # 드라이버 정리
            try:
                dlp_driver.quit()
                print("✓ 드라이버 종료 완료")
            except:
                pass

        # Postcondition: 텍스트 에디터 종료
        try:
            close_text_edit()
        except:
            pass

        print("\n=== ED_6932_1 테스트 완료 ===\n")

    @pytest.mark.skip(reason="구현 예정")
    def test_ED_6933_1_shared_folder_prevent(self, driver):
        """
        Scenario: ED_6933_1 - Shared Folder 차단

        TODO: 구현 예정
        """
        pass
