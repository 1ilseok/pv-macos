"""
마우스 좌표 확인 도구

사용법:
1. 이 스크립트를 실행
2. Finder 창을 열고 파일 위에 마우스를 올림
3. 터미널에서 좌표 확인
4. Ctrl+C로 종료
"""

import pyautogui
import time

print("=" * 60)
print("마우스 좌표 확인 도구")
print("=" * 60)
print("\n지침:")
print("1. Finder 창을 열고 복사할 파일 위에 마우스를 올리세요")
print("2. 좌표가 실시간으로 출력됩니다")
print("3. Ctrl+C를 누르면 종료됩니다\n")
print("=" * 60)
print()

try:
    while True:
        x, y = pyautogui.position()
        position_str = f"마우스 위치: X={x:4d}, Y={y:4d}"

        # 화면 정보
        screen_width, screen_height = pyautogui.size()
        half_width = screen_width // 2

        # 어느 쪽 창인지 표시
        if x < half_width:
            side = "왼쪽 창 (USB)"
        else:
            side = "오른쪽 창 (로컬)"

        # 이전 줄 지우고 새로 출력 (같은 줄에 계속 업데이트)
        print(f"\r{position_str} - {side}  ", end='', flush=True)

        time.sleep(0.1)  # 0.1초마다 업데이트

except KeyboardInterrupt:
    print("\n\n종료되었습니다.")
    print(f"\n마지막 좌표: ({x}, {y})")
