# Youtube Comment Analysis

유튜브 검색 결과와 댓글을 기반으로 영상별 반응을 수집하고, A15T API를 통해 요약 인사이트를 생성하는 로컬 웹 앱입니다.

## 구성

- `index.html`: 브라우저 UI
- `server.py`: 정적 파일 서빙 + `/api/proxy/analyze` 프록시
- `run_app.bat`: Windows에서 빠른 실행
- `test_api.py`: A15T API 직접 호출 테스트
- `test_proxy.py`: 로컬 프록시 테스트

## 요구 사항

- Python 3.10+
- YouTube Data API Key
- A15T API Key

## 빠른 시작

### 1. 저장소 받기

```bash
git clone https://github.com/tyler-bit-ai/YoutubeCommentAnalysis.git
cd YoutubeCommentAnalysis
```

### 2. 서버 실행

```bash
python server.py
```

또는 Windows에서는 `run_app.bat`를 실행해도 됩니다.

브라우저에서 `http://localhost:8000`을 엽니다.

### 3. API Key 입력

환경 설정에서 아래 값을 입력합니다.

- `YouTube Data API Key`: 필수
- `A15T API Key`: 서버 환경변수에 `A15T_API_KEY`를 설정하지 않았다면 필수

입력한 값은 `sessionStorage`에만 저장되며 브라우저 세션이 끝나면 사라집니다.

## 서버 운영자 방식

공개 배포를 하면서 사용자가 A15T Key를 매번 입력하지 않게 하려면 서버를 운영하는 사람이 환경변수에 직접 넣을 수 있습니다.

### PowerShell

```powershell
$env:A15T_API_KEY="your-a15t-api-key"
python server.py
```

### cmd

```cmd
set A15T_API_KEY=your-a15t-api-key
python server.py
```

선택 가능한 환경변수:

- `A15T_API_KEY`: 서버가 사용할 기본 A15T 키
- `A15T_API_URL`: 기본값은 `https://api.platform.a15t.com/v1/chat/completions`
- `DEFAULT_MODEL`: 기본값은 `openai/gpt-4o-mini-2024-07-18`
- `PORT`: 기본값은 `8000`

## 공개 배포 시 주의

- API Key를 `index.html`, `server.py`, 테스트 파일에 하드코딩해서 올리지 마세요.
- public GitHub 저장소는 키가 올라가는 즉시 유출된 것으로 봐야 합니다.
- 사용자 각자가 자신의 키를 입력하게 하는 방식이 가장 안전합니다.
- 운영자가 키를 숨기고 싶다면 반드시 서버 환경변수로만 관리해야 합니다.
- GitHub Pages만으로는 이 앱을 그대로 운영할 수 없습니다. 현재 구조는 `server.py` 프록시가 필요합니다.

## 테스트

직접 API 테스트:

```powershell
$env:A15T_API_KEY="your-a15t-api-key"
python test_api.py
```

프록시 테스트:

```powershell
$env:A15T_API_KEY="your-a15t-api-key"
python server.py
python test_proxy.py
```

## 배포 체크리스트

- `README.md` 포함
- `.gitignore` 포함
- API Key 제거 확인
- 저장소를 Public으로 전환
- GitHub에 코드 push

