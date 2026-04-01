# Youtube Comment Analysis

YouTube 검색 결과에서 로밍 관련 영상을 찾고, 댓글을 수집해 `Strategic Insight` 형태로 정리해 주는 로컬 웹 대시보드입니다.  
정적 프론트엔드(`index.html`)와 간단한 Python 프록시 서버(`server.py`)로 구성되어 있으며, YouTube API와 A15T API를 사용합니다.  
민감한 API Key는 코드에 하드코딩하지 않고 `.env`에서 로드합니다.

## 주요 기능

- 키워드 기반 YouTube 영상 검색
- 카드형 대시보드에서 영상별 조회수, 댓글 수, `구독자 대비 조회수 N배` 확인
- 댓글 기반 시장 반응 요약, 로밍 선택 이유, eSIM 이탈 요인 분석
- 긍정/부정 모두를 반영한 균형형 `Strategic Insight`
- 긍정 대표 댓글 1개, 부정 대표 댓글 1개 표시
- 댓글이 50개를 초과하면 무작위 50개를 샘플링해 토큰 사용량 제어
- 분석 결과에 실제 분석 댓글 수와 분석 범위 표시

## 화면 예시

### 대시보드

![Dashboard](docs/images/dashboard.png)

### 분석 결과 화면

![Analysis Result](docs/images/analysis-result.png)

## 실행 방법

### 1. 프로젝트 폴더로 이동

```powershell
cd "C:\Anti gravity\Youtube_comment_analysis"
```

### 2. `.env` 파일 준비

프로젝트 루트에 `.env` 파일을 만듭니다.

```env
YOUTUBE_API_KEY=your_youtube_api_key
A15T_API_KEY=your_a15t_api_key
```

- `YOUTUBE_API_KEY`: YouTube 검색/댓글 수집용
- `A15T_API_KEY`: 분석 모델 호출용

`.env.example`를 복사해서 `.env`로 만든 뒤 값을 채워도 됩니다.

### 3. 서버 실행

가장 간단한 방법:

```powershell
.\run_app.bat
```

직접 실행:

```powershell
python server.py
```

브라우저에서 아래 주소로 접속합니다.

```text
http://localhost:8000
```

## 구성 파일

- `index.html`: 전체 UI와 클라이언트 로직
- `server.py`: YouTube/A15T 프록시와 정적 파일 서버
- `run_app.bat`: Windows 실행 스크립트
- `.env.example`: 환경변수 예시 파일
- `docs/images/`: README용 화면 캡처 이미지

## 분석 방식

이 프로젝트는 YouTube 댓글을 수집한 뒤 분석 모델에 전달합니다.

- 댓글 수가 `50개 이하`이면 전부 분석
- 댓글 수가 `50개 초과`이면 무작위 `50개`를 샘플링해 분석
- 답글도 함께 수집 대상에 포함
- 분석 결과에는 전수 분석인지, 샘플 분석인지 범위를 명시

즉, 현재 버전은 무조건 전체 댓글을 다 토큰에 넣는 방식이 아니라, 댓글이 많을 때는 비용과 속도를 고려해 샘플링하도록 설계되어 있습니다.

## 최근 반영 사항

- 깨진 버튼 텍스트 수정
- `조회 도달률` 표기를 `구독자 대비 조회수 N배`로 변경
- 긍정 편향을 줄이고 댓글 기반으로 긍정/부정을 균형 있게 반영
- 부정 댓글 비중이 높으면 분석 결과에 그 경향이 반영되도록 조정
- 대표 댓글 예시를 긍정/부정 각각 별도로 표시
- API Key를 코드에서 제거하고 `.env` 기반으로 전환
- YouTube/A15T API를 로컬 서버 프록시로 호출하도록 변경

## 보안 관련 참고

- 실제 API Key는 `.env`에만 저장하고 Git에는 올리지 않습니다.
- 프론트엔드가 YouTube를 직접 호출하지 않고 로컬 서버 프록시를 통해 호출합니다.
- A15T API Key도 브라우저로 전달하지 않고 서버에서만 사용합니다.

## 주의 사항

- Python 3.x가 설치되어 있어야 합니다.
- `.env`에 `YOUTUBE_API_KEY`와 `A15T_API_KEY`가 필요합니다.
- 댓글이 많거나 외부 API 응답이 느리면 분석 시간이 길어질 수 있습니다.
