# Movie

## 서버 실행 방법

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