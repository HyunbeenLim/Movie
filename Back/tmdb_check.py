"""Run from Movie/Back. Default: five films. --all: all films in movies.json."""
import argparse
import json
import os
import time
from pathlib import Path
from collections import Counter
import requests
import environ

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--language', default='en-US')
    args = parser.parse_args()
    env = Path('.env')
    if env.exists():
        environ.Env.read_env(str(env.resolve()))
    token = os.getenv('TMDB_READ_TOKEN','').strip()
    key = os.getenv('TMDB_API_KEY','').strip()
    if not (token or key):
        raise SystemExit('Back/.env 파일에 TMDB_READ_TOKEN 또는 TMDB_API_KEY를 넣어 주세요.')
    session = requests.Session()
    if token:
        session.headers['Authorization'] = 'Bearer ' + token
    else:
        session.params['api_key'] = key

    def get(path, **params):
        for attempt in range(5):
            time.sleep(.25)
            try:
                res = session.get('https://api.themoviedb.org/3/movie/' + path,
                                  params=params, timeout=20, allow_redirects=False)
                if res.status_code in (401,403):
                    raise SystemExit('인증 실패. 키 종류와 .env 설정을 확인해 주세요.')
                if res.status_code == 429 or res.status_code >= 500:
                    wait = res.headers.get('Retry-After','')
                    time.sleep(int(wait) if wait.isdigit() else 2**attempt)
                    continue
                if res.status_code != 200:
                    raise RuntimeError('HTTP ' + str(res.status_code))
                return res.json()
            except requests.RequestException:
                time.sleep(2**attempt)
        raise RuntimeError('연결 실패 또는 요청 제한')

    films = {872585:'오펜하이머',157336:'인터스텔라',693134:'듄: 파트 2',
             1184918:'와일드 로봇',299534:'어벤져스: 엔드게임'}
    if args.all:
        path = Path('movies/fixtures/movies.json')
        if not path.is_file():
            raise SystemExit('Movie/Back에서 실행해 주세요.')
        films = {r['pk']:r['fields']['title'] for r in json.loads(path.read_text(encoding='utf8'))
                 if r['model']=='movies.movie'}
    users = Counter()
    count = rated = ok = 0
    print('언어', args.language, '| 전체 투표 수 / 리뷰 수 / 평점 포함 리뷰 수')
    for i,(pk,title) in enumerate(films.items(),1):
        try:
            data = get(str(pk),language=args.language,append_to_response='reviews')
            response = data.get('reviews')
            if not response or 'results' not in response:
                response = get(f'{pk}/reviews',language=args.language)
            rows = list(response['results'])
            for page in range(2,response['total_pages']+1):
                rows.extend(get(f'{pk}/reviews',language=args.language,page=page)['results'])
            unique = {r['id']:r.get('author_details') or {} for r in rows}
            n = sum(d.get('rating') is not None for d in unique.values())
            users.update({d['username'] for d in unique.values() if d.get('username')})
            ok += 1
            count += len(unique)
            rated += n
            print(f'[{i}/{len(films)}] {title} | {data["vote_count"]:,} / {len(unique):,} / {n:,}',flush=True)
        except (RuntimeError,KeyError,TypeError):
            print(f'[{i}/{len(films)}] {title} 조회 실패',flush=True)
    print(f'성공 {ok}/{len(films)}편 | 리뷰 {count:,}건 | 평점 포함 {rated:,}건 | 평점 없음 {count-rated:,}건')
    print(f'작성자명 {len(users):,}개 | 2편 이상 작성 {sum(n>=2 for n in users.values()):,}개')

if __name__ == '__main__':
    main()
