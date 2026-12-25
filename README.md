# SEDG 새 홈페이지 (2차안: 8개 프로그램 카드)

www.sedesign.kr 을 공공문제 해결 중심으로 바꾸는 정적 사이트입니다. `docs/`를 GitHub Pages가 게시합니다.

- `src/programs.py`: 8개 프로그램 카드와 전용 페이지 문구
- `src/data.py`: 의제와 프로젝트 문구. 글은 여기서 고칩니다.
- `src/build.py`: 페이지 틀. `python3 src/build.py`로 `docs/`를 다시 만듭니다(Pillow 필요).
- `docs/assets/site.css`, `site.js`: 스타일과 상호작용

문제 제안하기 화면은 낱말 기준으로 의제와 사례를 찾는 시범 기능입니다. 생성형 AI와 서버를 쓰지 않으며 입력을 저장하지 않습니다. AI를 연결할 때는 `site.js`의 `analyse()`를 바꿉니다.

검토 중인 안이므로 검색엔진에 노출되지 않게 했습니다. 정식 공개 때 `build.py`의 `noindex`와 `robots.txt`를 고칩니다.

사진과 로고의 권리는 SEDG와 각 권리자에게 있습니다.

1차안은 태그 `v1`에 있습니다.
