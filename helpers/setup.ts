import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

/**
 * 테스트 데이터 복사
 * 원본 폴더를 복사하여 테스트 데이터 생성
 */
export async function copyTestData(source: string, destination: string) {
  console.log(`📁 테스트 데이터 복사: ${source} → ${destination}`);

  try {
    await execAsync(`rm -rf "${destination}"`);
    await execAsync(`cp -R "${source}" "${destination}"`);
    console.log('✓ 테스트 데이터 복사 완료');
  } catch (error: any) {
    console.error(`❌ 테스트 데이터 복사 실패: ${error.message}`);
    throw error;
  }
}

/**
 * Discover 테스트 데이터 세팅
 */
export async function setupDiscoverTestData() {
  await copyTestData('/Users/aqa/test_data_org', '/Users/aqa/test_data_discover');
}

/**
 * DLP 테스트 데이터 세팅
 */
export async function setupDLPTestData() {
  await copyTestData('/Users/aqa/test_data_org', '/Users/aqa/test_data_dlp');
}

/**
 * 모든 Finder 창 종료
 */
export async function closeAllFinders() {
  console.log('🔍 모든 Finder 창 종료 중...');

  try {
    const script = `tell application "Finder" to close every window`;
    await execAsync(`osascript -e '${script}'`);
    console.log('✓ Finder 창 종료 완료');
  } catch (error: any) {
    console.error(`⚠️  Finder 종료 실패: ${error.message} (계속 진행)`);
  }
}

/**
 * 모든 Chrome 브라우저 종료
 * (Playwright 사용 시 일반적으로 불필요)
 */
export async function closeAllChromeBrowsers() {
  console.log('🌐 모든 Chrome 브라우저 종료 중...');

  try {
    await execAsync('killall "Google Chrome" 2>/dev/null || true');
    console.log('✓ Chrome 브라우저 종료 완료');
  } catch {
    console.log('✓ Chrome 브라우저가 실행 중이지 않음');
  }
}

/**
 * USB에서 파일 삭제
 */
export async function removeFileInUSB(filePath: string) {
  console.log(`🗑️  USB 파일 삭제: ${filePath}`);

  try {
    await execAsync(`rm -f "${filePath}"`);
    console.log('✓ USB 파일 삭제 완료');
  } catch {
    console.log('✓ USB 파일이 없거나 이미 삭제됨');
  }
}

/**
 * 파일 존재 여부 확인
 */
export async function checkFileExists(filePath: string): Promise<boolean> {
  try {
    await execAsync(`test -f "${filePath}"`);
    return true;
  } catch {
    return false;
  }
}

/**
 * 파일 열기 (macOS)
 */
export async function openFile(filePath: string) {
  console.log(`📄 파일 열기: ${filePath}`);

  try {
    await execAsync(`open "${filePath}"`);
    console.log('✓ 파일 열기 완료');
  } catch (error: any) {
    console.error(`❌ 파일 열기 실패: ${error.message}`);
    throw error;
  }
}

/**
 * AppleScript 실행
 */
export async function runAppleScript(script: string) {
  try {
    const escapedScript = script.replace(/'/g, "'\\''");
    const result = await execAsync(`osascript -e '${escapedScript}'`);
    return result.stdout.trim();
  } catch (error: any) {
    console.error(`❌ AppleScript 실행 실패: ${error.message}`);
    throw error;
  }
}

/**
 * Discover 테스트 전체 Setup
 * (beforeAll에서 사용)
 */
export async function setupDiscoverTests() {
  console.log('🔧 Discover 테스트 환경 준비 중...\n');

  await setupDiscoverTestData();
  await closeAllFinders();

  console.log('\n✅ Discover 테스트 환경 준비 완료\n');
}
