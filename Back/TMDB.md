# TMDB 갱신

Back 폴더에서 가상환경을 활성화한 뒤 실행합니다. 기존 DB는 먼저 백업하세요.
Back/.env에는 TMDB_READ_TOKEN 또는 TMDB_API_KEY 중 하나를 설정합니다.
토큰이 우선이며 .env는 커밋하지 않습니다.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py update_movies
python manage.py update_reviews
python manage.py train_movie_model
```

- 기존 영화는 TMDB ID를 유지해 회원 활동과 연결합니다. 2024년 9월부터 오늘까지 월별 인기순 2페이지에서 포스터가 있는 개봉작도 수집합니다. 성인물은 제외합니다. 한국어 예고편이 없고 저장된 영상도 없으면 영어 예고편을 조회합니다.
- 다음 갱신부터는 예를 들어 `python manage.py update_movies --since 2026-12-01 --pages 3`으로 탐색 범위를 조절합니다. 기존 영화 갱신을 생략하려면 `--new-only`를 추가합니다.
- 두 수집 명령에 `--ids 11 872585`를 붙이면 해당 영화만 처리합니다. 실패한 ID는 같은 방식으로 재시도하세요. 성공분은 유지되고 원격에서 사라진 항목은 자동 삭제하지 않습니다.
- 영어 리뷰 전 페이지를 조회합니다. 리뷰 원문은 저장하지 않습니다. 개별 평점은 6/10 이상이면 긍정입니다. 무평점은 기존 노트북의 Transformers 대신 VADER compound 점수로 분류합니다. 0.05 이상은 긍정, -0.05 이하는 부정이며 중립은 제외합니다. 두 분류기의 결과가 다를 수 있습니다.
- 외부 리뷰는 회원 한줄평과 분리합니다. 기존 sentiment.json의 작성자명은 특수문자를 제거한 표시명 또는 계정명으로 대조하므로 동명이인이나 개명 시 오차가 가능합니다. 같은 계정과 영화에는 가장 최근에 수정된 유효 평가를 사용합니다.
- 신작은 목록에 바로 표시됩니다. 학습할 평가가 없는 영화는 모델에 포함되지 않습니다. 기존 Binary 모델은 긍정 평가로 취향을 학습합니다. 수집 후 학습 명령을 별도로 실행하세요. 자동 일정은 설정하지 않습니다.

## 한국어 제목과 영화 배경

표시 제목에 한글 완성형 음절이 한 글자 이상 있는 작품만 노출하고 학습합니다. 원어가 영어인 작품도 한국어 제목이 있으면 포함됩니다. 숫자나 알파벳만 있는 제목은 제외됩니다. 기존 영화와 회원 기록은 삭제하지 않으며 추후 한국어 제목이 생기면 전체 갱신 시 다시 포함됩니다. 필터 적용 후에는 한 번 재학습하세요.

```bash
python manage.py update_movies --status
python manage.py update_movies --missing-backdrops
python manage.py train_movie_model
```

첫 명령은 API 호출 없이 DB의 저장 경로 수를 표시합니다. 두 번째는 경로가 비어 있는 대상만 TMDB 이미지 목록에서 보완합니다. 특정 영화만 확인하려면 두 번째 명령에 `--ids 299536`을 추가하세요. 배경이 제공되지 않는 작품은 미저장으로 남을 수 있습니다.
