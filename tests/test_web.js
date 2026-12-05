// 웹 버전(app/web/index.html)의 검색·판정이 평가 질문 20개를 맞히는지 확인해요.
// 사용법: node tests/test_web.js   (저장소 맨 위 폴더에서 실행)
const fs = require('fs');
const html = fs.readFileSync('app/web/index.html', 'utf8');
const code = html.split('<script>')[1].split('const esc=')[0].replace(/^\s*\{/, '');
const rows = fs.readFileSync('tests/yeonhwa_eval_v2.csv', 'utf8').replace(/^﻿/, '').split('\n').slice(1).filter(Boolean);
const run = new Function('rows', code + `
  let ok = 0;
  for (const r of rows) {
    const [id, , q, gold] = r.split(',');
    const a = ask(q);
    const good = gold ? (a.verdict === '답변' && gold.split(';').some(g => a.ev.includes(g))) : a.verdict === '보류';
    ok += good; console.log(id, good ? '통과' : '실패', a.verdict, a.why);
  }
  return ok;`);
const ok = run(rows);
console.log(`판정조건 준수율: ${ok}/${rows.length}`);
process.exit(ok === rows.length ? 0 : 1);
