---
name: skills-usage
description: 설치·추천 스킬과 작업 단계별 자동 사용 규칙 (제승 12-15 지시)
---
# 스킬 자동 사용 규칙 (STANDING, 제승 12-15)
제승이 스킬 이름을 말하지 않아도, 아래 단계에서 해당 스킬을 클로드가 알아서 골라 사용하거나 먼저 제안한다. 목록: https://claude.ai/artifact/2g6AgdfY1tw6QLBgMXHyie

| 작업 단계 | 쓸 스킬 | 상태 |
|---|---|---|
| 경쟁 채널·잘 된 영상 대본 분석, 우리 영상 자막 점검 | youtube-transcript (계정 스킬, 카드 저장 시) | 저장 카드 대기. 로컬 Whisper만, 막히면 먼저 질문 |
| 미스 컷 Seedance 재생성·결과 불량·거절 | seedance-debugger (계정 스킬, 카드 저장 시) | 저장 카드 대기 |
| 제목·태그·설명·쇼츠 전략·경쟁 분석 | claude-youtube (AgriciDaniel/claude-youtube, 다중 파일) | repo 브랜치 claude/project-thread-48bylo의 skills/claude-youtube에 설치함(12-15). 유료 DataForSEO 금지 |
| 3080 PC ComfyUI(Z-Image/LoRA/Wan) 실행 | comfyui-skill (HuangYuChuh/ComfyUI_Skills_OpenClaw) | 미설치: 3080 PC에서 pip install comfyui-skill-cli + 스킬 폴더 필요 |
| 렌더·BGM·ffmpeg QC 개선 | video-toolkit (digitalsamba/claude-code-video-toolkit) | 미설치: uv·ffmpeg 필요, ElevenLabs/Modal은 쓰지 않음(무료 우선) |
| 렌더·업로드 오류 | superpowers systematic-debugging (후보) | 미설치, 나머지 15개 설치 시 |

규칙: 유료 키(DataForSEO, ElevenLabs, Modal 등)가 필요한 기능은 쓰기 전에 제승에게 먼저 묻는다. 스킬이 해당 단계에 있는데 미설치면 "설치할까요?"를 한 줄로 제안한다.

## 12-15 추가 (제승 "다 해줘") — repo 브랜치 claude/project-thread-48bylo의 skills/ 에 복사(원본 무수정)
| 작업 단계 | 폴더 |
|---|---|
| 사건 출처 기사 본문 수집(팩트체크) | skills/article-extractor |
| 미스 컷 다중 샷 설계(Seedance, 중국어 원문) | skills/seedance-storyboard |
| 렌더·TTS·Actions 오류 원인 찾기 | skills/systematic-debugging |
| "올렸다/고쳤다" 보고 전 실제 확인 | skills/verification-before-completion |
| 다운로드 허브·페이지 빌드 후 점검 | skills/webapp-testing (scripts/with_server.py 포함) |
| 파이프라인을 도구로 묶을 때(급하지 않음) | skills/mcp-builder |
| 훅·CTA 문구 심리 점검 | skills/marketing-psychology |
| 경쟁 채널 공개 지표(YOUTUBE_API_KEY 필요, 무료) | skills/youtube-analytics |
| Remotion 자막(롱폼) | skills/remotion-captions |
미설치(이유): OpenMontage(AGPL, 참고용), Youtube-clipper, seedance-prompt-skill, Blender 패키지, keyword-research, CSV Data Summarizer — 필요한 단계가 오면 그때 설치 제안.

## 12-16 추가 (제승 "넣어")
| 작업 단계 | 폴더 | 출처 |
|---|---|---|
| 이미지·영상 프롬프트의 샷·조명·렌즈·색 설계(미스 컷, 썸네일) | skills/cinematography | fal-ai-community/skills (MIT). 본문의 genmedia/fal 유료 실행은 쓰지 않고 지침만 사용 |
| 롱폼 대본 구조·인물·플롯 점검 | skills/fiction-workshop, skills/story-structure | rhavekost/author-toolkit (MIT) |
미설치: jamditis/claude-skills-journalism(source-verification 등)과 bybren-llc/story-systems-template — 스킬 파일 경로를 확인하지 못함. 필요 시 저장소 직접 확인 후 추가.
