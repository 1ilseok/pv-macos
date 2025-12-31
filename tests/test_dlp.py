"""
DLP 기능 테스트 (Selenium)

Privacy-i의 DLP 유출통제 기능 테스트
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
    check_print_queue
)


class TestDLP:
    """DLP 기능 테스트 모음"""

    @pytest.mark.dlp
    def test_ED_6930_1_usb_copy_prevent(self):
        """
        Scenario: ED_6930_1 - USB 복사 차단 및 승인 후 복사
          Given Privacy-i 에이전트가 실행 중이고 USB 복사 차단 정책이 적용되어 있다
          And USB 드라이브(/Volumes/RESTRICT)가 연결되어 있다

          When 로컬 폴더의 파일을 USB로 드래그 앤 드롭하면
          Then 에이전트 승인 요청 다이얼로그가 나타난다

          When 승인 요청 버튼을 클릭하면
          Then DLPCenter 결재 페이지가 새 창으로 열린다

          When DLPCenter에서 결재 요청을 작성하고 승인하면
          Then 결재가 정상적으로 생성된다

          When 다시 로컬 폴더의 파일을 USB로 드래그 앤 드롭하면
          Then 승인된 상태이므로 파일이 USB로 복사된다
        """
        print("\n=== ED_6930_1 테스트 시작 ===\n")

        # Precondition: USB 파일 삭제, Finder 창 닫기, Chrome 창 닫기
        usb_file = "/Volumes/RESTRICT/1.텍스트(ANSI).txt"
        remove_file_in_usb(usb_file)
        close_all_finders()
        close_non_selenium_chrome()

        # Step 1: 드라이버 생성 (승인 요청 버튼 클릭 전에 미리 생성하여 대기)
        print("\n--- DLPCenter 결재 처리를 위한 드라이버 생성 ---")
        options = webdriver.ChromeOptions()
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--window-position=-2000,-2000')  # 화면 밖에서 시작

        # 팝업 허용
        prefs = {
            "profile.default_content_setting_values.popups": 1
        }
        options.add_experimental_option("prefs", prefs)

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        print("✓ 드라이버 생성 완료 (백그라운드)")

        # 드라이버 생성 후 다시 한번 다른 Chrome 창 종료
        #time.sleep(1)
        #close_non_selenium_chrome()

        try:
            # Step 2: 양쪽에 Finder 창 열기 (왼쪽: USB, 오른쪽: 로컬 테스트 데이터)
            show_up_finders_usb_and_local()
            print("✓ Finder 창 배치 완료 (USB & Local)")

            # Step 3: 첫 번째 드래그 앤 드롭 (차단되고 승인 요청 다이얼로그가 나타나야 함)
            print("\n--- 첫 번째 파일 복사 시도 (차단될 것으로 예상) ---")
            drag_and_drop_file_to_usb()

            # Step 4: 현재 창 핸들 저장 (승인 요청 버튼 클릭 전)
            print("\n--- DLPCenter 결재 페이지 대기 준비 ---")
            main_window = driver.current_window_handle
            current_handles = driver.window_handles
            print(f"✓ 현재 창 핸들 수: {len(current_handles)}")

            # Step 5: 승인 요청 다이얼로그에서 승인 요청 버튼 클릭
            check_approval_request_dialog()

            # Step 6: DLPCenter 결재 페이지로 전환 (새 창 대기)
            print("\n--- DLPCenter 결재 페이지 대기 ---")

            approval_window = None
            try:
                # 새 창이 열릴 때까지 대기 (최대 60초)
                WebDriverWait(driver, 60).until(EC.new_window_is_opened(current_handles))

                # 새 창 핸들 찾기
                new_handles = driver.window_handles
                approval_window = next((handle for handle in new_handles if handle not in current_handles), None)

                if approval_window:
                    driver.switch_to.window(approval_window)
                    print("✓ DLPCenter 결재 페이지로 전환")
            except Exception as e:
                print(f"⚠️  새 창 감지 실패: {e}")

            # Step 7: DLPCenter에서 결재 요청 작성
            if approval_window:
                time.sleep(3)

                try:
                    from datetime import datetime, timedelta

                    # 제목 입력
                    subject_input = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.ID, 'decideSubject'))
                    )
                    subject_input.send_keys('USB 복사 차단 결재요청 (자동화테스트) - 제목')
                    print("✓ 제목 입력")

                    # 요청 사유 입력
                    comment_input = driver.find_element(By.ID, 'reqComment')
                    comment_input.send_keys('USB 복사 차단 결재요청 (자동화테스트) - 요청 사유')
                    print("✓ 요청 사유 입력")

                    # 유효기간 설정 (오늘 날짜, 현재 시간 ~ 5분 후)
                    now = datetime.now()
                    end_time = now + timedelta(minutes=5)

                    today_date = now.strftime('%Y-%m-%d')
                    start_time_str = now.strftime('%H:%M')
                    end_time_str = end_time.strftime('%H:%M')

                    # 끝나는 날짜 설정 (오늘)
                    try:
                        end_date_input = driver.find_element(By.ID, 'endDate')
                        driver.execute_script("arguments[0].value = arguments[1];", end_date_input, today_date)
                        print(f"✓ 끝나는 날짜 설정: {today_date}")
                    except Exception as e:
                        print(f"⚠️  끝나는 날짜 설정 실패: {e}")

                    # 끝나는 시간 설정 (시작 시간 + 5분)
                    try:
                        end_time_input = driver.find_element(By.ID, 'endTime')
                        driver.execute_script("arguments[0].value = arguments[1];", end_time_input, end_time_str)
                        print(f"✓ 끝나는 시간 설정: {end_time_str} (시작: {start_time_str}, +10분)")
                    except Exception as e:
                        print(f"⚠️  끝나는 시간 설정 실패: {e}")

                    time.sleep(1)

                    # 승인 요청 버튼 클릭
                    request_ok_button = driver.find_element(By.CSS_SELECTOR, 'div [name="requestOk"]')
                    request_ok_button.click()
                    print("✓ 승인 요청 버튼 클릭")

                    time.sleep(1)

                    # 완료 버튼 클릭
                    complete_button = driver.find_element(By.CSS_SELECTOR, 'p [name="btn_PopOK"][style*="cursor: pointer"]')
                    complete_button.click()
                    print("✓ 완료 버튼 클릭")

                    time.sleep(10)

                    # 결재 요청이 생성되었는지 확인
                    first_cell = driver.find_element(By.CSS_SELECTOR, '#smstable tbody tr:nth-child(1) td:nth-child(1)').text
                    assert 'USB' in first_cell or '자동화테스트' in first_cell
                    print("✓ 결재 요청 생성 확인")

                except Exception as e:
                    print(f"⚠️  결재 페이지 처리 중 오류: {e}")
                    print("⚠️  수동으로 결재 요청을 완료해주세요 (30초 대기)...")
                    time.sleep(30)

                finally:
                    # 결재 창 닫고 원래 창으로 복귀
                    try:
                        driver.switch_to.window(main_window)
                        print("✓ 원래 창으로 복귀")

                        if approval_window and approval_window in driver.window_handles:
                            driver.switch_to.window(approval_window)
                            driver.close()
                            driver.switch_to.window(main_window)
                            print("✓ 결재 창 닫기 완료")
                    except Exception as e:
                        print(f"⚠️  결재 창 닫기 중 오류: {e}")
                        driver.switch_to.window(main_window)

            else:
                print("⚠️  새 창이 열리지 않았습니다. 수동으로 결재 요청을 완료해주세요 (60초 대기)...")
                time.sleep(60)

            # Step 8: 승인 후 다시 Finder 창 열기
            print("\n--- 승인 후 두 번째 파일 복사 시도 ---")
            time.sleep(5)
            show_up_finders_usb_and_local()

            # Step 9: 두 번째 드래그 앤 드롭 (이번에는 승인되어 복사되어야 함)
            drag_and_drop_file_to_usb()
            time.sleep(5)

            # Step 10: USB에 파일이 복사되었는지 확인
            if check_file_exists(usb_file):
                print("✓ USB에 파일 복사 성공 확인")
            else:
                raise AssertionError(f"USB에 파일이 복사되지 않음: {usb_file}")

            # Step 11: Privacy-i 로그 조회 확인
            from helpers.setup import verify_privacyi_dlp_logs
            verify_privacyi_dlp_logs(driver, channel="Copy", expect_blocked=1, expect_allowed=1)

        finally:
            # 드라이버 정리
            try:
                driver.quit()
                print("✓ 드라이버 종료 완료")
            except:
                pass

        # Postcondition: Finder 창 닫기
        close_all_finders()

        print("\n=== ED_6930_1 테스트 완료 ===\n")

    @pytest.mark.dlp
    def test_ED_6932_1_print_prevent(self):
        """
        Scenario: ED_6932_1 - Print 차단 및 승인 후 프린트
          Given Privacy-i 에이전트가 실행 중이고 Print 차단 정책이 적용되어 있다
          And 테스트 파일(1.텍스트(ANSI).txt)이 존재한다

          When 텍스트 파일을 열고 프린트를 시도하면
          Then 에이전트 승인 요청 다이얼로그가 나타난다

          When 승인 요청 버튼을 클릭하면
          Then DLPCenter 결재 페이지가 새 창으로 열린다

          When DLPCenter에서 결재 요청을 작성하고 승인하면
          Then 결재가 정상적으로 생성된다
          And 프린트 에러 알림창이 나타난다

          When 다시 파일을 열고 프린트를 시도하면
          Then 승인된 상태이므로 프린트 작업이 대기열에 추가된다
        """
        print("\n=== ED_6932_1 테스트 시작 ===\n")

        # Precondition: Chrome 창 닫기
        close_non_selenium_chrome()

        # 테스트 파일 경로
        test_file = "/Users/aqa/test_data_dlp/discover/1.basic/1.Contents/1.텍스트/1.텍스트(ANSI).txt"

        # Step 1: 드라이버 생성 (승인 요청 버튼 클릭 전에 미리 생성하여 대기)
        print("\n--- DLPCenter 결재 처리를 위한 드라이버 생성 ---")
        options = webdriver.ChromeOptions()
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--window-position=-2000,-2000')  # 화면 밖에서 시작

        # 팝업 허용
        prefs = {
            "profile.default_content_setting_values.popups": 1
        }
        options.add_experimental_option("prefs", prefs)

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        print("✓ 드라이버 생성 완료 (백그라운드)")

        try:
            # Step 2: 테스트 파일 열기
            print("\n--- 첫 번째 프린트 시도 (차단될 것으로 예상) ---")
            open_file(test_file)
            time.sleep(2)

            # Step 3: 프린트 단축키 입력 및 프린트 실행 (Cmd+P)
            open_print_dialog_and_print()
            time.sleep(5)

            # Step 4: 현재 창 핸들 저장 (승인 요청 버튼 클릭 전)
            print("\n--- DLPCenter 결재 페이지 대기 준비 ---")
            main_window = driver.current_window_handle
            current_handles = driver.window_handles
            print(f"✓ 현재 창 핸들 수: {len(current_handles)}")

            # Step 5: 승인 요청 다이얼로그에서 승인 요청 버튼 클릭
            check_approval_request_dialog()

            # Step 6: DLPCenter 결재 페이지로 전환 (새 창 대기)
            print("\n--- DLPCenter 결재 페이지 대기 ---")

            approval_window = None
            try:
                # 새 창이 열릴 때까지 대기 (최대 60초)
                WebDriverWait(driver, 60).until(EC.new_window_is_opened(current_handles))

                # 새 창 핸들 찾기
                new_handles = driver.window_handles
                approval_window = next((handle for handle in new_handles if handle not in current_handles), None)

                if approval_window:
                    driver.switch_to.window(approval_window)
                    print("✓ DLPCenter 결재 페이지로 전환")
            except Exception as e:
                print(f"⚠️  새 창 감지 실패: {e}")

            # Step 7: DLPCenter에서 결재 요청 작성
            if approval_window:
                time.sleep(3)

                try:
                    from datetime import datetime, timedelta

                    # 제목 입력
                    subject_input = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.ID, 'decideSubject'))
                    )
                    subject_input.send_keys('Print 차단 결재요청 (자동화테스트) - 제목')
                    print("✓ 제목 입력")

                    # 요청 사유 입력
                    comment_input = driver.find_element(By.ID, 'reqComment')
                    comment_input.send_keys('Print 차단 결재요청 (자동화테스트) - 요청 사유')
                    print("✓ 요청 사유 입력")

                    # 유효기간 설정 (오늘 날짜, 현재 시간 ~ 5분 후)
                    now = datetime.now()
                    end_time = now + timedelta(minutes=5)

                    today_date = now.strftime('%Y-%m-%d')
                    start_time_str = now.strftime('%H:%M')
                    end_time_str = end_time.strftime('%H:%M')

                    # 끝나는 날짜 설정 (오늘)
                    try:
                        end_date_input = driver.find_element(By.ID, 'endDate')
                        driver.execute_script("arguments[0].value = arguments[1];", end_date_input, today_date)
                        print(f"✓ 끝나는 날짜 설정: {today_date}")
                    except Exception as e:
                        print(f"⚠️  끝나는 날짜 설정 실패: {e}")

                    # 끝나는 시간 설정 (시작 시간 + 5분)
                    try:
                        end_time_input = driver.find_element(By.ID, 'endTime')
                        driver.execute_script("arguments[0].value = arguments[1];", end_time_input, end_time_str)
                        print(f"✓ 끝나는 시간 설정: {end_time_str} (시작: {start_time_str}, +5분)")
                    except Exception as e:
                        print(f"⚠️  끝나는 시간 설정 실패: {e}")

                    time.sleep(1)

                    # 승인 요청 버튼 클릭
                    request_ok_button = driver.find_element(By.CSS_SELECTOR, 'div [name="requestOk"]')
                    request_ok_button.click()
                    print("✓ 승인 요청 버튼 클릭")

                    time.sleep(1)

                    # 완료 버튼 클릭
                    complete_button = driver.find_element(By.CSS_SELECTOR, 'p [name="btn_PopOK"][style*="cursor: pointer"]')
                    complete_button.click()
                    print("✓ 완료 버튼 클릭")

                    time.sleep(10)

                    # 결재 요청이 생성되었는지 확인
                    first_cell = driver.find_element(By.CSS_SELECTOR, '#smstable tbody tr:nth-child(1) td:nth-child(1)').text
                    assert 'Print' in first_cell or '자동화테스트' in first_cell
                    print("✓ 결재 요청 생성 확인")

                except Exception as e:
                    print(f"⚠️  결재 페이지 처리 중 오류: {e}")
                    print("⚠️  수동으로 결재 요청을 완료해주세요 (30초 대기)...")
                    time.sleep(30)

                finally:
                    # 결재 창 닫고 원래 창으로 복귀
                    try:
                        driver.switch_to.window(main_window)
                        print("✓ 원래 창으로 복귀")

                        if approval_window and approval_window in driver.window_handles:
                            driver.switch_to.window(approval_window)
                            driver.close()
                            driver.switch_to.window(main_window)
                            print("✓ 결재 창 닫기 완료")
                    except Exception as e:
                        print(f"⚠️  결재 창 닫기 중 오류: {e}")
                        driver.switch_to.window(main_window)

            else:
                print("⚠️  새 창이 열리지 않았습니다. 수동으로 결재 요청을 완료해주세요 (60초 대기)...")
                time.sleep(60)

            # Step 8: 프린트 에러 알림창 닫기
            print("\n--- 프린트 에러 알림창 처리 ---")
            close_print_error_alert()
            time.sleep(2)

            # Step 9: 텍스트 에디터 종료
            print("\n--- 텍스트 에디터 종료 ---")
            close_text_edit()
            time.sleep(2)

            # Step 10: 승인 후 다시 파일 열고 프린트 시도
            print("\n--- 승인 후 두 번째 프린트 시도 ---")
            open_file(test_file)
            time.sleep(2)

            # 프린트 다이얼로그 열기 및 프린트 실행
            open_print_dialog_and_print()
            time.sleep(5)

            # Step 11: 프린트 대기열 확인
            print("\n--- 프린트 대기열 확인 ---")
            if check_print_queue("1.텍스트(ANSI).txt"):
                print("✓ 프린트 작업이 대기열에 추가됨")
            else:
                print("⚠️  프린트 대기열에서 작업을 찾을 수 없습니다")

            # 텍스트 에디터 종료
            close_text_edit()

            # Step 12: Privacy-i 로그 조회 확인
            from helpers.setup import verify_privacyi_dlp_logs
            verify_privacyi_dlp_logs(driver, channel="Print", expect_blocked=1, expect_allowed=1)

        finally:
            # 드라이버 정리
            try:
                driver.quit()
                print("✓ 드라이버 종료 완료")
            except:
                pass

        # Postcondition: 텍스트 에디터 종료
        try:
            close_text_edit()
        except:
            pass

        print("\n=== ED_6932_1 테스트 완료 ===\n")

    @pytest.mark.dlp
    def test_ED_6934_1_application_control(self, driver):
        """
        Scenario: ED_6934_1 - Application Control (카카오톡 실행 차단)

        Steps:
        0. aqa2 계정으로 재로그인 (Application Control 정책 적용)
        1. 카카오톡 실행 시도
        2. DLP 애플리케이션 실행 차단 확인
        3. 카카오톡이 실제로 실행되지 않았는지 확인
        """
        print("\n=== ED_6934_1 테스트 시작 ===\n")

        from helpers.setup import (
            open_kakaotalk,
            check_kakaotalk_running,
            close_kakaotalk,
            login_privacyi,
            verify_privacyi_dlp_logs
        )

        # Step 0: aqa2 계정으로 재로그인
        print("📌 Step 0: aqa2 계정으로 재로그인 (Application Control 정책)")
        login_privacyi(driver, username="aqa2", password="sms980502!")
        time.sleep(2)

        # Precondition: 카카오톡이 이미 실행 중이면 종료
        if check_kakaotalk_running():
            print("📌 Precondition: 카카오톡이 실행 중이므로 종료합니다")
            close_kakaotalk()
            time.sleep(2)

        try:
            # Step 1: 카카오톡 실행 시도
            print("\n📌 Step 1: 카카오톡 실행 시도")
            try:
                open_kakaotalk()
                time.sleep(3)
            except Exception as e:
                print(f"⚠️  카카오톡 실행 명령 중 오류 (DLP 차단으로 인해 정상일 수 있음): {e}")

            # Step 2: 카카오톡이 실제로 실행되지 않았는지 확인
            print("\n📌 Step 2: 카카오톡 실행 상태 확인")
            time.sleep(2)

            is_running = check_kakaotalk_running()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not is_running:
                print("✅ 카카오톡이 실행되지 않았습니다 (차단 성공)")
            else:
                print("❌ 카카오톡이 실행되었습니다 (차단 실패)")
                pytest.fail("카카오톡이 차단되지 않고 실행되었습니다")

            # Step 3: Privacy-i 로그 조회
            verify_privacyi_dlp_logs(driver, channel="Application", expect_blocked=1)

        finally:
            # Postcondition: 카카오톡이 실행 중이면 종료
            try:
                if check_kakaotalk_running():
                    print("\n📌 Postcondition: 카카오톡 종료")
                    close_kakaotalk()
            except:
                pass

        print("\n=== ED_6934_1 테스트 완료 ===\n")
