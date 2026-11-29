# hocate (Horizon-OC hekate) Nyx 한국어 UI 패치 설명서

이 패키지는 **hocate 6.5.5 / Nyx 1.9.5** 기준으로 Nyx 메뉴를 한국어로 바꾼 수정본 소스입니다.
기준 소스는 `Horizon-OC/hekate` 저장소의 커밋 `4d441534f0a7` (2026-11-11)입니다.

> ⚠️ 이 수정본은 **실기기 테스트를 하지 않은 상태**입니다. 적용하기 전에 원본 파일을 꼭 백업해 주세요.
> 문제가 생겨도 `bootloader/sys` 안의 원본 두 파일을 되돌리면 바로 복구할 수 있습니다.

---

## 1. 무엇이 바뀌었나요?

| 구분 | 내용 |
|---|---|
| 한글 글꼴 | Noto Sans CJK KR(Medium)로 만든 한글 2,350자(KS X 1001 완성형) 20px/30px 글꼴을 `res.pak` 뒤쪽에 추가 |
| 글꼴 연결 | 기존 InterUI 20/30 글꼴 뒤에 한글 글꼴을 이어 붙임(`lv_font_korean.c`, 이진 탐색으로 빠르게 찾음) |
| UTF-8 | LVGL의 UTF-8 지원을 켬(`LV_TXT_UTF8 1`) |
| 안전장치 | `res.pak`에 한글 데이터 표식(`NYXKOR01`)이 없으면 한글 글꼴을 연결하지 않음 → 화면이 깨지지 않고 한글만 안 보임 |
| 번역 | Nyx 메뉴 문구 약 1,100개(홈, 도구, 파일, 기기 정보, 옵션, 백업/복원, emuMMC, 파티션 관리자, L4T RAM OC 등) |
| 버그 방지 | UTF-8에서 글자 위치가 달라지는 부분 2곳 수정(진행 표시 갱신, 백업 창 제목) |

화면 예시(실제 `res.pak` 글꼴 데이터로 그린 미리보기)는 `docs/preview_20.png`, `docs/preview_30.png`를 확인해 주세요.

---

## 2. 패키지 구성

```
hocate-ko/
├─ README_KO.md                      ← 이 설명서
├─ korean-ui.patch                   ← 원본 대비 변경 사항 (git diff)
├─ prebuilt/bootloader/sys/res.pak   ← 한글 글꼴이 들어간 res.pak (바로 사용 가능, 빌드 불필요)
├─ docs/preview_*.png                ← 한글 표시 미리보기
├─ .github/workflows/build-korean-nyx.yml ← GitHub에서 자동 빌드
├─ tools/korean_font/                ← 글꼴 생성·번역 적용 도구
│   ├─ gen_korean_font.py            ← res.pak에 한글 글꼴 추가 + 헤더 생성
│   ├─ apply_translations.py         ← 번역 파일을 소스에 적용(검증 포함)
│   ├─ translations/*.c.txt          ← 파일별 번역표 (원문 / 번역)
│   ├─ extract_strings.py, preview.py, host_test.c
└─ (나머지) hocate 전체 소스
```

**빌드가 필요한 파일은 `nyx.bin` 하나뿐**이고, `res.pak`은 이미 만들어져 있습니다.

---

## 3. 빌드 방법 A — GitHub Actions (PC에 빌드 도구를 설치하지 않는 방법, 추천)

> 소스 파일이 700개가 넘어서 GitHub 웹 업로드(한 번에 100개 제한)로는 올리기 어렵습니다.
> 무료 프로그램 **GitHub Desktop**으로 올리는 방법을 안내드립니다.

1. [GitHub Desktop](https://desktop.github.com/)을 설치하고 GitHub 계정으로 로그인합니다.
2. 이 zip의 압축을 풉니다. (`hocate-ko` 폴더가 나옵니다.)
3. GitHub Desktop에서 **File → Add local repository** → `hocate-ko` 폴더 선택
   → "이 폴더는 저장소가 아닙니다"라는 안내가 나오면 **create a repository** 를 누르고 **Create repository** 를 누릅니다.
4. 상단의 **Publish repository** 를 누릅니다. (*Keep this code private* 체크 상태로 올려도 됩니다.)
5. 웹 브라우저에서 방금 올린 저장소의 **Actions** 탭으로 이동합니다. 처음이면 워크플로 사용 허용 버튼을 누릅니다.
6. `Build Korean Nyx (hocate)` → **Run workflow** 를 누릅니다. (업로드 직후 자동으로 실행되기도 합니다.)
7. 몇 분 뒤 초록색 체크가 뜨면 실행 결과 페이지 아래쪽 **Artifacts** 의 `hocate-korean-sd` 를 내려받습니다.
8. 압축을 풀면 `bootloader/sys/nyx.bin`, `bootloader/sys/res.pak` 두 파일이 들어 있습니다. → **5. SD 카드에 적용하기**로 이동하세요.

빌드가 실패하면 Actions 로그에서 빨간색으로 표시된 단계의 내용을 알려주시면 원인을 같이 봐 드릴게요.

---

## 4. 빌드 방법 B — PC에서 직접 빌드

### Windows
1. [devkitPro 설치 프로그램](https://github.com/devkitPro/installer/releases)을 받아 설치합니다. 구성 요소에서 **GBA/NDS 개발(devkitARM)** 이 포함되도록 선택합니다.
2. 시작 메뉴의 **devkitPro → MSYS2** 를 엽니다.
3. 압축을 푼 폴더로 이동해 빌드합니다. (예: `C:\hocate-ko` 인 경우)
   ```sh
   cd /c/hocate-ko
   make -j4
   ```

### Linux / macOS
1. devkitPro pacman 설치 후 devkitARM을 설치합니다.
   ```sh
   sudo dkp-pacman -S gba-dev        # devkitARM 포함
   export DEVKITARM=/opt/devkitpro/devkitARM
   ```
2. 빌드합니다.
   ```sh
   cd hocate-ko
   make -j"$(nproc)"
   ```

빌드가 끝나면 `output/nyx.bin` 이 생깁니다. `res.pak`은 `prebuilt/bootloader/sys/res.pak`을 사용합니다.

---

## 5. SD 카드에 적용하기

1. **백업:** SD 카드의 `bootloader/sys/nyx.bin`, `bootloader/sys/res.pak` 을 PC에 복사해 둡니다.
2. **교체:** 새 `nyx.bin`, `res.pak` 두 파일을 `bootloader/sys/` 에 덮어씁니다. **두 파일을 반드시 함께 교체**하세요.
   - `nyx.bin`만 바꾸면: 메뉴는 정상 동작하지만 한글이 보이지 않습니다(빈칸).
   - `res.pak`만 바꾸면: 원래 영어 화면 그대로입니다(문제없음).
3. hekate 페이로드(`hekate_ctcaer_*.bin` 등)와 나머지 파일은 **그대로 두면 됩니다.** 같은 버전(Nyx 1.9.5)으로 빌드되기 때문입니다.
4. 스위치를 켜서 Nyx 화면이 한국어로 나오는지 확인합니다.

### 복구 방법
- 백업해 둔 원본 `nyx.bin`, `res.pak` 두 파일을 `bootloader/sys/`에 다시 덮어쓰면 끝입니다.
- Nyx가 아예 뜨지 않는 경우에도 hekate 본체는 영향을 받지 않으므로, SD 카드를 PC에 연결해서 파일만 되돌리면 됩니다.

---

## 6. 일부러 영어로 남긴 부분

| 항목 | 이유 |
|---|---|
| 토글 버튼의 `ON` / `OFF` | Nyx가 이 꼬리말을 **바이트 길이로 잘라내는** 구조라, 한글로 바꾸면 버튼 글자가 깨집니다. |
| 키보드의 `Delete` 키 | 키보드 버튼 동작과 연결되어 있어 안전을 위해 유지 |
| 레지스터/퓨즈/벤치마크 표, 제조사·모델명 | 기술 용어이며 열 정렬이 깨지지 않게 유지 |
| 크레딧(만든 사람) 화면, 파일에 기록되는 내용(ini, 해시 파일) | 라이선스 표기 및 파일 호환성 |
| `hekate` 본체(페이로드)의 텍스트 화면 | 8x8 비트맵 글꼴만 있어 한글 표시 불가(Nyx 오류 화면 포함) |

---

## 7. 알려진 제한 사항

- **실기기 미검증:** 소스 문법 검사와 글꼴 데이터 검증(호스트 테스트)은 통과했지만, 이 환경에 ARM용 C 라이브러리가 없어 `nyx.bin` 빌드는 직접 해 주셔야 합니다.
- **버튼·라벨 폭:** 한국어 문장이 영어보다 길거나 짧아, 일부 버튼이나 창에서 글자가 살짝 넘치거나 줄바꿈될 수 있습니다. 발견하시면 알려주세요. `translations/*.c.txt`에서 문구만 고쳐 다시 적용하면 됩니다.
- **한글 범위:** 완성형 2,350자만 들어 있습니다. 그 밖의 글자(예: 일부 옛한글·드문 글자)는 빈칸으로 보입니다.
- **파일 이름:** 파일 탐색기에서 UTF-8이 아닌 특수문자는 표시되지 않습니다(원래는 깨진 문자로 표시되던 부분).
- **버전:** hocate가 업데이트되어 `res.pak` 원본 크기가 바뀌면 글꼴 위치가 달라지므로 **8번 방법으로 다시 생성**해야 합니다.

---

## 8. 다른 hocate 버전에 다시 적용하기

새 버전 소스와 그 버전의 원본 `res.pak`이 필요합니다. Python 3와 Pillow(`pip install pillow`)를 사용합니다.

```sh
# 1) 글꼴 연결·UTF-8·도구 적용 (메뉴 소스 파일은 제외)
git apply --exclude='nyx/nyx_gui/frontend/*' korean-ui.patch

# 2) 메뉴 번역 + UTF-8 위치 보정 적용
#    (형식 지정자·색상 코드·줄 수가 다르거나 원문이 바뀐 문구는 건너뛰고 목록으로 알려줍니다)
python3 tools/korean_font/apply_translations.py .

# 3) 한글 글꼴 생성 (원본 res.pak 기준으로 새 res.pak + 헤더 생성)
python3 tools/korean_font/gen_korean_font.py \
    --respak <원본 res.pak> \
    --out prebuilt/bootloader/sys/res.pak \
    --header bdk/libs/lvgl/lv_fonts/lv_font_korean_data.h \
    --src-root . \
    --font <NotoSansCJK-Medium.ttc 경로> --font-index 1
```

- Windows에서 글꼴은 Noto Sans CJK KR(또는 Noto Sans KR)을 받아 `--font`로 지정하세요. 단일 글꼴 파일(.otf/.ttf)이면 `--font-index 0`입니다.
- `apply_translations.py --check` 로 소스를 바꾸지 않고 검사만 할 수 있습니다.
- 새 버전에서 원문이 바뀐 문구는 `original literal not found`로 표시됩니다. 해당 번역 파일의 `<` 줄을 새 원문으로 고치면 됩니다.
- 번역 파일 형식: `< 원문` 다음 줄에 `> 번역`. 끝에 공백이 필요한 문자열은 `{SP}`로 적습니다.

---

## 9. 변경된 소스 파일

| 파일 | 변경 |
|---|---|
| `bdk/libs/lv_conf.h` | UTF-8 켜기, `USE_KOREAN_FONT` 추가 |
| `bdk/libs/lvgl/lv_fonts/lv_font_korean.c` (신규) | 한글 글꼴 정의, 이진 탐색, res.pak 표식 검사 |
| `bdk/libs/lvgl/lv_fonts/lv_font_korean_data.h` (신규, 자동 생성) | res.pak 안의 글꼴 위치 |
| `bdk/libs/lvgl/lv_fonts/lv_font_builtin.c/.h` | 한글 글꼴 연결 |
| `bdk/libs/lvgl/lv_objx/lv_btnm.c` | 버튼·탭 이름 앞의 제어 바이트(`\221` 등)를 그리지 않도록 수정 (UTF-8에서 `?`로 보이던 문제) |
| `nyx/Makefile` | `lv_font_korean` 오브젝트 추가 |
| `nyx/nyx_gui/frontend/*.c` | 메뉴 문구 번역, UTF-8 글자 위치 보정 |
