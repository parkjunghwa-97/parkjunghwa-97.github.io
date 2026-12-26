# 기프트클린 GA4 통계 전용 — 검수 초안 (2026-12-26)
**운영 미반영. 승인 전 main 병합/배포 금지.** 이 폴더는 기존 scripts/stage.py의 공개 대상에 포함되지 않는다. 실제 GA4 측정 ID, Google 태그, Google Ads, API 토큰, 실접수 및 실제 외부 전송 없음.

## 목적
- 현재 Cloudflare Web Analytics(54개 검수 페이지)와 자체 합계 통계를 그대로 유지한다. GA4는 독립 통계 도구다.
- 일반 공개 페이지의 방문과 전화/카카오 클릭, 실제 견적 접수 성공(서버 응답 OK·접수번호 존재·duplicate===false)만 측정한다. 클릭과 실제 통화/계약은 구별한다.
- 민감 현장 경로·계산기 내부 iframe·입력 필드 화면의 페이지뷰는 제외한다. 원본 주소, 쿼리·해시, 검색어 원문, 전화/카카오 링크 원문, 견적 내용, 사진, 성함·연락처·접수번호를 GA4 이벤트에 싣지 않는다.
- Consent Mode: 광고 storage/user_data/personalization 기본 denied, Google 신호·광고 개인 최적화 OFF, Google Ads 연결 없음. 선택 통계에 명시적으로 허용한 경우에만 analytics_storage를 granted 처리하는 보수적 설계. 거부·철회 시 태그 중지, GPC/DNT 존중. 쿠키 선택 및 국외 처리의 실제 법적 근거 검토 선행.
- GA4 SDK 자동 데이터(페이지 URL, referrer, 폼, 클릭, 쿠키, 자동 이벤트) 및 실제 전송 항목 검사는 별도. GA4 관리자에서 enhanced measurement(자동 폼·스크롤·링크·검색·페이지뷰), user-provided data, user ID, Google signals/Ads personalization를 모두 검토/비활성화. 광고 식별자와 정보가 들어간 URL 자체는 보내지 않는 설계. 허용되지 않는 페이지/래퍼에서 실제 Google SDK를 로드하지 않음. 실제 태그를 넣기 전 개인정보처리방침 개정 및 법적 국외 이전 요건 검토, 사용자 승인 필요. 제한 때문에 목표 이벤트를 안전하게 구현하지 못하면 GA4 이벤트 수집 보류, 기존 합계만 유지.
- Google Search Console 생성형 AI 성과 보고서로 AI Overview/AI Mode 노출·클릭 확인. GA4에 Search Console 속성 연결하면 공식 AI 보고서 이용 가능(계정별 기능 확인). 추가 AI 서비스에서 유입된 방문은 허용된 도메인만 채널명으로 분류. AI Assistants 채널 그룹을 Referral보다 위에 배치, GA4에서 제한된 source dimension이 실제 어떻게 인식되는지 검증. 분류되지 않은 것은 unknown. 유입 자체로 AI 언급이나 추천을 보장하지 않는다.

## 사용자에게 보여줄 방침 초안(운영 반영 금지)
선택적 방문 통계 — 홈페이지 이용 현황과 상담 안내 개선을 위해, 이용자가 허용하신 경우 Google Analytics 4(GA4)를 이용합니다. 공개 페이지의 방문 및 상담 버튼 클릭·견적 접수 성공 여부를 통계로 집계할 수 있습니다. 견적 입력 내용, 성함·연락처, 접수번호나 사진은 통계에 포함하지 않습니다. 광고 추적과 맞춤 광고 기능은 사용하지 않습니다. 통계 이용은 선택 사항이며, 통계를 거부하거나 철회해도 서비스 상담 및 홈페이지 이용에 불이익이 없습니다. [통계 설정]에서 허용 여부를 언제든지 변경하실 수 있습니다.
※ 이 문구는 승인 전 방향 제시용. 실제 설치 전 쿠키/기술정보, 구글 측 수탁 및 국외 처리 관련 구체 항목·보관 기간·거부 절차 등 실측과 법률 검토에 맞춰 완성한다. 현행 Cloudflare 및 별도 합계 문구는 그대로 유지한다.

## 현재 결과
- ga4-review.js: 실제 전송하지 않는 이벤트 생성 모듈, 제한된 경로·채널·이벤트 검사.
- test.cjs: Node.js로 24/24 통과. 실제 브라우저 SDK, GA4 실시간 보고서, 관리자 설정, 실제 개인정보 보호 상태는 미검증.
- 기존 index.html, js/script.js, scripts/stage.py, metrics-pages.json, privacy.html, Apps Script를 수정하지 않았다. 견적폼 제출 테스트도 실시하지 않았다.

## 다음 단계(운영 전 필수)
1. 사용 중인 GA4 속성의 소유 및 측정 ID 확인. 새 속성/실제 SDK/실제 수집은 대표님 검수 범위에 따라 진행.
2. 관리자와 서버/브라우저 테스트용 별도 환경에 동의 설정 및 가드 구현 후 실측. 동의 전에는 GA4 전송/쿠키 0, 거부 후에도 차단 확인. 실데이터나 실제 고객 접수 금지. 테스트용 계측과 실제 데이터 격리.
3. 검수된 통계 전용 개인정보처리방침 완성, 25/26일 시행일 불일치 검토(이번 운영 방침 미수정).
4. 별도 운영 승인. 광고 도입은 나중에 별도; Google 민감 관심분야의 사별 관련 서비스 정책 검토 및 필요시 공식 상담 후. 광고에 민감한 현장 방문자 세그먼트 사용 금지.
5. Cloudflare 54개·스토리지·기존 합계 및 폼·버튼·가격·사이트맵 유지 검증, GA4 내부 테스트 필터 설정. AI 테스트 트래픽과 실제 고객을 구분해 주간 보고에 표시.

공식 자료:
- https://developers.google.com/tag-platform/security/concepts/consent-mode
- https://support.google.com/analytics/answer/13544947
- https://support.google.com/webmasters/answer/16984139
- https://support.google.com/analytics/answer/19061024
- https://support.google.com/analytics/answer/13051316
- https://support.google.com/adspolicy/answer/16700849?hl=en
