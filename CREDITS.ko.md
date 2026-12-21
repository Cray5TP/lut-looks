# 크레딧

- 룩, `examples/looks/`의 `.cube` 파일, 테스트 이미지는 모두 이 저장소의 코드가 직접 만들어요. 남이 만든 LUT 파일·사진·영상은 들어 있지 않아요.
- 비교 사진 라벨은 **Pillow**에 들어 있는 기본 글꼴(퍼블릭 도메인)로 그려요. **numpy**, **Pillow**는 PyPI에서 설치하는 실행 의존성이에요.
- **Inter**, **JetBrains Mono**(SIL OFL 1.1)는 README 이미지에만 쓰고 Google Fonts에서 불러와요. **Pretendard**(SIL OFL 1.1)는 `*.ko.png`의 한글에 쓰고 공개 CDN에서 불러와요.
- **ffmpeg**는 포함하지 않아요. `lut-looks video`, `lut-looks verify`, 벤치마크에서 `lut3d` 기준 구현으로 써요.
- CIEDE2000 시험값은 Sharma, Wu, Dalal(2005) 논문에 공개된 자료에서 가져왔어요.
