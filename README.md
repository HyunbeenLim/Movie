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
python manage.py loaddata accounts movies
python manage.py runserver
```

이후 같은 DB를 사용할 때는 `Back` 폴더에서 가상환경을 활성화한 뒤
`python manage.py runserver`로 실행합니다.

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
| 사이트에서 좋아요를 누르거나 리뷰를 작성함 | 바로 DB에 저장돼서 별도 명령이 필요 없어 |
| `Back/requirements.txt`가 바뀜 | 가상환경을 켠 상태로 `Back`에서 `python -m pip install -r requirements.txt` |
| `Front/package.json`이나 `package-lock.json`이 바뀜 | `Front`에서 `npm install` |