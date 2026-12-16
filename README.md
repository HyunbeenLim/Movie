# Movie

## 서버 실행 방법(첫 실행 시)

### 1. 백엔드

처음 클론했다면 저장소 루트에서 아래 명령을 실행합니다.

```bash
cd Back
py -3 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata accounts movies initial_stars
python manage.py train_movie_model
python manage.py runserver
```

이후 같은 DB를 사용할 때는 `Back` 폴더에서 가상환경을 활성화한 뒤
`python manage.py runserver`로 실행합니다.

기존 DB에서 북마크와 별점 분리 기능을 처음 적용할 때는 아래 두 명령만 추가로 실행합니다.
기존 리뷰와 원래 점수는 유지하고, 같은 사람이 같은 영화에 여러 점수를 남겼다면 가장 최근 점수를 현재 별점으로 사용합니다.
초기 데이터는 다시 불러오지 마세요.

```bash
python manage.py migrate
python manage.py train_movie_model
```

학습 명령은 β의 영화별 열벡터 간 코사인 유사도를 계산해 유사작을 최대 10편씩 모델 파일에 함께 저장합니다.
학습 데이터가 없는 작품에는 유사작이 표시되지 않습니다. 별점과 북마크는 기존 개인화 추천의 입력에 포함되지 않습니다.

### 2. 프런트엔드

백엔드 터미널은 켜둔 채, 새 Git Bash 터미널을 저장소 루트에서 엽니다.

```bash
cd Front
npm install
npm run dev
```

브라우저에서 터미널에 표시된 `Local` 주소로 접속합니다.
기본 주소는 http://localhost:5173 입니다.

## 이후 실행 방법


```bash
cd Back/
python manage.py runserver
```


```bash
cd Front/
npm run dev
```

이후 작업 시 어떤 파일이 바뀌었는지에 따라 서버 실행 이전, 아래와 같은 명령을 추가로 실행합니다.

| 바뀐 것 | 실행할 명령 |
|---|---|
| 백엔드 DB 구조가 바뀜. 예를 들어 영화 모델에 필드가 추가되고 `migrations/`에 새 파일이 생김 | `Back`에서 `python manage.py migrate` |
| 초기 데이터 파일이 바뀜. 예를 들어 `movies.json`에 새 영화가 추가됨 | `Back`에서 `python manage.py loaddata movies` |
| 사이트에서 좋아요를 누르거나 리뷰를 작성함 | 바로 DB에 저장돼서 별도 명령이 필요 없음 |
| `Back/requirements.txt`가 바뀜 | 가상환경을 켠 상태로 `Back`에서 `python -m pip install -r requirements.txt` |
| `Front/package.json`이나 `package-lock.json`이 바뀜 | `Front`에서 `npm install` |