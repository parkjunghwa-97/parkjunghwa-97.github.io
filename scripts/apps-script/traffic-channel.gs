// Apps Script(대한청소만세_홈페이지접수_API / Code.gs) 반영용 코드 조각 (2026-12-25)
// 배포는 대표 승인 후. 이 파일은 검수용으로 저장소에 두며 배포되는 사이트에는 포함되지 않는다(scripts/ 는 stage.py 가 복사하지 않음).

// 1) saveReception_ 안, source 읽는 줄 다음에 추가
var TRAFFIC_CHANNELS = ['네이버', '인스타그램', '당근', '카카오', '구글', '유튜브', '페이스북', '스레드', '틱톡'];
var trafficChannelRaw = String(pick_(data, ['trafficChannel']) || '').trim();
var trafficChannel = TRAFFIC_CHANNELS.indexOf(trafficChannelRaw) !== -1 ? trafficChannelRaw : '';

// 2) row 배열 끝에 trafficChannel 추가 (15개 → 16개, P열)
//   지금:  [receptionId, now, '신규접수', customerName, phone, service,
//           address, desiredDate, message, photoMethod, source, '', '', '',
//           submissionKey]
//   바꿈:  [receptionId, now, '신규접수', customerName, phone, service,
//           address, desiredDate, message, photoMethod, source, '', '', '',
//           submissionKey, trafficChannel]
//   setValues 줄은 그대로 둔다(getRange(nextRow, 1, 1, row.length)).

// 3) 시트 헤더 4행 P4 에 '유입채널' 입력 (한 번)

// 4) (선택) 알림 메일 본문에 한 줄:
//   '유입채널: ' + (r.trafficChannel || '')
//   (sendAlertEmail_ 호출부 객체에도 trafficChannel 을 넘긴다.)

// 5) 서버 단위 확인용 함수(편집기에서 실행, 배포 불필요)
function testTrafficChannelWhitelist_() {
  var ok = TRAFFIC_CHANNELS.indexOf('네이버') !== -1;
  var bad = TRAFFIC_CHANNELS.indexOf('notnaver') === -1;
  var injected = TRAFFIC_CHANNELS.indexOf('=IMPORTXML("http://x")') === -1;
  Logger.log('TRAFFICCHECK ok=' + ok + ' bad=' + bad + ' injected=' + injected);
}
