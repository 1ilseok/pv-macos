"""
DLP Control 기능 테스트 (Selenium)

Privacy-i의 DLP Application Control 기능 테스트
- 애플리케이션 실행 차단

계정: aqa2/sms980502!
"""

import pytest
import time
from helpers.setup import (
    open_kakaotalk,
    check_kakaotalk_running,
    close_kakaotalk,
    check_wwan_status,
    enable_wwan,
    insert_usb_drive,
    eject_usb_drive,
    insert_iphone,
    eject_iphone,
    insert_android_phone,
    eject_android_phone,
    check_bluetooth_status,
    enable_bluetooth,
    check_file_sharing_status,
    enable_file_sharing,
    check_remote_management_status,
    enable_remote_management,
    check_wifi_status,
    enable_wifi,
    verify_privacyi_dlp_logs,
    login_privacyi
)


@pytest.mark.dlp_control
class TestDLPControl:
    """DLP Control 기능 테스트 모음 (aqa2 계정)"""

    def test_ED_6968_1_media_cd(self, driver):
        """
        Scenario: ED_6968_1 - CD/DVD 차단

        Steps:
        1. aqa2 계정 전환 후 60초 대기 (정책 적용 및 CD eject 대기)
        2. Privacy-i 로그 조회 (Device\\CD/DVD 확인)

        사전 조건:
        - CD롬이 물리적으로 장비에 연결되어 있어야 함
        - CD 디스크가 삽입된 상태
        - aqa 계정에서는 CD/DVD 통제 정책 없음
        - aqa2 계정 전환 시 정책 적용되어 자동으로 CD eject됨

        Note: DLP Control 첫 번째 TC로 실행되어야 함 (계정 전환 직후)
        """
        print("\n=== ED_6968_1 테스트 시작 ===\n")

        try:
            # Step 1: 계정 전환 후 대기 (정책 적용 및 CD eject 대기)
            print("\n📌 Step 1: aqa2 계정 전환 완료, 60초 대기 (정책 적용 및 CD eject 대기)")
            print("   - aqa2 계정으로 로그인되었습니다 (fixture에서 자동 처리)")
            print("   - CD/DVD 통제 정책이 적용되면 CD롬이 자동으로 디스크를 eject합니다")
            time.sleep(60)

            # Step 2: Privacy-i 로그 조회
            print("\n📌 Step 2: Privacy-i 로그 조회")
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_detail="Device\\CD/DVD"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6968_1 테스트 완료 ===\n")

    def test_ED_6934_1_application_control(self, driver):
        """
        Scenario: ED_6934_1 - Application Control (카카오톡 실행 차단)

        Steps:
        1. 카카오톡 실행 시도
        2. 카카오톡이 실제로 실행되지 않았는지 확인
        3. Privacy-i 로그 조회
        """
        print("\n=== ED_6934_1 테스트 시작 ===\n")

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
                time.sleep(5)
            except Exception as e:
                print(f"⚠️  카카오톡 실행 명령 중 오류 (DLP 차단으로 인해 정상일 수 있음): {e}")

            # Step 2: 카카오톡이 실제로 실행되지 않았는지 확인
            print("\n📌 Step 2: 카카오톡 실행 상태 확인")
            is_running = check_kakaotalk_running()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not is_running:
                print("✅ 카카오톡이 실행되지 않았습니다 (차단 성공)")
            else:
                print("❌ 카카오톡이 실행되었습니다 (차단 실패)")
                pytest.fail("카카오톡이 차단되지 않고 실행되었습니다")

            # Step 3: Privacy-i 로그 조회
            verify_privacyi_dlp_logs(
                driver,
                channel="Application",
                expect_blocked=1,
                blocked_detail="/Applications/KakaoTalk.app/Contents/MacOS/KakaoTalk"
            )

        finally:
            # Postcondition: 카카오톡이 실행 중이면 종료
            try:
                if check_kakaotalk_running():
                    print("\n📌 Postcondition: 카카오톡 종료")
                    close_kakaotalk()
            except:
                pass

        print("\n=== ED_6934_1 테스트 완료 ===\n")

    def test_ED_6935_1_media_wwan_tethering(self, driver):
        """
        Scenario: ED_6935_1 - WWAN/Tethering 차단

        Steps:
        1. WWAN 상태 확인 (차단 정책으로 인해 off 상태여야 함)
        2. WWAN 활성화 시도
        3. 30초 대기
        4. WWAN 상태 재확인 (정책에 의해 자동으로 off되어야 함)
        5. Privacy-i 로그 조회
        """
        print("\n=== ED_6935_1 테스트 시작 ===\n")

        try:
            # Step 1: WWAN 초기 상태 확인
            print("\n📌 Step 1: WWAN 초기 상태 확인")
            initial_status = check_wwan_status()

            if initial_status:
                print("⚠️  WWAN이 이미 활성화되어 있습니다 (정책이 적용되지 않은 상태)")
            else:
                print("✓ WWAN이 비활성화되어 있습니다 (정상)")

            # Step 2: WWAN 활성화 시도
            print("\n📌 Step 2: WWAN 활성화 시도")
            enable_wwan()

            # Step 3: 5초 대기 (정책 적용 대기)
            print("\n📌 Step 3: 5초 대기 (정책 적용 대기)")
            time.sleep(5)

            # Step 4: WWAN 상태 재확인
            print("\n📌 Step 4: WWAN 상태 재확인")
            final_status = check_wwan_status()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not final_status:
                print("✅ WWAN이 자동으로 비활성화되었습니다 (차단 성공)")
            else:
                print("❌ WWAN이 여전히 활성화되어 있습니다 (차단 실패)")
                pytest.fail("WWAN이 정책에 의해 차단되지 않았습니다")

            # Step 5: Privacy-i 로그 조회
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="NDIS\\WWAN"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6935_1 테스트 완료 ===\n")

    @pytest.mark.skip(reason="구현 예정")
    def test_ED_6961_1_media_airdrop(self, driver):
        """
        Scenario: ED_6961_1 - Airdrop 차단

        TODO: 구현 예정
        """
        pass

    def test_ED_6962_1_media_usb_drive(self, driver):
        """
        Scenario: ED_6962_1 - USB Drive 차단

        Steps:
        1. USB 드라이브 삽입
        2. USB 드라이브 제거
        3. Privacy-i 로그 조회
        """
        print("\n=== ED_6962_1 테스트 시작 ===\n")

        try:
            # Step 1: USB 드라이브 삽입
            print("\n📌 Step 1: USB 드라이브 삽입")
            insert_usb_drive()

            # Step 2: USB 드라이브 제거
            print("\n📌 Step 2: USB 드라이브 제거")
            eject_usb_drive()

            # Step 3: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="Finder",
                blocked_detail="Drive\\RemovableMedia"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6962_1 테스트 완료 ===\n")

    def test_ED_6963_1_media_bluetooth(self, driver):
        """
        Scenario: ED_6963_1 - Bluetooth 차단

        Steps:
        1. Bluetooth 상태 확인 (차단 정책으로 인해 off 상태여야 함)
        2. Bluetooth 활성화 시도
        3. 30초 대기
        4. Bluetooth 상태 재확인 (정책에 의해 자동으로 off되어야 함)
        5. Privacy-i 로그 조회
        """
        print("\n=== ED_6963_1 테스트 시작 ===\n")

        try:
            # Step 1: Bluetooth 초기 상태 확인
            print("\n📌 Step 1: Bluetooth 초기 상태 확인")
            initial_status = check_bluetooth_status()

            if initial_status:
                print("⚠️  Bluetooth가 이미 활성화되어 있습니다 (정책이 적용되지 않은 상태)")
            else:
                print("✓ Bluetooth가 비활성화되어 있습니다 (정상)")

            # Step 2: Bluetooth 활성화 시도
            print("\n📌 Step 2: Bluetooth 활성화 시도")
            enable_bluetooth()

            # Step 3: 5초 대기 (정책 적용 대기)
            print("\n📌 Step 3: 5초 대기 (정책 적용 대기)")
            time.sleep(5)

            # Step 4: Bluetooth 상태 재확인
            print("\n📌 Step 4: Bluetooth 상태 재확인")
            final_status = check_bluetooth_status()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not final_status:
                print("✅ Bluetooth가 자동으로 비활성화되었습니다 (차단 성공)")
            else:
                print("❌ Bluetooth가 여전히 활성화되어 있습니다 (차단 실패)")
                pytest.fail("Bluetooth가 정책에 의해 차단되지 않았습니다")

            # Step 5: Privacy-i 로그 조회
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="Device\\Bluetooth"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6963_1 테스트 완료 ===\n")

    def test_ED_6964_1_media_file_sharing(self, driver):
        """
        Scenario: ED_6964_1 - File Sharing 차단

        Steps:
        1. File Sharing 상태 확인 (차단 정책으로 인해 off 상태여야 함)
        2. File Sharing 활성화 시도
        3. 60초 대기 (기존 스크립트 기준)
        4. Privacy-i 로그 조회
        """
        print("\n=== ED_6964_1 테스트 시작 ===\n")

        try:
            # Step 1: File Sharing 초기 상태 확인
            print("\n📌 Step 1: File Sharing 초기 상태 확인")
            initial_status = check_file_sharing_status()

            if initial_status:
                print("⚠️  File Sharing이 이미 활성화되어 있습니다 (정책이 적용되지 않은 상태)")
            else:
                print("✓ File Sharing이 비활성화되어 있습니다 (정상)")

            # Step 2: File Sharing 활성화 시도
            print("\n📌 Step 2: File Sharing 활성화 시도")
            enable_file_sharing()

            # Step 3: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="Share\\FileSharing"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6964_1 테스트 완료 ===\n")

    def test_ED_6965_1_media_remote_management(self, driver):
        """
        Scenario: ED_6965_1 - Remote Management 차단

        Steps:
        1. Remote Management 상태 확인 (차단 정책으로 인해 off 상태여야 함)
        2. Remote Management 활성화 시도
        3. 5초 대기
        4. Remote Management 상태 재확인 (정책에 의해 자동으로 off되어야 함)
        5. Privacy-i 로그 조회
        """
        print("\n=== ED_6965_1 테스트 시작 ===\n")

        try:
            # Step 1: Remote Management 초기 상태 확인
            print("\n📌 Step 1: Remote Management 초기 상태 확인")
            initial_status = check_remote_management_status()

            if initial_status:
                print("⚠️  Remote Management가 이미 활성화되어 있습니다 (정책이 적용되지 않은 상태)")
            else:
                print("✓ Remote Management가 비활성화되어 있습니다 (정상)")

            # Step 2: Remote Management 활성화 시도
            print("\n📌 Step 2: Remote Management 활성화 시도")
            enable_remote_management()

            # Step 3: 5초 대기 (정책 적용 대기)
            print("\n📌 Step 3: 5초 대기 (정책 적용 대기)")
            time.sleep(5)

            # Step 4: Remote Management 상태 재확인
            print("\n📌 Step 4: Remote Management 상태 재확인")
            final_status = check_remote_management_status()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not final_status:
                print("✅ Remote Management가 자동으로 비활성화되었습니다 (차단 성공)")
            else:
                print("❌ Remote Management가 여전히 활성화되어 있습니다 (차단 실패)")
                pytest.fail("Remote Management가 정책에 의해 차단되지 않았습니다")

            # Step 5: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="Share\\RemoteManagement"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6965_1 테스트 완료 ===\n")

    #@pytest.mark.skip(reason="WiFi 끄기 실행 불가 환경, 로그 내용 추후 개발")
    def test_ED_6967_1_media_wifi(self, driver):
        """
        Scenario: ED_6967_1 - WiFi 차단

        Steps:
        1. WiFi 상태 확인 (차단 정책으로 인해 off 상태여야 함)
        2. WiFi 활성화 시도
        3. 5초 대기
        4. WiFi 상태 재확인 (정책에 의해 자동으로 off되어야 함)
        5. Privacy-i 로그 조회

        Note: 개발 환경에서 WiFi를 끌 수 없으므로 skip 처리
              명령어: networksetup -setairportpower en1 on/off
        """
        print("\n=== ED_6967_1 테스트 시작 ===\n")

        try:
            # Step 1: WiFi 초기 상태 확인
            print("\n📌 Step 1: WiFi 초기 상태 확인")
            initial_status = check_wifi_status()

            if initial_status:
                print("⚠️  WiFi가 이미 활성화되어 있습니다 (정책이 적용되지 않은 상태)")
            else:
                print("✓ WiFi가 비활성화되어 있습니다 (정상)")

            # Step 2: WiFi 활성화 시도
            print("\n📌 Step 2: WiFi 활성화 시도")
            enable_wifi()

            # Step 3: 5초 대기 (정책 적용 대기)
            print("\n📌 Step 3: 5초 대기 (정책 적용 대기)")
            time.sleep(20)

            # Step 4: WiFi 상태 재확인
            print("\n📌 Step 4: WiFi 상태 재확인")
            final_status = check_wifi_status()

            # 검증
            print("\n=== 테스트 결과 검증 ===")

            if not final_status:
                print("✅ WiFi가 자동으로 비활성화되었습니다 (차단 성공)")
            else:
                print("❌ WiFi가 여전히 활성화되어 있습니다 (차단 실패)")
                pytest.fail("WiFi가 정책에 의해 차단되지 않았습니다")

            # Step 5: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="NDIS\\WLAN"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6967_1 테스트 완료 ===\n")

    def test_ED_6969_1_media_mobile_storage_iphone(self, driver):
        """
        Scenario: ED_6969_1 - Mobile Storage (iPhone) 차단

        Steps:
        1. iPhone 삽입 시뮬레이션 (uhubctl)
        2. iPhone 제거 및 재연결 (uhubctl cycle)
        3. Privacy-i 로그 조회

        사전 조건:
        - iPhone이 USB 허브에 물리적으로 연결되어 있어야 함
        - ⚠️ CRITICAL: iPhone의 화면 잠금이 해제된 상태여야 합니다 (Trust This Computer)
        - 허브: 0-1, 포트: 3

        Note: uhubctl를 사용하여 iPhone USB 포트 전원을 제어합니다
        """
        print("\n=== ED_6969_1 테스트 시작 ===\n")
        print("⚠️  사전 조건: iPhone 화면 잠금이 해제된 상태여야 합니다!")

        try:
            # Step 1: iPhone 삽입 (전원 켜기)
            print("\n📌 Step 1: iPhone 삽입")
            insert_iphone()

            # Step 2: iPhone 제거 및 재연결
            print("\n📌 Step 2: iPhone 제거 및 재연결")
            eject_iphone()

            # Step 3: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="iPhone"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise

        print("\n=== ED_6969_1 테스트 완료 ===\n")

    def test_ED_6969_2_media_mobile_storage_android(self, driver):
        """
        Scenario: ED_6969_2 - Mobile Storage (Android Phone) 차단

        Steps:
        1. Android Phone 삽입 시뮬레이션 (uhubctl)
        2. Android Phone 제거 및 재연결 (uhubctl cycle)
        3. Privacy-i 로그 조회

        사전 조건:
        - LG Android Phone이 USB 허브에 물리적으로 연결되어 있어야 함
        - ⚠️ CRITICAL: Android Phone의 화면 잠금이 해제되고 USB 디버깅이 허용된 상태여야 합니다
        - 허브: 0-1, 포트: 2

        Note: uhubctl를 사용하여 Android Phone USB 포트 전원을 제어합니다
        """
        print("\n=== ED_6969_2 테스트 시작 ===\n")
        print("⚠️  사전 조건: Android Phone 화면 잠금 해제 및 USB 디버깅 허용!")

        try:
            # Step 1: Android Phone 삽입 (전원 켜기)
            print("\n📌 Step 1: Android Phone 삽입")
            insert_android_phone()

            # Step 2: Android Phone 제거 및 재연결
            print("\n📌 Step 2: Android Phone 제거 및 재연결")
            eject_android_phone()

            # Step 3: Privacy-i 로그 조회
            time.sleep(5)
            verify_privacyi_dlp_logs(
                driver,
                channel="Media",
                expect_blocked=1,
                blocked_content="kernel_task",
                blocked_detail="LG"
            )

        except Exception as e:
            print(f"❌ 테스트 중 오류 발생: {e}")
            raise
        finally:
            # DLP Control 테스트 완료 후 aqa 계정으로 전환
            print("\n📌 DLP Control 테스트 완료 - aqa 계정으로 전환")
            login_privacyi(driver, username="aqa", password="sms980502!")
            print("✓ aqa 계정으로 전환 완료")

        print("\n=== ED_6969_2 테스트 완료 ===\n")
