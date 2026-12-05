"""지식베이스(json)가 바뀌면 이 스크립트로 index.html 을 다시 만들어요.
사용법: python app/web/build.py   (저장소 맨 위 폴더에서 실행)"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
src = root / 'app' / 'web' / 'src'
kb = json.loads((root / 'knowledge-base' / 'processed' / 'yeonhwa_kb_v2.json').read_text(encoding='utf-8'))
keep = {'sources': ('id', 'title', 'grade', 'db'), 'evidence': ('id', 'source_id', 'para', 'ko'),
        'chunks': ('id', 'event', 'summary', 'keywords', 'evidence_ids'), 'story_chunks': ('id', 'event', 'text', 'evidence_ids')}
small = {k: [{f: x[f] for f in fields} for x in kb[k]] for k, fields in keep.items()}
kb_js = 'const KB=' + json.dumps(small, ensure_ascii=False) + ';\n'
html = ''.join([(src / 'head.html').read_text(encoding='utf-8'), kb_js,
                (src / 'engine.js').read_text(encoding='utf-8'), (src / 'tail.html').read_text(encoding='utf-8')])
(root / 'app' / 'web' / 'index.html').write_text(html, encoding='utf-8')
print('app/web/index.html 을 만들었어요')
