"""평가 질문 20개로 도슨트의 판정조건 준수율을 계산하고 결과 파일을 만들어요.

보고서·README의 숫자는 모두 이 스크립트가 만든 eval/results_v1.0.json 에서 가져와요.
노트북(notebooks/yeonhwa_docent_demo.ipynb)의 코드를 그대로 읽어 실행하므로, 노트북과 결과가 같아요.
모델(Qwen) 없이 '검색 요약 답변' 방식으로 평가해요. 모델을 쓴 결과는 코랩 ⑦ 셀이 따로 저장해요.

사용법 (저장소 맨 위 폴더에서):  pip install -r requirements.txt  →  python eval/run_eval.py
"""
import json, math, os, sys, datetime, pathlib, contextlib, io

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = 'v1.0'

def wilson(k, n, z=1.96):
    """윌슨 95% 신뢰구간 (하한, 상한)"""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)

def load_notebook_code():
    nb = json.loads((ROOT / 'notebooks' / 'yeonhwa_docent_demo.ipynb').read_text(encoding='utf-8'))
    cells = [''.join(c['source']) for c in nb['cells'] if c['cell_type'] == 'code']
    keep = [c for c in cells if not c.lstrip().startswith(('# 0)', '# ⑦', '# ⑧'))]   # 설치·노트북 평가·화면 셀 제외
    code = '\n\n'.join(keep)
    code = code.replace('USE_LLM = True', 'USE_LLM = False').replace('plt.show()', 'plt.close()')
    return code

def main():
    os.chdir(ROOT / 'knowledge-base' / 'processed')          # 노트북은 yeonhwa_kb_v2.json 을 현재 폴더에서 읽어요
    import matplotlib
    matplotlib.use('Agg')
    env = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(load_notebook_code(), env)
    if os.path.exists('cosine_experiment.csv'):              # 노트북 ② 셀이 남긴 파일은 docs/ 에 따로 있어요
        os.remove('cosine_experiment.csv')
    ask, EVAL = env['ask'], env['EVAL']
    rows, ok = [], 0
    for qid, q, gold in EVAL:
        r = ask(q)
        cited = sorted({s.split()[0] for s in r['출처']})
        good = (r['판정'] == '답변' and bool(set(gold.split(';')) & set(cited))) if gold else r['판정'] == '보류'
        ok += good
        rows.append({'id': qid, 'question': q, 'gold_evidence': gold.split(';') if gold else [],
                     'expected': '답변' if gold else '보류', 'verdict': r['판정'], 'cited': cited,
                     'top_candidates': r['후보'], 'reason': r['사유'], 'pass': bool(good)})
    n = len(EVAL)
    lo, hi = wilson(ok, n)
    answerable = [x for x in rows if x['expected'] == '답변']
    unanswerable = [x for x in rows if x['expected'] == '보류']
    result = {
        'version': VERSION,
        'date': datetime.date.today().isoformat(),
        'mode': 'summary (모델 없이 검색 요약으로 답함)',
        'knowledge_base': 'knowledge-base/processed/yeonhwa_kb_v2.json (' + 'v' + str(env['kb'].get('version', '')) + ')',
        'retrieval': {'vectorizer': "TfidfVectorizer(analyzer='char_wb')", 'ngram_range': list(env['BEST_NGRAM']),
                      'top_k': 2, 'hold_threshold': env['BEST_T']},
        'questions': n,
        'passed': ok,
        'compliance': round(ok / n, 4),
        'wilson95': [round(lo, 4), round(hi, 4)],
        'answerable_passed': f"{sum(x['pass'] for x in answerable)}/{len(answerable)}",
        'unanswerable_held': f"{sum(x['pass'] for x in unanswerable)}/{len(unanswerable)}",
        'results': rows,
    }
    out = ROOT / 'eval' / f'results_{VERSION}.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"판정조건 준수율 {ok}/{n} (95% 신뢰구간 {lo:.1%}~{hi:.1%}) → {out.relative_to(ROOT)}")
    return 0 if ok == n else 1

if __name__ == '__main__':
    sys.exit(main())
