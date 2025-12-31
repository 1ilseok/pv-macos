"""
테스트 데이터 및 환경 설정 헬퍼 함수들
"""

import subprocess
import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def copy_test_data(source: str, destination: str):
    """
    테스트 데이터 복사
    원본 폴더를 복사하여 테스트 데이터 생성
    """
    print(f"📁 테스트 데이터 복사: {source} → {destination}")

    try:
        # 기존 데이터 삭제
        subprocess.run(['rm', '-rf', destination], check=False)
        # 새 데이터 복사
        subprocess.run(['cp', '-R', source, destination], check=True)
        print("✓ 테스트 데이터 복사 완료")
    except subprocess.CalledProcessError as e:
        print(f"❌ 테스트 데이터 복사 실패: {e}")
        raise


def setup_discover_test_data():
    """
    Discover 테스트 데이터 세팅
    """
    copy_test_data('/Users/aqa/test_data_org', '/Users/aqa/test_data_discover')


def setup_dlp_test_data():
    """
    DLP 테스트 데이터 세팅
    """
    copy_test_data('/Users/aqa/test_data_org', '/Users/aqa/test_data_dlp')


def close_all_finders():
    """
    모든 Finder 창 종료
    """
    print("🔍 모든 Finder 창 종료 중...")

    try:
        script = 'tell application "Finder" to close every window'
        subprocess.run(['osascript', '-e', script], check=False)
        print("✓ Finder 창 종료 완료")
    except Exception as e:
        print(f"⚠️  Finder 종료 실패: {e} (계속 진행)")


def remove_file_in_usb(file_path: str):
    """
    USB에서 파일 삭제
    """
    print(f"🗑️  USB 파일 삭제: {file_path}")

    try:
        subprocess.run(['rm', '-f', file_path], check=False)
        print("✓ USB 파일 삭제 완료")
    except Exception:
        print("✓ USB 파일이 없거나 이미 삭제됨")


def check_file_exists(file_path: str) -> bool:
    """
    파일 존재 여부 확인
    """
    return os.path.exists(file_path)


def open_file(file_path: str):
    """
    파일 열기 (macOS)
    """
    print(f"📄 파일 열기: {file_path}")

    try:
        subprocess.run(['open', file_path], check=True)
        print("✓ 파일 열기 완료")
    except subprocess.CalledProcessError as e:
        print(f"❌ 파일 열기 실패: {e}")
        raise


def open_print_dialog_and_print():
    """
    프린트 다이얼로그 열고 프린트 실행 (macOS TextEdit)

    TextEdit에서 Cmd+P로 프린트 다이얼로그를 열고,
    페이지 범위 라디오 버튼을 선택한 후 프린트 버튼을 클릭합니다.
    """
    print("🖨️  프린트 다이얼로그 열기 및 프린트 실행")

    script = '''
    tell application "TextEdit"
        activate
    end tell
    delay 1

    tell application "System Events"
        tell process "TextEdit"
            -- 메뉴에서 프린트 선택
            click menu item "프린트…" of menu "파일" of menu bar 1
            delay 3

            -- 프린트 다이얼로그(sheet)가 나타날 때까지 대기
            repeat 10 times
                if exists sheet 1 of window 1 then
                    exit repeat
                end if
                delay 0.5
            end repeat

            -- Enter 키나 Cmd+Return으로 프린트 실행 (기본 버튼 클릭)
            keystroke return
            delay 1
        end tell
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ 프린트 실행 완료")
    except Exception as e:
        print(f"⚠️  프린트 실행 중 오류: {e}")
        raise


def close_print_error_alert():
    """
    프린트 에러 알림창 닫기

    "프린트 하는 도중에 오류가 발생했습니다." 알림창을 닫습니다.
    """
    print("⚠️  프린트 에러 알림창 닫기")

    script = '''
    tell application "System Events"
        tell process "TextEdit"
            -- 알림창이 나타날 때까지 대기 (sheet 또는 별도 dialog)
            repeat 20 times
                -- sheet 형태의 알림창 확인
                if exists sheet 1 of window 1 then
                    click button 1 of sheet 1 of window 1
                    delay 0.5
                    exit repeat
                -- 별도 window 형태의 알림창 확인
                else if (count of windows) > 1 then
                    -- 두 번째 window가 있으면 (알림창일 가능성)
                    repeat with w in windows
                        if name of w contains "오류" or name of w contains "error" or name of w contains "Error" then
                            click button 1 of w
                            delay 0.5
                            exit repeat
                        end if
                    end repeat
                    exit repeat
                end if
                delay 0.5
            end repeat
        end tell
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ 프린트 에러 알림창 닫기 완료")
    except Exception as e:
        print(f"⚠️  알림창 닫기 중 오류: {e}")


def close_text_edit():
    """
    TextEdit 앱 종료
    """
    print("📝 TextEdit 종료")

    script = '''
    tell application "TextEdit"
        quit
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ TextEdit 종료 완료")
        time.sleep(1)
    except Exception as e:
        print(f"⚠️  TextEdit 종료 중 오류: {e}")


def check_print_queue(filename: str) -> bool:
    """
    프린트 대기열에 파일이 있는지 확인

    Args:
        filename: 확인할 파일명 (예: "1.텍스트(ANSI).txt")

    Returns:
        파일이 대기열에 있으면 True, 없으면 False
    """
    print(f"🖨️  프린트 대기열에서 '{filename}' 확인")

    try:
        # lpstat 명령으로 프린트 대기열 확인
        result = subprocess.run(
            ['lpstat', '-o'],
            capture_output=True,
            text=True,
            check=False
        )

        if filename in result.stdout:
            print(f"✓ 프린트 대기열에 '{filename}' 있음")
            return True
        else:
            print(f"⚠️  프린트 대기열에 '{filename}' 없음")
            return False

    except Exception as e:
        print(f"⚠️  프린트 대기열 확인 중 오류: {e}")
        return False


def run_applescript(script: str) -> str:
    """
    AppleScript 실행
    """
    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"❌ AppleScript 실행 실패: {e}")
        raise


def close_non_selenium_chrome():
    """
    Selenium Chrome을 제외한 다른 Chrome 앱 프로세스 종료

    결재 승인 등의 테스트에서 새 창이 기존 Chrome 창에서 열리는 것을 방지하기 위해
    Selenium Chrome을 제외한 다른 Chrome 창을 자동으로 종료합니다.

    작동 방식:
    1. Selenium 프로세스 트리 전체를 수집하여 보호 대상으로 지정
    2. Google Chrome.app의 메인 프로세스만 검색 (Helper 프로세스 제외)
    3. --enable-automation 플래그가 없는 Chrome 프로세스만 종료
    4. SIGTERM(-15)으로 정상 종료 수행
    """
    try:
        import psutil

        print("⏳ Selenium Chrome을 제외한 다른 Chrome 앱 프로세스 종료 중...")

        # Selenium Chrome의 프로세스 트리 찾기
        selenium_chrome_tree = set()
        try:
            # 현재 pytest 프로세스에서 시작하여 모든 자식 프로세스 수집
            current_process = psutil.Process()
            selenium_chrome_tree.add(current_process.pid)

            for child in current_process.children(recursive=True):
                selenium_chrome_tree.add(child.pid)

            print(f"✓ Selenium 프로세스 트리 확인 완료 (보호할 PID: {len(selenium_chrome_tree)}개)")
        except Exception as e:
            print(f"⚠️  Selenium 프로세스 트리 확인 실패: {e}")

        # Google Chrome.app의 메인 프로세스만 찾기 (helper 프로세스 제외)
        chrome_main_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cmdline']):
            try:
                if proc.info['name'] == 'Google Chrome':
                    # exe 경로 확인
                    exe_path = proc.info.get('exe', '')
                    if exe_path and 'Google Chrome.app/Contents/MacOS/Google Chrome' in exe_path:
                        # cmdline에 Helper가 없는 것만 (메인 프로세스만)
                        cmdline = proc.info.get('cmdline', [])
                        cmdline_str = ' '.join(cmdline) if cmdline else ''

                        # Helper 프로세스가 아니고, Selenium 트리에 속하지 않는 프로세스
                        if 'Helper' not in cmdline_str and proc.info['pid'] not in selenium_chrome_tree:
                            # Selenium Chrome이 아닌지 추가 확인 (--enable-automation 플래그)
                            if '--enable-automation' not in cmdline_str and '--test-type' not in cmdline_str:
                                chrome_main_processes.append(proc.info['pid'])
            except (psutil.NoSuchProcess, psutil.AccessDenied, KeyError):
                pass

        # Selenium Chrome을 제외한 Chrome 메인 프로세스 종료
        if chrome_main_processes:
            print(f"✓ 종료할 Chrome 앱 프로세스: {len(chrome_main_processes)}개")
            for pid in chrome_main_processes:
                try:
                    # SIGTERM으로 정상 종료 시도
                    subprocess.run(['kill', '-15', str(pid)], check=False)
                except Exception:
                    pass
            time.sleep(2)
            print("✓ 다른 Chrome 앱 프로세스 종료 완료")
        else:
            print("✓ 종료할 다른 Chrome 앱 프로세스가 없음")

    except ImportError:
        print("⚠️  psutil 패키지가 설치되지 않았습니다. 수동으로 Chrome 창을 닫아주세요.")
    except Exception as e:
        print(f"⚠️  Chrome 종료 중 오류: {e}")
        print("⚠️  수동으로 다른 Chrome 창을 닫아주세요")


def close_approval_window(driver, approval_window, main_window):
    """
    결재 창을 닫고 원래 Privacy-i 창으로 복귀

    Args:
        driver: Selenium WebDriver instance
        approval_window: 결재 창의 window handle
        main_window: Privacy-i 메인 창의 window handle
    """
    try:
        # 원래 창으로 전환
        driver.switch_to.window(main_window)
        print("✓ 원래 창으로 복귀")

        # 결재 창 닫기
        if approval_window and approval_window in driver.window_handles:
            driver.switch_to.window(approval_window)
            driver.close()
            driver.switch_to.window(main_window)
            print("✓ 결재 창 닫기 완료")
    except Exception as e:
        print(f"⚠️  결재 창 닫기 중 오류: {e}")
        # 오류가 발생해도 메인 창으로는 복귀
        driver.switch_to.window(main_window)


def show_up_finders_usb_and_local():
    """
    USB와 로컬 폴더를 화면 양쪽에 배치
    왼쪽: USB (/Volumes/RESTRICT)
    오른쪽: 로컬 테스트 데이터 (/Users/aqa/test_data_dlp)
    """
    print("🖥️  Finder 창 배치 중 (USB & Local)...")

    try:
        # 화면 크기 가져오기
        screen_info = '''
        tell application "Finder"
            set screenBounds to bounds of window of desktop
            return screenBounds
        end tell
        '''
        result = subprocess.run(['osascript', '-e', screen_info], capture_output=True, text=True)
        bounds = result.stdout.strip().split(', ')
        screen_width = int(bounds[2])
        screen_height = int(bounds[3])

        # 화면의 절반 계산
        half_width = screen_width // 2
        menu_bar_height = 25  # macOS 메뉴바 높이

        print(f"✓ 화면 크기: {screen_width}x{screen_height}")
        print(f"  메뉴바 높이: {menu_bar_height}")
        print(f"  왼쪽 창: 0 ~ {half_width}")
        print(f"  오른쪽 창: {half_width} ~ {screen_width}")

        # 왼쪽에 USB 폴더 열기 (화면 왼쪽 절반, 메뉴바 아래부터)
        script_left = f'''
        tell application "Finder"
            activate
            set theWindow to make new Finder window
            set target of theWindow to POSIX file "/Volumes/RESTRICT"
            set bounds of theWindow to {{0, {menu_bar_height}, {half_width}, {screen_height}}}
            set sidebar width of theWindow to 0
            set current view of theWindow to icon view
        end tell
        '''
        subprocess.run(['osascript', '-e', script_left], check=True)
        time.sleep(1)

        # 오른쪽에 로컬 테스트 폴더 열기 (화면 오른쪽 절반, 메뉴바 아래부터)
        script_right = f'''
        tell application "Finder"
            activate
            set theWindow to make new Finder window
            set target of theWindow to POSIX file "/Users/aqa/test_data_dlp/discover/1.basic/1.Contents/1.텍스트"
            set bounds of theWindow to {{{half_width}, {menu_bar_height}, {screen_width}, {screen_height}}}
            set sidebar width of theWindow to 0
            set current view of theWindow to icon view
        end tell
        '''
        subprocess.run(['osascript', '-e', script_right], check=True)
        time.sleep(2)

        print("✓ Finder 창 배치 완료")
    except Exception as e:
        print(f"❌ Finder 창 배치 실패: {e}")
        raise


def check_approval_request_dialog():
    """
    에이전트 승인 요청 다이얼로그 창 확인 및 승인 요청 버튼 클릭
    """
    print("🔐 승인 요청 다이얼로그 대기 중...")

    try:
        # 다이얼로그가 나타날 때까지 대기 (최대 30초)
        for i in range(30):
            script = '''
            tell application "System Events"
                if exists (window 1 of application process "PICocoa") then
                    return true
                else
                    return false
                end if
            end tell
            '''
            result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)

            if 'true' in result.stdout.lower():
                print("✓ 승인 요청 다이얼로그 발견")
                time.sleep(2)

                # 승인 요청 버튼 클릭
                click_script = '''
                tell application "System Events"
                    tell application process "PICocoa"
                        click button "승인 요청" of window "Privacy-i DLP"
                    end tell
                end tell
                '''
                subprocess.run(['osascript', '-e', click_script], check=True)
                print("✓ 승인 요청 버튼 클릭 완료")
                return

            time.sleep(1)

        raise TimeoutError("승인 요청 다이얼로그가 나타나지 않음 (30초 초과)")
    except Exception as e:
        print(f"❌ 승인 요청 다이얼로그 처리 실패: {e}")
        raise


def drag_and_drop_file_to_usb():
    """
    로컬 폴더의 파일을 USB 폴더로 드래그 앤 드롭
    pyautogui를 사용한 마우스 조작
    """
    print("🖱️  파일 드래그 앤 드롭 실행 중...")

    try:
        import pyautogui

        # 화면 크기 확인
        screen_width, screen_height = pyautogui.size()
        half_width = screen_width // 2

        print(f"✓ 화면 크기: {screen_width}x{screen_height}")
        print(f"  화면 절반: {half_width}")

        # 오른쪽 Finder 창의 파일 위치 (첫 번째 파일)
        # 실제 확인된 좌표: 로컬 폴더의 파일 아이콘
        source_x = 1341
        source_y = 139

        # 왼쪽 USB Finder 창의 드롭 위치 (중앙)
        # 실제 확인된 좌표: USB 폴더 중앙
        dest_x = 525
        dest_y = 720

        print(f"  드래그 시작: ({source_x}, {source_y})")
        print(f"  드래그 종료: ({dest_x}, {dest_y})")

        # 드래그 앤 드롭 실행 (pyautogui.drag 사용)
        # 1단계: 파일 위치로 이동
        pyautogui.moveTo(source_x, source_y, duration=0.5)
        time.sleep(0.5)

        # 2단계: 드래그 앤 드롭 (상대 좌표로 드래그)
        drag_x = dest_x - source_x
        drag_y = dest_y - source_y
        pyautogui.drag(drag_x, drag_y, duration=1.5, button='left')
        time.sleep(0.5)

        print("✓ 드래그 앤 드롭 완료")
        time.sleep(5)

    except ImportError:
        print("❌ pyautogui 패키지가 설치되지 않았습니다.")
        print("💡 설치 방법: pip install pyautogui")
        raise
    except Exception as e:
        print(f"❌ 드래그 앤 드롭 실패: {e}")
        raise


def setup_discover_tests():
    """
    Discover 테스트 전체 Setup
    (conftest.py의 session fixture에서 사용)
    """
    print("\n🔧 Discover 테스트 환경 준비 중...\n")

    setup_discover_test_data()
    close_all_finders()
    close_non_selenium_chrome()

    print("\n✅ Discover 테스트 환경 준비 완료\n")


def setup_dlp_tests():
    """
    DLP 테스트 전체 Setup
    (conftest.py의 session fixture에서 사용)
    """
    print("\n🔧 DLP 테스트 환경 준비 중...\n")

    setup_dlp_test_data()
    close_all_finders()
    close_non_selenium_chrome()

    # USB 파일 사전 삭제
    usb_file = "/Volumes/RESTRICT/1.텍스트(ANSI).txt"
    remove_file_in_usb(usb_file)

    print("\n✅ DLP 테스트 환경 준비 완료\n")


def connect_to_smb_server(server_url: str = "smb://127.0.0.1"):
    """
    Finder의 '서버에 연결...' 기능으로 SMB 서버 연결

    Args:
        server_url: SMB 서버 URL (기본값: smb://127.0.0.1)
    """
    print(f"🔗 SMB 서버 연결 중: {server_url}")

    script = f'''
    tell application "Finder"
        activate
        -- Finder 창이 없으면 하나 열기
        if (count of windows) = 0 then
            make new Finder window
        end if
    end tell
    delay 1

    tell application "System Events"
        tell process "Finder"
            -- Cmd+K로 "서버에 연결..." 다이얼로그 열기
            keystroke "k" using command down
            delay 3

            -- 서버 주소 입력 (텍스트 필드에 포커스가 자동으로 있음)
            keystroke "{server_url}"
            delay 1

            -- 연결 버튼 클릭 (또는 Enter)
            keystroke return
            delay 3

            -- Guest로 연결 (라디오 버튼 선택)
            try
                -- "게스트" 라디오 버튼 클릭
                click radio button "게스트" of radio group 1 of sheet 1 of window 1
                delay 1
                -- 연결 버튼 클릭
                keystroke return
                delay 3
            on error
                -- 이미 Guest로 설정되어 있거나 인증이 필요 없는 경우
                keystroke return
                delay 3
            end try
        end tell
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ SMB 서버 연결 완료")
    except Exception as e:
        print(f"❌ SMB 서버 연결 실패: {e}")
        raise


def disconnect_smb_server():
    """
    연결된 SMB 서버 연결 해제
    """
    print("🔌 SMB 서버 연결 해제 중...")

    script = '''
    tell application "Finder"
        try
            eject (every disk whose ejectable is true and local volume is false)
        end try
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ SMB 서버 연결 해제 완료")
    except Exception as e:
        print(f"⚠️  SMB 서버 연결 해제 실패 (이미 해제되었을 수 있음): {e}")


def open_smb_and_local_folders():
    """
    좌측: SMB 공유 폴더, 우측: 로컬 테스트 데이터 폴더로 Finder 창 2개 열기
    """
    print("🗂️  SMB 폴더와 로컬 폴더 Finder 창 열기...")

    script = '''
    tell application "Finder"
        activate

        -- 기존 창 모두 닫기
        close every window
        delay 1

        -- 좌측: SMB 공유 폴더 열기 (aqa's Public Folder)
        set leftWindow to make new Finder window
        set target of leftWindow to folder "aqa's Public Folder" of folder "AQAM1iMac.local" of computer container
        set bounds of leftWindow to {50, 100, 650, 600}
        delay 1

        -- 우측: 로컬 테스트 데이터 폴더 열기
        set rightWindow to make new Finder window
        set target of rightWindow to POSIX file "/Users/aqa/test_data_dlp/discover/1.basic/1.Contents/1.텍스트" as alias
        set bounds of rightWindow to {700, 100, 1300, 600}
        delay 1
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ Finder 창 2개 열기 완료")
    except Exception as e:
        print(f"❌ Finder 창 열기 실패: {e}")
        raise


def drag_file_to_smb_folder():
    """
    로컬 폴더에서 SMB 공유 폴더로 파일 드래그 앤 드롭
    """
    print("📦 파일을 SMB 폴더로 드래그 앤 드롭 중...")

    script = '''
    tell application "System Events"
        tell process "Finder"
            -- 우측 창(로컬 폴더)을 클릭하여 활성화
            set frontmost to true
            delay 0.5

            -- 우측 창의 첫 번째 파일 위치 찾기
            set windowList to windows
            if (count of windowList) < 2 then
                error "Finder 창이 충분하지 않습니다"
            end if

            set rightWindow to item 1 of windowList
            set leftWindow to item 2 of windowList

            -- 우측 창의 첫 번째 아이템 선택
            click rightWindow
            delay 0.5
            keystroke "a" using command down -- 모든 파일 선택
            delay 0.5

            -- 첫 번째 파일만 선택하기 위해 Cmd+A 해제하고 첫 번째만 클릭
            keystroke tab -- 파일 리스트로 포커스
            delay 0.5

            -- 좌측 창(SMB 폴더)으로 드래그
            -- 실제 드래그는 pyautogui로 수행
        end tell
    end tell
    '''

    try:
        run_applescript(script)

        # pyautogui로 실제 드래그 앤 드롭 수행
        import pyautogui

        # 우측 창의 파일 위치 (대략적인 위치)
        source_x, source_y = 1000, 300

        # 좌측 창(SMB 폴더) 위치
        target_x, target_y = 350, 300

        print(f"  드래그: ({source_x}, {source_y}) → ({target_x}, {target_y})")

        pyautogui.moveTo(source_x, source_y, duration=0.5)
        time.sleep(0.3)
        pyautogui.mouseDown()
        time.sleep(0.3)
        pyautogui.moveTo(target_x, target_y, duration=1.0)
        time.sleep(0.3)
        pyautogui.mouseUp()
        time.sleep(1)

        print("✓ 드래그 앤 드롭 완료")
    except ImportError:
        print("❌ pyautogui가 설치되지 않았습니다")
        print("💡 설치 방법: pip install pyautogui")
        raise
    except Exception as e:
        print(f"❌ 드래그 앤 드롭 실패: {e}")
        raise


def check_file_in_smb_folder(filename: str = "1.텍스트(ANSI).txt") -> bool:
    """
    SMB 공유 폴더에 파일이 존재하는지 확인

    Args:
        filename: 확인할 파일명

    Returns:
        bool: 파일 존재 여부
    """
    print(f"🔍 SMB 폴더에서 파일 확인 중: {filename}")

    # SMB 마운트 경로 찾기
    result = subprocess.run(
        ['mount'],
        capture_output=True,
        text=True,
        check=False
    )

    # SMB 마운트 포인트 찾기
    smb_mount = None
    for line in result.stdout.split('\n'):
        if 'smbfs' in line and 'aqa' in line.lower():
            # 예: //GUEST@127.0.0.1/aqa's%20Public%20Folder on /Volumes/aqa's Public Folder (smbfs, ...)
            parts = line.split(' on ')
            if len(parts) >= 2:
                mount_point = parts[1].split(' (')[0]
                smb_mount = mount_point
                break

    if not smb_mount:
        print("⚠️  SMB 마운트 포인트를 찾을 수 없습니다")
        return False

    file_path = os.path.join(smb_mount, filename)
    exists = os.path.exists(file_path)

    if exists:
        print(f"✓ 파일 존재 확인: {file_path}")
    else:
        print(f"❌ 파일이 존재하지 않음: {file_path}")

    return exists


def remove_file_in_smb_folder(filename: str = "1.텍스트(ANSI).txt"):
    """
    SMB 공유 폴더에서 파일 삭제

    Args:
        filename: 삭제할 파일명
    """
    print(f"🗑️  SMB 폴더에서 파일 삭제 중: {filename}")

    # SMB 마운트 경로 찾기
    result = subprocess.run(
        ['mount'],
        capture_output=True,
        text=True,
        check=False
    )

    smb_mount = None
    for line in result.stdout.split('\n'):
        if 'smbfs' in line and 'aqa' in line.lower():
            parts = line.split(' on ')
            if len(parts) >= 2:
                mount_point = parts[1].split(' (')[0]
                smb_mount = mount_point
                break

    if not smb_mount:
        print("⚠️  SMB 마운트 포인트를 찾을 수 없습니다")
        return

    file_path = os.path.join(smb_mount, filename)

    if os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"✓ 파일 삭제 완료: {file_path}")
        except Exception as e:
            print(f"❌ 파일 삭제 실패: {e}")
    else:
        print(f"ℹ️  파일이 이미 존재하지 않음: {file_path}")


def open_kakaotalk():
    """
    카카오톡 앱 실행 시도 (open 명령어 사용)
    """
    print("💬 카카오톡 실행 시도 중...")

    try:
        result = subprocess.run(
            ['open', '/Applications/KakaoTalk.app'],
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode == 0:
            print("✓ 카카오톡 실행 명령 완료")
        else:
            print(f"⚠️  카카오톡 실행 명령 반환 코드: {result.returncode}")
            if result.stderr:
                print(f"   stderr: {result.stderr}")
    except Exception as e:
        print(f"❌ 카카오톡 실행 실패: {e}")
        raise


def check_kakaotalk_running() -> bool:
    """
    카카오톡이 실행 중인지 확인

    Returns:
        bool: 실행 중이면 True, 아니면 False
    """
    print("🔍 카카오톡 실행 상태 확인 중...")

    result = subprocess.run(
        ['pgrep', '-x', 'KakaoTalk'],
        capture_output=True,
        text=True,
        check=False
    )

    is_running = bool(result.stdout.strip())

    if is_running:
        print("✓ 카카오톡이 실행 중입니다")
    else:
        print("✓ 카카오톡이 실행되지 않았습니다")

    return is_running


def close_kakaotalk():
    """
    카카오톡 앱 종료
    """
    print("💬 카카오톡 종료 중...")

    script = '''
    tell application "KakaoTalk"
        quit
    end tell
    '''

    try:
        run_applescript(script)
        print("✓ 카카오톡 종료 완료")
    except Exception as e:
        print(f"⚠️  카카오톡 종료 실패 (이미 종료되었을 수 있음): {e}")


def check_application_block_alert() -> bool:
    """
    애플리케이션 실행 차단 알림 다이얼로그 확인

    Returns:
        bool: 차단 알림이 나타났으면 True, 아니면 False
    """
    print("🚫 애플리케이션 차단 알림 확인 중...")

    script = '''
    tell application "System Events"
        set dialogFound to false
        set dialogText to ""

        -- 모든 프로세스에서 다이얼로그 찾기
        repeat with proc in (every process whose background only is false)
            try
                set procName to name of proc
                set windowCount to count of windows of proc

                if windowCount > 0 then
                    repeat with win in windows of proc
                        try
                            -- 윈도우 이름 확인
                            set winName to name of win

                            -- "차단", "실행 제한", "제한됨" 등의 키워드 확인
                            if winName contains "차단" or winName contains "제한" or winName contains "알림" then
                                set dialogFound to true
                                set dialogText to winName

                                -- 확인 버튼 클릭
                                try
                                    click button 1 of win
                                end try

                                exit repeat
                            end if

                            -- Static text 확인 (버튼이 없는 알림창)
                            set staticTexts to static text of win
                            repeat with st in staticTexts
                                set stValue to value of st
                                if stValue contains "차단" or stValue contains "제한" or stValue contains "실행" then
                                    set dialogFound to true
                                    set dialogText to stValue

                                    -- 확인 버튼 클릭
                                    try
                                        click button 1 of win
                                    end try

                                    exit repeat
                                end if
                            end repeat
                        end try

                        if dialogFound then exit repeat
                    end repeat
                end if

                if dialogFound then exit repeat
            end try
        end repeat

        return dialogFound & "|" & dialogText
    end tell
    '''

    try:
        result = run_applescript(script)
        result_str = result.strip()

        if '|' in result_str:
            found, text = result_str.split('|', 1)
            if found.lower() == 'true':
                print(f"✓ 애플리케이션 차단 알림 확인됨: {text}")
                return True

        print("❌ 애플리케이션 차단 알림을 찾을 수 없습니다")
        return False

    except Exception as e:
        print(f"❌ 차단 알림 확인 실패: {e}")
        return False


def login_privacyi(driver, username: str = "aqa", password: str = "sms980502!"):
    """
    Privacy-i 로그인

    Args:
        driver: Selenium WebDriver 인스턴스
        username: 사용자 ID (기본값: aqa)
        password: 비밀번호 (기본값: sms980502!)
    """
    print(f"🔐 Privacy-i 로그인 중... (사용자: {username})")

    try:
        # Privacy-i 메인 페이지로 이동
        driver.get('http://127.0.0.1:7081/Privacyi/index.sms')
        time.sleep(2)

        # 이미 로그인되어 있는지 확인
        try:
            # 대시보드가 보이면 이미 로그인된 상태
            WebDriverWait(driver, 3).until(
                EC.presence_of_element_located((By.XPATH, "//*[contains(text(), '대시보드')]"))
            )
            print(f"ℹ️  이미 로그인된 상태입니다. 로그아웃 후 재로그인합니다.")

            # 로그아웃
            try:
                # 로그아웃 버튼 찾기 (우측 상단 사용자 메뉴)
                logout_btn = driver.find_element(By.XPATH, "//a[contains(@href, 'logout') or contains(text(), '로그아웃')]")
                logout_btn.click()
                time.sleep(2)
            except:
                # 로그아웃 버튼을 찾지 못하면 직접 로그아웃 URL로 이동
                driver.get('http://127.0.0.1:7081/Privacyi/logout.sms')
                time.sleep(2)

            # 로그인 페이지로 이동
            driver.get('http://127.0.0.1:7081/Privacyi/index.sms')
            time.sleep(2)
        except:
            # 로그인 페이지인 경우
            pass

        # 로그인 폼 찾기 및 입력
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, 'userID'))
        )

        user_input = driver.find_element(By.ID, 'userID')
        pass_input = driver.find_element(By.ID, 'password')
        login_btn = driver.find_element(By.ID, 'loginButton')

        # 기존 값 지우기
        user_input.clear()
        pass_input.clear()

        # 로그인 정보 입력
        user_input.send_keys(username)
        pass_input.send_keys(password)
        login_btn.click()

        # 로그인 완료 대기
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//*[contains(text(), '대시보드')]"))
        )

        print(f"✓ Privacy-i 로그인 성공 (사용자: {username})")

    except Exception as e:
        print(f"❌ Privacy-i 로그인 실패: {e}")
        raise


def login_dlpcenter(driver, username: str = "somansa", password: str = "Qa2xlarhksfl1!"):
    """
    DLPCenter 로그인

    Args:
        driver: Selenium WebDriver 인스턴스
        username: 사용자 ID (기본값: somansa)
        password: 비밀번호 (기본값: Qa2xlarhksfl1!)
    """
    print(f"🔐 DLPCenter 로그인 중... (사용자: {username})")

    try:
        # DLPCenter 페이지로 이동
        driver.get('https://10.216.192.154/DLPCenter/')
        time.sleep(2)

        # 로그인 폼 확인
        try:
            inputs = driver.find_elements(By.CSS_SELECTOR, 'input:not([style*="display: none"])')
            visible_inputs = [inp for inp in inputs if inp.is_displayed()]

            if len(visible_inputs) >= 2:
                # 기존 값 지우기
                visible_inputs[0].clear()
                visible_inputs[1].clear()

                # 로그인 정보 입력
                visible_inputs[0].send_keys(username)
                visible_inputs[1].send_keys(password)

                # 로그인 버튼 클릭
                login_btn = driver.find_element(By.XPATH, "//button[contains(text(), '로그인')]")
                login_btn.click()
                time.sleep(3)

                print(f"✓ DLPCenter 로그인 성공 (사용자: {username})")
            else:
                print("✓ DLPCenter 이미 로그인된 상태")

        except Exception as e:
            # 이미 로그인되어 있거나 로그인 폼을 찾지 못한 경우
            print(f"ℹ️  DLPCenter 로그인 처리: {e}")

    except Exception as e:
        print(f"❌ DLPCenter 로그인 실패: {e}")
        raise


def logout_privacyi(driver):
    """
    Privacy-i 로그아웃

    Args:
        driver: Selenium WebDriver 인스턴스
    """
    print("🔓 Privacy-i 로그아웃 중...")

    try:
        # 로그아웃 URL로 직접 이동
        driver.get('http://127.0.0.1:7081/Privacyi/logout.sms')
        time.sleep(2)
        print("✓ Privacy-i 로그아웃 완료")

    except Exception as e:
        print(f"⚠️  Privacy-i 로그아웃 실패: {e}")


def verify_privacyi_dlp_logs(
    driver,
    channel: str,
    expect_blocked: int = 0,
    expect_allowed: int = 0,
    blocked_detail: str = None,
    allowed_detail: str = None,
    blocked_content: str = None,
    allowed_content: str = None
):
    """
    Privacy-i DLP 로그 조회 및 검증

    Args:
        driver: Selenium WebDriver 인스턴스
        channel: DLP 채널명 (예: 'Copy', 'Print', 'Application', 'Media')
        expect_blocked: 예상되는 차단 로그 개수 (0이면 체크 안 함)
        expect_allowed: 예상되는 허용 로그 개수 (0이면 체크 안 함)
        blocked_detail: 차단 로그의 '세부 내용' 컬럼 값 (None이면 체크 안 함)
        allowed_detail: 허용 로그의 '세부 내용' 컬럼 값 (None이면 체크 안 함)
        blocked_content: 차단 로그의 '내용' 컬럼 값 (None이면 체크 안 함)
        allowed_content: 허용 로그의 '내용' 컬럼 값 (None이면 체크 안 함)

    Raises:
        AssertionError: 예상한 로그를 찾을 수 없는 경우

    테이블 컬럼 구조:
        0: 통제 상태 (차단/허용)
        1: 채널 (Copy, Print, Application, Media 등)
        2: 내용
        3: 세부 내용
        4: 패턴 개수
        5: 요청 일시
    """
    print(f"\n📌 Privacy-i 로그 조회 ({channel} 채널)")

    driver.get('http://127.0.0.1:7081/Privacyi/endpointHistoryList.sms')
    time.sleep(3)

    try:
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        # DLP 탭 클릭 및 로그 로딩 대기 (최대 3회 재시도)
        dlp_tab = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//li[text()='DLP']"))
        )

        blocked_logs = []
        allowed_logs = []

        for attempt in range(3):
            print(f"✓ DLP 탭 클릭 (시도 {attempt + 1}/3)")
            dlp_tab.click()
            time.sleep(10)  # 로그 로딩 대기

            # 차단 로그 확인
            if expect_blocked > 0:
                blocked_logs = driver.find_elements(By.XPATH,
                    f"//tbody/tr[td[contains(text(), '{channel}')] and td[contains(text(), '차단')]]")

                if blocked_logs:
                    print(f"✓ {channel} 채널 '차단' 로그 확인됨: {len(blocked_logs)}건")
                    break
                else:
                    print(f"⚠️  시도 {attempt + 1}: {channel} 채널 '차단' 로그를 찾을 수 없습니다")

            # 허용 로그 확인
            if expect_allowed > 0:
                allowed_logs = driver.find_elements(By.XPATH,
                    f"//tbody/tr[td[contains(text(), '{channel}')] and td[text()='허용']]")

                if allowed_logs:
                    print(f"✓ {channel} 채널 '허용' 로그 확인됨: {len(allowed_logs)}건")
                    break
                else:
                    print(f"⚠️  시도 {attempt + 1}: {channel} 채널 '허용' 로그를 찾을 수 없습니다")

            # 마지막 시도가 아니면 재시도
            if attempt < 2:
                print("   다시 DLP 탭을 클릭합니다...")

        # 차단 로그 검증
        if expect_blocked > 0:
            if blocked_logs:
                # 첫 번째 로그 상세 출력 (가장 최근 로그)
                cells = blocked_logs[0].find_elements(By.TAG_NAME, 'td')
                if len(cells) >= 6:
                    print(f"   - 통제 상태: {cells[0].text}")
                    print(f"   - 채널: {cells[1].text}")
                    print(f"   - 내용: {cells[2].text}")
                    print(f"   - 세부 내용: {cells[3].text}")
                    print(f"   - 패턴 개수: {cells[4].text}")
                    print(f"   - 요청 일시: {cells[5].text}")

                    # 세부 내용 검증 (지정된 경우)
                    if blocked_detail is not None:
                        actual_detail = cells[3].text
                        if blocked_detail not in actual_detail:
                            raise AssertionError(
                                f"차단 로그의 세부 내용이 일치하지 않습니다.\n"
                                f"예상: {blocked_detail}\n"
                                f"실제: {actual_detail}"
                            )
                        print(f"   ✓ 세부 내용 검증 통과: {blocked_detail}")

                    # 내용 검증 (지정된 경우)
                    if blocked_content is not None:
                        actual_content = cells[2].text
                        if blocked_content not in actual_content:
                            raise AssertionError(
                                f"차단 로그의 내용이 일치하지 않습니다.\n"
                                f"예상: {blocked_content}\n"
                                f"실제: {actual_content}"
                            )
                        print(f"   ✓ 내용 검증 통과: {blocked_content}")
            else:
                raise AssertionError(f"{channel} 채널 '차단' 로그를 찾을 수 없습니다 (3회 시도 후)")

        # 허용 로그 검증
        if expect_allowed > 0:
            if allowed_logs:
                # 첫 번째 로그 상세 출력 (가장 최근 로그)
                cells = allowed_logs[0].find_elements(By.TAG_NAME, 'td')
                if len(cells) >= 6:
                    print(f"   - 통제 상태: {cells[0].text}")
                    print(f"   - 채널: {cells[1].text}")
                    print(f"   - 내용: {cells[2].text}")
                    print(f"   - 세부 내용: {cells[3].text}")
                    print(f"   - 패턴 개수: {cells[4].text}")
                    print(f"   - 요청 일시: {cells[5].text}")

                    # 세부 내용 검증 (지정된 경우)
                    if allowed_detail is not None:
                        actual_detail = cells[3].text
                        if allowed_detail not in actual_detail:
                            raise AssertionError(
                                f"허용 로그의 세부 내용이 일치하지 않습니다.\n"
                                f"예상: {allowed_detail}\n"
                                f"실제: {actual_detail}"
                            )
                        print(f"   ✓ 세부 내용 검증 통과: {allowed_detail}")

                    # 내용 검증 (지정된 경우)
                    if allowed_content is not None:
                        actual_content = cells[2].text
                        if allowed_content not in actual_content:
                            raise AssertionError(
                                f"허용 로그의 내용이 일치하지 않습니다.\n"
                                f"예상: {allowed_content}\n"
                                f"실제: {actual_content}"
                            )
                        print(f"   ✓ 내용 검증 통과: {allowed_content}")
            else:
                raise AssertionError(f"{channel} 채널 '허용' 로그를 찾을 수 없습니다 (3회 시도 후)")

    except AssertionError:
        raise
    except Exception as e:
        print(f"⚠️  Privacy-i 로그 조회 중 오류: {e}")
        import traceback
        traceback.print_exc()
        raise


def check_wwan_status() -> bool:
    """
    iPhone USB 네트워크 서비스 활성화 상태 확인

    Returns:
        bool: 활성화되어 있으면 True, 비활성화되어 있으면 False
    """
    result = subprocess.run(
        ['networksetup', '-getnetworkserviceenabled', 'iPhone USB'],
        capture_output=True,
        text=True,
        check=False
    )

    is_enabled = 'Enabled' in result.stdout
    print(f"📱 WWAN 상태: {'활성화' if is_enabled else '비활성화'}")
    return is_enabled


def enable_wwan(password: str = "Aqarhksfl1!"):
    """
    iPhone USB 네트워크 서비스 활성화 시도

    Args:
        password: sudo 비밀번호
    """
    print("📱 WWAN 활성화 시도 중...")

    # sudo 명령어 실행
    proc = subprocess.Popen(
        ['sudo', '-S', 'networksetup', '-setnetworkserviceenabled', 'iPhone USB', 'on'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ WWAN 활성화 명령 실행됨")
    else:
        print(f"⚠️  WWAN 활성화 명령 오류: {stderr}")

    return proc.returncode == 0


def insert_usb_drive(hub_location: str = "1-2", port: str = "3", password: str = "Aqarhksfl1!"):
    """
    USB 드라이브 삽입 시뮬레이션 (uhubctl 사용)

    Args:
        hub_location: USB 허브 위치 (기본값: "1-2")
        port: USB 포트 번호 (기본값: "3")
        password: sudo 비밀번호
    """
    print("💾 USB 드라이브 전원 켜기 (uhubctl)...")

    # uhubctl로 USB 포트 전원 켜기
    proc = subprocess.Popen(
        ['sudo', '-S', 'uhubctl', '-l', hub_location, '-p', port, '-a', 'on'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ USB 포트 전원 켜짐")
        print(f"   허브: {hub_location}, 포트: {port}")
        time.sleep(3)  # 마운트 대기

        # 마운트 확인
        result = subprocess.run(
            ['ls', '/Volumes/RESTRICT'],
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode == 0:
            print("✓ USB 드라이브가 마운트되었습니다")
        else:
            print("⚠️  USB 드라이브 마운트 대기 중...")
    else:
        print(f"⚠️  USB 포트 전원 켜기 실패: {stderr}")


def eject_usb_drive(hub_location: str = "1-2", port: str = "3", password: str = "Aqarhksfl1!"):
    """
    USB 드라이브 제거 및 전원 끄기 (uhubctl 사용)

    Args:
        hub_location: USB 허브 위치 (기본값: "1-2")
        port: USB 포트 번호 (기본값: "3")
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부
    """
    print("💾 USB 드라이브 제거 중...")

    # 1. diskutil로 먼저 unmount
    result = subprocess.run(
        ['diskutil', 'unmount', '/Volumes/RESTRICT'],
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode == 0:
        print("✓ USB 드라이브 언마운트 완료")
    else:
        print(f"⚠️  언마운트 실패 또는 이미 언마운트됨: {result.stderr.strip()}")

    time.sleep(2)

    # 2. uhubctl로 USB 포트 전원 사이클 (off -> on)
    print("💾 USB 포트 전원 사이클 (물리적 재연결 시뮬레이션)...")

    proc = subprocess.Popen(
        ['sudo', '-S', 'uhubctl', '-l', hub_location, '-p', port, '-a', 'cycle'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ USB 포트 전원 사이클 완료")
        print(f"   허브: {hub_location}, 포트: {port}")
        return True
    else:
        print(f"⚠️  USB 포트 전원 사이클 실패: {stderr}")
        return False


def insert_iphone(hub_location: str = "0-1", port: str = "3", password: str = "Aqarhksfl1!"):
    """
    iPhone 삽입 시뮬레이션 (uhubctl 사용)

    Args:
        hub_location: USB 허브 위치 (기본값: "0-1")
        port: USB 포트 번호 (기본값: "3")
        password: sudo 비밀번호

    Note: iPhone의 화면 잠금이 해제된 상태여야 합니다 (Trust This Computer)
    """
    print("📱 iPhone 전원 켜기 (uhubctl)...")

    # uhubctl로 USB 포트 전원 켜기
    proc = subprocess.Popen(
        ['sudo', '-S', 'uhubctl', '-l', hub_location, '-p', port, '-a', 'on'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ iPhone 포트 전원 켜짐")
        print(f"   허브: {hub_location}, 포트: {port}")
        time.sleep(3)  # 마운트 대기
    else:
        print(f"⚠️  iPhone 포트 전원 켜기 실패: {stderr}")


def eject_iphone(hub_location: str = "0-1", port: str = "3", password: str = "Aqarhksfl1!"):
    """
    iPhone 제거 및 전원 사이클 (uhubctl 사용)

    Args:
        hub_location: USB 허브 위치 (기본값: "0-1")
        port: USB 포트 번호 (기본값: "3")
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부

    Note: iPhone의 화면 잠금이 해제된 상태여야 합니다 (Trust This Computer)
    """
    print("📱 iPhone 제거 중...")

    # uhubctl로 USB 포트 전원 사이클 (off -> on)
    print("📱 iPhone 포트 전원 사이클 (물리적 재연결 시뮬레이션)...")

    proc = subprocess.Popen(
        ['sudo', '-S', 'uhubctl', '-l', hub_location, '-p', port, '-a', 'cycle'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ iPhone 포트 전원 사이클 완료")
        print(f"   허브: {hub_location}, 포트: {port}")
        return True
    else:
        print(f"⚠️  iPhone 포트 전원 사이클 실패: {stderr}")
        return False


def insert_android_phone(hub_location: str = "0-1", port: str = "2", password: str = "Aqarhksfl1!"):
    """
    LG Android Phone 삽입 시뮬레이션 (uhubctl로 USB 포트 전원 켜기)

    Note: Android Phone의 화면 잠금이 해제되고 USB 디버깅이 허용된 상태여야 합니다

    Args:
        hub_location: USB 허브 위치 (기본값: 0-1)
        port: USB 포트 번호 (기본값: 2)
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부
    """
    print(f"📱 Android Phone 전원 켜기 (uhubctl)...")

    cmd = f'echo "{password}" | sudo -S uhubctl -l {hub_location} -p {port} -a on'
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode == 0:
        print(f"✓ Android Phone 포트 전원 켜짐")
        print(f"   허브: {hub_location}, 포트: {port}")
        return True
    else:
        stderr = result.stderr.replace(f'\n[sudo] password for {os.getlogin()}: ', '')
        print(f"⚠️  Android Phone 포트 전원 켜기 실패: {stderr}")
        return False


def eject_android_phone(hub_location: str = "0-1", port: str = "2", password: str = "Aqarhksfl1!"):
    """
    LG Android Phone 제거 시뮬레이션 (uhubctl로 USB 포트 전원 사이클)

    Note: Android Phone의 화면 잠금이 해제되고 USB 디버깅이 허용된 상태여야 합니다

    Args:
        hub_location: USB 허브 위치 (기본값: 0-1)
        port: USB 포트 번호 (기본값: 2)
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부
    """
    print(f"📱 Android Phone 제거 중...")
    print(f"📱 Android Phone 포트 전원 사이클 (물리적 재연결 시뮬레이션)...")

    # uhubctl -a cycle: 포트를 off 했다가 다시 on (물리적 재연결 시뮬레이션)
    cmd = f'echo "{password}" | sudo -S uhubctl -l {hub_location} -p {port} -a cycle'
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode == 0:
        print(f"✓ Android Phone 포트 전원 사이클 완료")
        print(f"   허브: {hub_location}, 포트: {port}")
        return True
    else:
        stderr = result.stderr.replace(f'\n[sudo] password for {os.getlogin()}: ', '')
        print(f"⚠️  Android Phone 포트 전원 사이클 실패: {stderr}")
        return False


def check_bluetooth_status() -> bool:
    """
    Bluetooth 활성화 상태 확인

    Returns:
        bool: 활성화되어 있으면 True, 비활성화되어 있으면 False
    """
    # blueutil 사용
    result = subprocess.run(
        ['blueutil', '-p'],
        capture_output=True,
        text=True,
        check=False
    )

    # blueutil -p 출력: 1 (켜짐), 0 (꺼짐)
    is_enabled = result.stdout.strip() == '1'
    print(f"📶 Bluetooth 상태: {'활성화' if is_enabled else '비활성화'}")
    return is_enabled


def enable_bluetooth():
    """
    Bluetooth 활성화 시도

    Returns:
        bool: 성공 여부
    """
    print("📶 Bluetooth 활성화 시도 중...")

    # blueutil로 Bluetooth 켜기
    result = subprocess.run(
        ['blueutil', '-p', '1'],
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode == 0:
        print("✓ Bluetooth 활성화 명령 실행됨")
        return True
    else:
        print(f"⚠️  Bluetooth 활성화 명령 오류: {result.stderr}")
        return False


def check_file_sharing_status(password: str = "Aqarhksfl1!") -> bool:
    """
    File Sharing(SMB) 활성화 상태 확인

    Args:
        password: sudo 비밀번호

    Returns:
        bool: 활성화되어 있으면 True, 비활성화되어 있으면 False
    """
    # launchctl print-disabled로 확인
    proc = subprocess.Popen(
        ['sudo', '-S', 'launchctl', 'print-disabled', 'system'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    stdout, _ = proc.communicate(input=f"{password}\n")

    # "com.apple.smbd" => disabled 가 있으면 꺼진 상태
    is_disabled = 'com.apple.smbd" => disabled' in stdout
    is_enabled = not is_disabled

    print(f"📂 File Sharing 상태: {'활성화' if is_enabled else '비활성화'}")
    return is_enabled


def enable_file_sharing(password: str = "Aqarhksfl1!"):
    """
    File Sharing(SMB) 활성화 시도

    Args:
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부
    """
    print("📂 File Sharing 활성화 시도 중...")

    # 1. enable service
    proc1 = subprocess.Popen(
        ['sudo', '-S', 'launchctl', 'enable', 'system/com.apple.smbd'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr1 = proc1.communicate(input=f"{password}\n")

    if proc1.returncode == 0:
        print("✓ File Sharing enable 완료")
    else:
        print(f"⚠️  File Sharing enable 실패: {stderr1}")

    time.sleep(1)

    # 2. bootstrap (start) service
    proc2 = subprocess.Popen(
        ['sudo', '-S', 'launchctl', 'bootstrap', 'system', '/System/Library/LaunchDaemons/com.apple.smbd.plist'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr2 = proc2.communicate(input=f"{password}\n")

    if proc2.returncode == 0 or 'Already bootstrapped' in stderr2:
        print("✓ File Sharing bootstrap 완료")
        return True
    else:
        print(f"⚠️  File Sharing bootstrap 실패: {stderr2}")
        return False


def check_remote_management_status() -> bool:
    """
    Remote Management(ARDAgent) 활성화 상태 확인

    Returns:
        bool: 활성화되어 있으면 True, 비활성화되어 있으면 False
    """
    # ARDAgent 프로세스 확인
    result = subprocess.run(
        ['pgrep', '-x', 'ARDAgent'],
        capture_output=True,
        text=True,
        check=False
    )

    is_enabled = bool(result.stdout.strip())
    print(f"🖥️  Remote Management 상태: {'활성화' if is_enabled else '비활성화'}")
    return is_enabled


def enable_remote_management(password: str = "Aqarhksfl1!"):
    """
    Remote Management(ARDAgent) 활성화 시도

    Args:
        password: sudo 비밀번호

    Returns:
        bool: 성공 여부
    """
    print("🖥️  Remote Management 활성화 시도 중...")

    # ARDAgent kickstart로 활성화
    proc = subprocess.Popen(
        [
            'sudo', '-S',
            '/System/Library/CoreServices/RemoteManagement/ARDAgent.app/Contents/Resources/kickstart',
            '-activate', '-configure', '-allowAccessFor', '-allUsers', '-privs', '-all'
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    _, stderr = proc.communicate(input=f"{password}\n")

    if proc.returncode == 0:
        print("✓ Remote Management 활성화 명령 실행됨")
        return True
    else:
        print(f"⚠️  Remote Management 활성화 명령 오류: {stderr}")
        return False


def check_wifi_status() -> bool:
    """
    WiFi 활성화 상태 확인

    Returns:
        bool: 활성화되어 있으면 True, 비활성화되어 있으면 False
    """
    # networksetup -getairportpower en1
    result = subprocess.run(
        ['networksetup', '-getairportpower', 'en1'],
        capture_output=True,
        text=True,
        check=False
    )

    # 출력: "Wi-Fi Power (en1): On" 또는 "Wi-Fi Power (en1): Off"
    is_enabled = 'On' in result.stdout
    print(f"📡 WiFi 상태: {'활성화' if is_enabled else '비활성화'}")
    return is_enabled


def enable_wifi():
    """
    WiFi 활성화 시도

    Returns:
        bool: 성공 여부
    """
    print("📡 WiFi 활성화 시도 중...")

    # networksetup -setairportpower en1 on
    result = subprocess.run(
        ['networksetup', '-setairportpower', 'en1', 'on'],
        capture_output=True,
        text=True,
        check=False
    )

    if result.returncode == 0:
        print("✓ WiFi 활성화 명령 실행됨")
        return True
    else:
        print(f"⚠️  WiFi 활성화 명령 오류: {result.stderr}")
        return False
