<p align="center"><img src="assets/hero.ko.png" alt="룩을 만들고 .cube 파일로 내보내요. ffmpeg lut3d와 평균 ΔE2000 0.23." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-27_passing-00a888?style=flat-square" alt="테스트 27개 통과">
  <img src="https://img.shields.io/badge/vs_ffmpeg-ΔE2000_0.23-00a888?style=flat-square" alt="ffmpeg와 비교 실측">
</p>

<h1 align="center">🎞️ 숫자 몇 개로 색감(룩) 10가지를 만들고,<br>.cube 파일은 ffmpeg와 ΔE 0.23 차이로 같아요.</h1>

<h3 align="center">사진·영상용 색감을 .cube 3D LUT로 만들고, 적용하고, 미리 봐요: 따뜻한 필름, 틸·오렌지, 빛바랜 매트, 블리치 바이패스 등.<br>색 패치 1,728개 차트로 ffmpeg 자체의 lut3d 필터와 비교해서 쟀고, CPU만 썼어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 0.23 ΔE</h2><b>ffmpeg lut3d와의 평균 차이</b><br><sub>255단계 중 1단계를 넘게 다른 곳 없음 · 가장 나쁜 패치 1.19 · 룩 10개</sub></td>
<td align="center" width="33%"><h2>📐 0.16 ΔE</h2><b>33³ LUT의 나쁜 쪽 1% 오차</b><br><sub>정확한 룩 함수와 비교 · 17³는 0.74, 65³는 0.05</sub></td>
<td align="center" width="33%"><h2>⚡ 11 ms</h2><b>ffmpeg lut3d로 4K 프레임 1장</b><br><sub>순수 numpy 경로는 4K 1장에 2.9초, 사진 한 장씩 처리할 때만 써요</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#-용어-풀이">📖 용어 풀이</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="우리 구현 vs ffmpeg, LUT 크기별 오차, 4K 프레임 처리 시간" width="100%"></p>

<p align="center"><img src="assets/demo.gif" alt="가상 장면에서 룩 4가지가 세기 0에서 1까지 서서히 입혀지는 모습" width="60%"></p>

## 🌱 처음이라면

**룩(look)**은 색감 스타일이에요. "옛날 필름처럼 따뜻하게", "밤 장면처럼 차갑게" 같은 거예요. 사진·영상 편집 프로그램은 이 스타일을 **LUT(룩업 테이블)**라는 작은 파일에 저장해 두고, 같은 스타일을 여러 사진에 그대로 입혀요. 가장 흔한 LUT 파일은 `.cube`로 끝나는 텍스트 파일이에요.

이 도구는 세 가지를 해요. 숫자 몇 개(온도, 대비, 채도 등)로 룩을 **만들어서** `.cube`로 저장하고, 사진에 **적용해서** 바로 결과를 보여 주고, 한 장의 사진을 모든 룩으로 바꿔 나란히 보여 주는 **콘택트 시트**를 만들어요. 만든 `.cube` 파일은 다빈치 리졸브, 프리미어 프로, ffmpeg에서 열려요.

대표 숫자 **0.23**은 한 가지 질문에 답해요. "내 `.cube`를 여기서 적용한 것과 같은 파일을 ffmpeg로 적용한 것은 색이 얼마나 다를까?" 답은 아주 작은 차이예요. 그래서 이 파일이 다른 프로그램에서도 똑같이 동작한다고 볼 수 있어요.

> [!TIP]
> **일단 해 보고 싶다면** `python -m lut_looks sheet -o looks.png`를 실행하고 `looks.png`를 열어 보세요. 그다음 `python -m lut_looks make warm_film -o warm_film.cube`로 파일을 만들어 편집 프로그램에 불러오면 돼요.

### 🔢 숫자 읽는 법

| 숫자 | 뜻 | 읽는 법 |
|---|---|---|
| **ΔE2000** (예: 0.23) | 사람 눈이 느끼는 기준으로 잰 두 색의 거리 | 0 = 똑같음 · 약 1 = 두 색을 붙여 놓고 겨우 보이는 차이 · 2~3 = 눈에 띔 · 5 이상 = 확실히 다른 색 |
| **255단계 중 n단계** | 8비트 색 채널의 한 칸 (보통 JPG/PNG/영상은 채널마다 0~255, 256칸) | "1단계"는 일반 이미지가 보여 줄 수 있는 가장 작은 칸이라, 형식 자체의 반올림 잡음 수준이에요 |
| **33³** (LUT 크기) | 색을 33 × 33 × 33 격자, 35,937개 점으로 저장해요 | 클수록 정확하고 파일도 커요: 텍스트로 17³는 133 KB, 33³는 970 KB |
| **나쁜 쪽 1%** (p99) | 픽셀의 99%가 이 값 아래에 들어오는 오차 | 평균이 아니라 나쁜 구석을 보여 줘요 |
| **4K 프레임당 ms** | 3840×2160 프레임 1장을 처리하는 밀리초 | 초당 30프레임 영상이면 한 장에 33 ms 아래여야 해요 |

## Before → After

<p align="center"><img src="assets/before-after.ko.png" alt="가상 테스트 장면에 룩 두 가지를 적용하기 전과 후" width="100%"></p>

세 장 모두 이 저장소가 코드로 그린 장면(하늘, 언덕, 호수, 회색 램프, 색 견본)에 실제로 적용한 결과예요. `python assets/src/build.py`로 다시 만들 수 있어요. 내장 룩 전부를 한 장에 모으면 이래요.

<p align="center"><img src="assets/looks.png" alt="원본과 룩 10가지 콘택트 시트" width="100%"></p>

## 🤔 왜 만들었나요

무료 LUT 묶음은 많지만 라이선스가 불분명한 경우가 많고, 어떻게 만들어졌는지도 알 수 없어요. 여기서 룩은 읽고 바꾸고 버전 관리할 수 있는 숫자 몇 개이고, `.cube`는 내보내기일 뿐이에요. 보통 확인하지 않는 부분은 다른 프로그램이 이 파일을 똑같이 읽는지인데, 이 저장소는 색 차트에서 ffmpeg `lut3d`와 직접 비교해서 그 차이를 숫자로 보여 줘요.

| 명령 | 하는 일 |
|---|---|
| `list` | 내장 룩 10개와 숫자를 보여 줘요 |
| `make LOOK -o x.cube` | 룩을 `.cube`로 저장해요 (`--size`, `--strength`, `--set saturation=1.3`) |
| `apply IMG LOOK_OR_CUBE -o out.png` | 이미지에 적용해요 (`--strength`, `--method trilinear\|tetrahedral\|nearest`) |
| `sheet -o looks.png` | 모든 룩 콘택트 시트 (`--source your.jpg`로 내 이미지 사용) |
| `compare IMG LOOK -o ba.png` | 전·후를 나란히 보여 줘요 |
| `video IN LOOK -o out.mp4` | ffmpeg의 `lut3d`로 영상에 적용해요 |
| `sample scene\|chart -o x.png` | 합성 테스트 이미지를 만들어요 |
| `verify [LOOK ...]` | 색 차트에서 ffmpeg와 비교해요 (CIEDE2000) |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="make, apply, verify, sheet 명령과 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/lut-looks
cd lut-looks
pip install -e .                      # numpy와 Pillow가 필요해요. ffmpeg는 선택(영상, verify)
lut-looks sheet -o looks.png          # 가상 장면에 모든 룩 적용
lut-looks make teal_orange -o teal_orange.cube
```

이 코드가 만든 `.cube`(17³)가 `examples/looks/`에 들어 있어요. 33³ 파일은 위처럼 `make`를 실행하면 돼요(기본 크기예요).

```python
from lut_looks import get_look, Lut3D
lut = get_look("warm_film", saturation=1.2).to_lut(33)   # 숫자는 마음대로 덮어써요
lut.write_cube("mine.cube")
graded = Lut3D.read_cube("mine.cube").apply(rgb_float_array, "tetrahedral")   # 0~1 실수 (..., 3) 배열
```

ffmpeg에서 바로 쓰기: `ffmpeg -i in.mp4 -vf "lut3d=file=teal_orange.cube:interp=tetrahedral" out.mp4`. 다빈치 리졸브는 LUT 폴더에 파일을 복사하고, 프리미어는 Lumetri Color, Creative, Look, Browse로 불러와요.

## 📊 결과

<table align="center">
<tr>
<td align="center"><b>ffmpeg lut3d와의 ΔE2000</b><br>평균 0.23, 나쁜 쪽 1% 0.94, 가장 나쁜 패치 1.19<br><sub>위 그림의 <b>Fig. 1</b></sub></td>
<td align="center"><b>항등(identity) LUT</b><br>trilinear·tetrahedral 모두 변화 0단계<br><sub>.cube 저장 후 읽어도 값이 최대 5.1e-7만 달라져요</sub></td>
</tr>
<tr>
<td align="center"><b>LUT 크기</b><br>9³: 1.71 · 17³: 0.74 · 33³: 0.20 · 65³: 0.05 (trilinear, 나쁜 쪽 1% ΔE)<br><sub>위 그림의 <b>Fig. 2</b> · tetrahedral은 1.63, 0.74, 0.16, 0.06</sub></td>
<td align="center"><b>속도, 4K 프레임 1장</b><br>ffmpeg 11 ms · numpy nearest 328 ms · tetrahedral 2.9초 · trilinear 4.2초<br><sub>위 그림의 <b>Fig. 3</b></sub></td>
</tr>
</table>

측정 방법(`python analysis/bench.py`, 원본 숫자는 `analysis/results.json`): AMD64 스레드 32개, numpy 2.4.6, ffmpeg N-118175(2024-12-27 빌드), 2026-12-16, CPU만 사용. 차트는 평평한 패치 1,728개(LUT 격자점 사이에 일부러 놓은 12³ 색)와 회색 램프예요. 두 프로그램 모두 같은 8비트 PNG를 읽고 8비트로 쓰기 때문에 비교하는 값은 이미 반올림된 값이에요. 룩 10개에서 두 결과는 어느 채널이든 최대 1단계만 달랐고, 평균 19.7%의 픽셀은 비트까지 똑같았어요. trilinear와 tetrahedral의 ffmpeg 대비 평균은 거의 같아요(0.235와 0.234). 속도는 numpy는 무작위 4K 데이터 3회의 중앙값이고, ffmpeg는 60프레임의 프레임당 시간(3회 중앙값)에서 필터 없이 돌린 시간을 뺀 값이에요.

## ⚙️ 동작 방식

1. **룩**은 작은 숫자 묶음이고 이 순서로 적용돼요: 노출, 온도·틴트, S자 대비, 그림자·하이라이트 색, 채도, 블리치 바이패스, 감마, 그리고 페이드(검정 띄우기)와 천장(흰색 상한).
2. 이 함수를 N×N×N 색 격자(기본 N = 33)에서 샘플링해요. 이 격자가 **3D LUT**예요.
3. `.cube`는 격자를 텍스트로 저장해요. 격자점마다 `R G B` 한 줄이고, **빨강 인덱스가 가장 빨리 바뀌어요**(다빈치, 프리미어, ffmpeg가 기대하는 순서).
4. LUT를 적용할 때는 각 픽셀이 들어 있는 격자 칸을 찾아서 저장된 색들을 섞어요. **Trilinear(3선형)**는 꼭짓점 8개를 모두 섞어요. **Tetrahedral(사면체)**는 칸을 사면체 6개로 나누고 꼭짓점 4개만 섞는데, 회색 축을 더 잘 따라가요.
5. `--strength 0.5`는 LUT를 항등 LUT와 반반 섞어요. LUT는 표에 대해 선형이라 이 계산은 정확해요.

| 룩 | 느낌 |
|---|---|
| `warm_film` | 따뜻한 밝은 곳, 살짝 청록빛 그림자, 띄운 검정 |
| `teal_orange` | 청록 그림자, 주황 하이라이트, 강한 대비 |
| `faded_matte` | 검정은 올리고 흰색은 낮춘 부드러운 색 |
| `bleach_bypass` | 은빛으로 거칠고, 색은 적고 대비는 높음 |
| `cool_night` | 어둡고 파랗고 차분함 |
| `golden_hour` | 따뜻한 빛, 부드러운 대비 |
| `vivid_pop` | 채도 높고 선명함 |
| `cross_process` | 청록 그림자, 주황·노랑 하이라이트, 강한 대비 |
| `soft_pastel` | 밝고 납작하고 연한 색 |
| `mono_noir` | 대비 강한 흑백 |

## 🖼️ 내 사진 쓰기 (선택)

여기서는 사진이 하나도 필요 없어요. 콘택트 시트와 데모는 코드로 그린 장면을 써요. 내 파일에 적용하고 싶다면 직접 지정하세요: `lut-looks apply my.jpg warm_film -o out.png` 또는 `lut-looks sheet --source my.jpg -o looks.png`. 도구는 이름을 준 파일만 읽어요.

## ⚠️ 한계

- **화면 기준 sRGB / Rec.709만 다뤄요.** 룩은 보통의 감마 인코딩된 0~1 영상·사진을 가정해요. 로그나 HDR 영상(S-Log, V-Log, HLG, PQ)은 먼저 변환 LUT가 필요해요.
- **색 영역(gamut) 매핑은 없어요.** 0~1을 벗어난 색은 잘라 내요. 일반 `.cube`도 똑같이 동작해요.
- **CLI는 8비트 이미지만 다뤄요.** `apply`는 8비트 RGB로 읽고 써요(알파, 16비트 파일은 유지되지 않아요). numpy API 자체는 실수로 계산해요.
- **영상에는 numpy 경로가 느려요.** tetrahedral로 4K 1장에 2.9초예요. 영상은 `lut-looks video`(ffmpeg)를 쓰세요.
- **이렇게 부드러운 룩에서는 tetrahedral이 trilinear보다 조금만 나아요**(33³ 나쁜 쪽 1%: 0.16 대 0.20 ΔE, 평균은 같음). 손으로 만든 뾰족한 LUT에서 더 차이가 나요.
- **3D LUT만 지원해요.** 1D LUT와 0~1이 아닌 `DOMAIN_MIN/MAX`는 오류로 거부해요. 룩은 취향 좋은 출발점이지 필름 재현이 아니에요.
- 비교는 ffmpeg로만 했어요. 다빈치 리졸브와 프리미어는 여기서 시험하지 못했어요.

## 📖 용어 풀이

- **LUT(룩업 테이블):** "이 입력 색은 저 출력 색으로"를 적어 둔 표예요. 색감을 빠르게 입히는 데 써요.
- **.cube:** 텍스트로 된 LUT 파일 형식이에요(어도비·리졸브 방식). 크기를 적은 머리말 다음에 격자점마다 RGB 한 줄씩 있어요.
- **3D LUT:** 입력이 R, G, B 세 개를 함께 쓰는 LUT예요. 밝기뿐 아니라 색조와 채도도 바꿀 수 있어요.
- **보간(interpolation):** 격자점 사이에 있는 색의 출력값을 추정하는 일이에요. trilinear와 tetrahedral은 그 방법 두 가지예요.
- **ΔE(델타 E), CIEDE2000:** 두 색이 사람 눈에 얼마나 다르게 보이는지 나타내는 숫자예요. 작을수록 가까워요.
- **색 영역(gamut):** 화면이나 형식이 보여 줄 수 있는 색의 범위예요. sRGB와 Rec.709는 같은 범위를 써요.
- **Rec.709:** HD 영상의 표준 색 규격이에요. 사진용 sRGB와 색이 거의 같아요.
- **단계(0~255):** 8비트 색 채널의 한 칸이에요.
- **항등(identity) LUT:** 아무것도 바꾸지 않는 LUT예요. 처리 과정이 맞는지 점검하는 데 써요.
- **세기(strength):** 룩을 얼마나 입힐지, 0(없음)에서 1(전부)까지예요.

## ⭐ 도움이 됐다면

별을 눌러 주시면 다른 분들이 찾기 쉬워져요. 보고 싶은 룩이 있으면 이슈로 알려 주세요.

## 📄 라이선스

MIT, [LICENSE](LICENSE)와 [CREDITS.ko.md](CREDITS.ko.md)를 보세요. 룩, LUT, 테스트 이미지는 모두 이 저장소의 코드가 만들어요.
