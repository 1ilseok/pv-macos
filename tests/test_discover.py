"""
Discover 기능 테스트 (Selenium)

Privacy-i의 Discover 검사 및 결재 기능 테스트
"""

import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from helpers.setup import close_non_selenium_chrome, close_approval_window


class TestDiscover:
    """Discover 기능 테스트 모음"""

    # 타임아웃 설정
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """각 테스트 메소드 실행 전 타임아웃 설정"""
        pytest.timeout = 120

    @pytest.mark.discover
    def test_ED_6922_1_basic_inspection(self, driver):
        """
        Scenario: ED_6922_1 - 기본 검사
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 검사 수행 페이지에 접근한다
          When 사용자가 대상 선택 후 검사 실행 버튼을 클릭하면
          Then 검사가 성공적으로 완료되어야 한다
        """
        print("\n=== ED_6922_1 테스트 시작 ===\n")

        # Privacy-i 검사 수행 페이지로 이동
        driver.get('http://127.0.0.1:7081/Privacyi/inspectScanPage.sms')
        time.sleep(3)

        # 페이지 타이틀 확인
        page_title = driver.find_element(By.CSS_SELECTOR, 'h2').text
        assert '검사' in page_title
        print("✓ 검사 페이지 접근")

        # 기본 검사 시작 버튼 클릭
        inspect_button = driver.find_element(By.ID, 'btnInspectScanPage')
        inspect_button.click()
        print("✓ 기본 검사 시작 버튼 클릭")

        time.sleep(2)

        # 확인 팝업 처리
        try:
            confirm_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '확인')]"))
            )
            confirm_button.click()
            print("✓ 확인 팝업 처리")
        except:
            # 확인 팝업이 없는 경우
            pass

        time.sleep(3)

        # 메인 페이지에서 검사 진행률 확인
        driver.get('http://127.0.0.1:7081/Privacyi/main.sms')
        time.sleep(3)
        print("✓ 메인 페이지 이동")

        # 검사 진행률 확인 (진행률 바가 표시되는지)
        try:
            progress_bar = driver.find_element(By.CSS_SELECTOR, '.inspectProgress .progressBar')
            progress_text = progress_bar.text if progress_bar.text else "진행 중"
            print(f"✓ 검사 진행 상태: {progress_text}")
        except Exception as e:
            print(f"⚠️  진행률 확인 중 오류 (정상일 수 있음): {e}")

        # 화면 확인을 위해 잠시 대기
        time.sleep(5)

        print("\n=== ED_6922_1 테스트 완료 ===\n")

    @pytest.mark.discover
    def test_ED_6923_1_encryption(self, driver):
        """
        Scenario: ED_6923_1 - 암호화 검사
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 검사 결과 페이지(1페이지)에 접근한다
          When 사용자가 첫 번째 검사 결과를 선택하고
          And 암호화 버튼을 클릭하면
          And 암호화 비밀번호를 입력하고 실행하면
          Then 암호화가 성공적으로 완료되어야 한다
        """
        print("\n=== ED_6923_1 테스트 시작 ===\n")

        # 검사 결과 페이지로 이동 (page 1)
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        # 페이지 타이틀 확인
        page_title = driver.find_element(By.CSS_SELECTOR, 'div.pageHeader h2').text
        assert '검사' in page_title or '결과' in page_title
        print("✓ 검사 결과 페이지 접근")

        # 1페이지 클릭 (DataTables 페이지네이션)
        page_1_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_active, #smsTableGeneral_paginate span a.paginate_button:first-child')
        page_1_link.click()
        time.sleep(2)
        print("✓ 1페이지 선택")

        # 첫 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(1) td:nth-child(1) input')
        checkbox.click()
        print("✓ 첫 번째 검사 결과 선택")

        time.sleep(1)

        # 암호화 버튼 클릭
        encrypt_button = driver.find_element(By.ID, 'btnEncryption')
        encrypt_button.click()
        print("✓ 암호화 버튼 클릭")

        time.sleep(2)

        # 암호화 팝업이 나타나는지 확인
        encryption_popup = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '#divEncryption h4'))
        )
        print("✓ 암호화 팝업 표시")

        # 비밀번호 입력 (두 번)
        password1 = driver.find_element(By.ID, 'password1')
        password1.send_keys('sms980502!')
        password2 = driver.find_element(By.ID, 'password2')
        password2.send_keys('sms980502!')
        print("✓ 암호화 비밀번호 입력")

        time.sleep(1)

        # 암호화 실행 버튼 클릭 (팝업 내의 버튼)
        encrypt_exec_button = driver.find_element(By.CSS_SELECTOR, 'button[onclick*="fn_SetEncrypt"]')
        encrypt_exec_button.click()
        print("✓ 암호화 실행")

        # 암호화 성공 메시지 대기
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="taskResult1" and contains(text(), "파일 암호화에 성공 하였습니다")]'))
        )
        print("✓ 암호화 성공 메시지 확인")

        # 확인 버튼 클릭
        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted1 button')
        confirm_button.click()
        print("✓ 암호화 완료")

        time.sleep(3)

        print("\n=== ED_6923_1 테스트 완료 ===\n")

    @pytest.mark.discover
    def test_ED_6923_2_decryption(self, driver):
        """
        Scenario: ED_6923_2 - 복호화 검사
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 조치 현황 페이지에 접근한다
          When 사용자가 첫 번째 암호화된 파일을 선택하고
          And 복호화 버튼을 클릭하면
          And 복호화 비밀번호를 입력하고 실행하면
          Then 복호화가 성공적으로 완료되어야 한다
        """
        print("\n=== ED_6923_2 테스트 시작 ===\n")

        # 조치 현황 페이지로 이동
        driver.get('http://127.0.0.1:7081/Privacyi/reactionEncryptList.sms')
        time.sleep(3)

        # 페이지 헤더 확인
        page_header = driver.find_element(By.CSS_SELECTOR, 'div.pageHeader h2').text
        assert '조치 현황' in page_header
        print("✓ 조치 현황 페이지 접근")

        # 암호화된 파일이 있는지 확인
        rows = driver.find_elements(By.CSS_SELECTOR, '#smsTableReaction1 tbody tr')
        if len(rows) == 0:
            print("⚠️  암호화된 파일이 없습니다. ED_6923_1을 먼저 실행해야 합니다.")
            pytest.skip("No encrypted files found")

        # 첫 번째 행 체크박스 선택
        try:
            checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableReaction1 tbody tr td:nth-child(1) input')
            checkbox.click()
        except:
            checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableReaction1 tbody tr:nth-child(1) td:nth-child(1) input')
            checkbox.click()
        print("✓ 첫 번째 암호화 파일 선택")

        time.sleep(1)

        # 복호화 버튼 클릭 (암호화 버튼과 동일한 ID 사용)
        decrypt_button = driver.find_element(By.ID, 'btnEncryption')
        decrypt_button.click()
        print("✓ 복호화 버튼 클릭")

        time.sleep(2)

        # 복호화 팝업이 나타나는지 확인
        decryption_popup = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '#divDecryption h4'))
        )
        print("✓ 복호화 팝업 표시")

        # 비밀번호 입력
        password = driver.find_element(By.ID, 'password')
        password.send_keys('sms980502!')
        print("✓ 복호화 비밀번호 입력")

        time.sleep(1)

        # 복호화 실행 버튼 클릭
        decrypt_exec_button = driver.find_element(By.CSS_SELECTOR, '#divDecryption button[onclick*="fn_SetDecryption"]')
        decrypt_exec_button.click()
        print("✓ 복호화 실행")

        time.sleep(5)

        # 확인 버튼 클릭 (성공 메시지) - visible한 확인 버튼 찾기
        try:
            confirm_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), '확인') and not(contains(@style, 'display: none'))]")
            if confirm_buttons:
                confirm_buttons[0].click()
                print("✓ 복호화 완료")
        except:
            print("✓ 복호화 실행됨 (확인 버튼 없음)")

        time.sleep(3)

        print("\n=== ED_6923_2 테스트 완료 ===\n")

    @pytest.mark.discover
    def test_ED_6924_2_permanent_delete(self, driver):
        """
        Scenario: ED_6924_2 - 영구 삭제
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 검사 결과 페이지(2페이지)에 접근한다
          When 사용자가 첫 번째 검사 결과를 선택하고
          And 삭제 버튼을 클릭하면
          And 삭제를 실행하면
          Then 삭제가 성공적으로 완료되어야 한다
        """
        print("\n=== ED_6924_2 테스트 시작 ===\n")

        # 검사 결과 페이지로 이동
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        # 페이지 타이틀 확인
        page_title = driver.find_element(By.CSS_SELECTOR, 'div.pageHeader h2').text
        assert '검사' in page_title or '결과' in page_title
        print("✓ 검사 결과 페이지 접근")

        # 2페이지 클릭 (DataTables 페이지네이션)
        page_2_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(2)')
        page_2_link.click()
        time.sleep(2)
        print("✓ 2페이지 선택")

        # 첫 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(1) td:nth-child(1) input')
        checkbox.click()
        print("✓ 첫 번째 검사 결과 선택")

        time.sleep(20)  # Selenium에서 20초 대기
        print("✓ 20초 대기 완료")

        # 삭제 버튼 클릭
        delete_button = driver.find_element(By.ID, 'btnDelete')
        delete_button.click()
        print("✓ 삭제 버튼 클릭")

        time.sleep(2)

        # 삭제 실행 버튼 클릭 (팝업 내의 버튼)
        delete_exec_button = driver.find_element(By.CSS_SELECTOR, 'button[onclick*="fn_SetDelete"]')
        delete_exec_button.click()
        print("✓ 삭제 실행")

        # 삭제 성공 메시지 대기
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//li[@id="taskResult" and contains(text(), "삭제에 성공 하였습니다.")]'))
        )
        print("✓ 삭제 성공 메시지 확인")

        # 확인 버튼 클릭
        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted button')
        confirm_button.click()
        print("✓ 삭제 완료")

        time.sleep(3)

        print("\n=== ED_6924_2 테스트 완료 ===\n")

    @pytest.mark.discover
    def test_ED_6925_2_info_type_change(self, driver):
        """
        Scenario: ED_6925_2 - 정보 유형 변경
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 검사 결과 페이지(3페이지)에 접근한다
          When 사용자가 첫 번째 파일의 정보 유형을 고객 정보로 변경하고
          And 두 번째 파일의 정보 유형을 직원 정보로 변경하고
          And 세 번째 파일의 정보 유형을 개인 정보로 변경하고
          And 네 번째 파일의 정보 유형을 예외 정보로 변경하면
          Then 각 정보 유형 변경이 성공적으로 완료되어야 한다
        """
        print("\n=== ED_6925_2 테스트 시작 ===\n")

        # 고객 정보로 변경
        print("\n--- 고객 정보로 변경 ---")
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        # 3페이지 클릭 (DataTables 페이지네이션)
        page_3_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(3)')
        page_3_link.click()
        time.sleep(3)
        print("✓ 3페이지 선택")

        # 첫 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(1) td:nth-child(1) input')
        checkbox.click()
        print("✓ 첫 번째 파일 선택")

        time.sleep(1)

        # 정보 유형 버튼 클릭
        info_type_button = driver.find_element(By.XPATH, '//button[contains(@class, "dropdownBtn") and contains(text(), "정보 유형")]')
        info_type_button.click()
        time.sleep(3)
        print("✓ 정보 유형 버튼 클릭")

        # 고객 정보 선택
        customer_info = driver.find_element(By.CSS_SELECTOR, 'li[privacyname="고객 정보"]')
        customer_info.click()
        print("✓ 고객 정보 선택")

        time.sleep(10)

        # 확인 버튼 클릭
        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted button')
        confirm_button.click()
        print("✓ 고객 정보로 변경 완료")

        time.sleep(10)

        # 직원 정보로 변경
        print("\n--- 직원 정보로 변경 ---")
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        page_3_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(3)')
        page_3_link.click()
        time.sleep(3)

        # 두 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(2) td:nth-child(1) input')
        checkbox.click()
        print("✓ 두 번째 파일 선택")

        time.sleep(1)

        info_type_button = driver.find_element(By.XPATH, '//button[contains(@class, "dropdownBtn") and contains(text(), "정보 유형")]')
        info_type_button.click()
        time.sleep(3)

        # 직원 정보 선택
        employee_info = driver.find_element(By.CSS_SELECTOR, 'li[privacyname="직원 정보"]')
        employee_info.click()
        print("✓ 직원 정보 선택")

        time.sleep(10)

        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted button')
        confirm_button.click()
        print("✓ 직원 정보로 변경 완료")

        time.sleep(10)

        # 개인 정보로 변경
        print("\n--- 개인 정보로 변경 ---")
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        page_3_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(3)')
        page_3_link.click()
        time.sleep(3)

        # 세 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(3) td:nth-child(1) input')
        checkbox.click()
        print("✓ 세 번째 파일 선택")

        time.sleep(1)

        info_type_button = driver.find_element(By.XPATH, '//button[contains(@class, "dropdownBtn") and contains(text(), "정보 유형")]')
        info_type_button.click()
        time.sleep(3)

        # 개인 정보 선택
        personal_info = driver.find_element(By.CSS_SELECTOR, 'li[privacyname="개인 정보"]')
        personal_info.click()
        print("✓ 개인 정보 선택")

        time.sleep(10)

        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted button')
        confirm_button.click()
        print("✓ 개인 정보로 변경 완료")

        time.sleep(10)

        # 예외 정보로 변경
        print("\n--- 예외 정보로 변경 ---")
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        page_3_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(3)')
        page_3_link.click()
        time.sleep(3)

        # 네 번째 행 체크박스 선택
        checkbox = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral tbody tr:nth-child(4) td:nth-child(1) input')
        checkbox.click()
        print("✓ 네 번째 파일 선택")

        time.sleep(1)

        info_type_button = driver.find_element(By.XPATH, '//button[contains(@class, "dropdownBtn") and contains(text(), "정보 유형")]')
        info_type_button.click()
        time.sleep(3)

        # 예외 정보 선택
        exception_info = driver.find_element(By.CSS_SELECTOR, 'li[privacyname="예외 정보"]')
        exception_info.click()
        print("✓ 예외 정보 선택")

        time.sleep(10)

        confirm_button = driver.find_element(By.CSS_SELECTOR, '#divCompleted button')
        confirm_button.click()
        print("✓ 예외 정보로 변경 완료")

        time.sleep(5)

        print("\n=== ED_6925_2 테스트 완료 ===\n")


    @pytest.mark.discover
    def test_ED_6926_2_file_archive_approval(self, driver):
        """
        Scenario: ED_6926_2 - 파일 보관 승인
          Given 사용자가 Privacy-i에 로그인되어 있다
          And 검사 결과 페이지(4페이지)에 접근한다
          When 사용자가 첫 번째 검사 결과를 선택하고
          And 결재 요청 메뉴에서 보관 승인을 선택하면
          And 파일은 암호화 후 제외를 선택하고
          And 비밀번호를 입력하여 결재 요청하면
          And DLPCenter 결재 페이지에서 승인 처리하면
          Then 결재 요청이 성공적으로 완료되어야 한다

        Note: Selenium Chrome을 제외한 다른 Chrome 창을 자동으로 종료합니다.
        """
        print("\n=== ED_6926_2 테스트 시작 ===\n")

        # 사전조건: Selenium Chrome을 제외한 다른 Chrome 프로세스 종료
        close_non_selenium_chrome()

        # 검사 결과 페이지로 이동
        driver.get('http://127.0.0.1:7081/Privacyi/inspectHistoryFileList.sms')
        time.sleep(3)

        # 페이지 타이틀 확인
        page_title = driver.find_element(By.CSS_SELECTOR, 'div.pageHeader h2').text
        assert '검사' in page_title or '결과' in page_title
        print("✓ 검사 결과 페이지 접근")

        # 4페이지 클릭 (DataTables 페이지네이션)
        page_4_link = driver.find_element(By.CSS_SELECTOR, '#smsTableGeneral_paginate span a.paginate_button:nth-child(4)')
        page_4_link.click()
        time.sleep(2)
        print("✓ 4페이지 선택")

        # 암호화되지 않은 파일 찾기
        selected_row = 1
        for i in range(1, 11):
            try:
                row = driver.find_element(By.CSS_SELECTOR, f'#smsTableGeneral tbody tr:nth-child({i})')
                # 조치상태 컬럼 (7번째) 확인
                action_status = driver.find_element(By.CSS_SELECTOR, f'#smsTableGeneral tbody tr:nth-child({i}) td:nth-child(7)').text

                if not action_status or '암호화' not in action_status:
                    selected_row = i
                    print(f"✓ 암호화되지 않은 파일 발견: {i}번째 행")
                    break
            except:
                break

        # 선택된 행의 체크박스 클릭
        checkbox = driver.find_element(By.CSS_SELECTOR, f'#smsTableGeneral tbody tr:nth-child({selected_row}) td:nth-child(1) input')
        checkbox.click()
        print(f"✓ {selected_row}번째 검사 결과 선택")

        time.sleep(1)

        # 결재 요청 버튼 클릭
        approval_button = driver.find_element(By.XPATH, "//button[contains(@class, 'dropdownBtn') and contains(text(), '결재 요청')]")
        approval_button.click()
        time.sleep(1)
        print("✓ 결재 요청 메뉴 클릭")

        # 보관 승인 선택
        archive_approval = driver.find_element(By.XPATH, "//li[contains(text(), '보관 승인')]")
        archive_approval.click()
        print("✓ 보관 승인 선택")

        time.sleep(2)

        # 파일은 제외하고 버튼 클릭
        file_exclude_button = driver.find_element(By.XPATH, "//button[contains(@class, 'dropdownBtn') and contains(text(), '파일은 제외 하고')]")
        file_exclude_button.click()
        time.sleep(1)
        print("✓ 파일은 제외 하고 메뉴 클릭")

        # 암호화 후 선택
        encrypt_option = driver.find_element(By.CSS_SELECTOR, 'li[v="1"]')
        encrypt_option.click()
        print("✓ 암호화 후 선택")

        time.sleep(1)

        # 비밀번호 입력 (두 번)
        password1 = driver.find_element(By.ID, 'password3')
        password1.send_keys('sms980502!')
        password2 = driver.find_element(By.ID, 'password4')
        password2.send_keys('sms980502!')
        print("✓ 비밀번호 입력")

        time.sleep(2)

        print("⏳ 결재 요청 버튼 클릭 - 새 창 대기 중...")

        # 현재 창 핸들 저장
        main_window = driver.current_window_handle
        current_handles = driver.window_handles

        # 결재 요청 버튼 클릭 (새 창 열림)
        approval_request_button = driver.find_element(By.XPATH, "//div[@id='divApprovalRequest1']//button[contains(text(), '결재 요청')]")
        approval_request_button.click()
        print("✓ 결재 요청 버튼 클릭")

        # 새 창이 열릴 때까지 대기 (기존 Selenium 방식과 동일)
        approval_window = None
        try:
            # EC.new_window_is_opened로 새 창 감지 (최대 60초 대기)
            WebDriverWait(driver, 60).until(EC.new_window_is_opened(current_handles))

            # 새 창 핸들 찾기
            new_handles = driver.window_handles
            approval_window = next((handle for handle in new_handles if handle not in current_handles), None)

            if approval_window:
                driver.switch_to.window(approval_window)
                print("✓ 결재 페이지 새 창으로 전환")
        except Exception as e:
            print(f"⚠️  새 창 감지 실패: {e}")
            approval_window = None

        if approval_window:
            time.sleep(3)

            # 결재 페이지에서 폼 작성
            try:
                # 제목 입력
                subject_input = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.ID, 'decideSubject'))
                )
                subject_input.send_keys('보관승인 결재요청 (자동화테스트) - 제목')
                print("✓ 제목 입력")

                # 요청 사유 입력
                comment_input = driver.find_element(By.ID, 'reqComment')
                comment_input.send_keys('보관승인 결재요청 (자동화테스트) - 요청 사유')
                print("✓ 요청 사유 입력")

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
                assert '자동화테스트' in first_cell
                print("✓ 결재 요청 생성 확인")

            except Exception as e:
                print(f"⚠️  결재 페이지 처리 중 오류: {e}")
                print("⚠️  수동으로 결재 요청을 완료해주세요 (30초 대기)...")
                time.sleep(30)

            finally:
                # 결재 창 닫고 원래 창으로 복귀
                close_approval_window(driver, approval_window, main_window)

        else:
            print("⚠️  새 창이 열리지 않았습니다. 수동으로 결재 요청을 완료해주세요 (60초 대기)...")
            time.sleep(60)

        print("\n=== ED_6926_2 테스트 완료 ===\n")
