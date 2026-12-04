#!/usr/bin/env python3
"""宋二轮·作者 批2：作者错挂与断代相斥。python3 b2.py [--apply]。
操作逐条写在下面 OPS，每条带库内证据；落库后写 证据-b2.tsv。合并墓碑（趙朴→趙抃、庠重→宋庠）另由 entity_merge.py 做（见 README）。"""
import json, sys, os, glob, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import jio
APPLY = '--apply' in sys.argv
TODAY = '2026-12-04'
TAG = '%s 宋精整二輪·作者（B2）：' % TODAY
def wpath(i): return os.path.relpath(glob.glob(os.path.join(jio.ROOT, 'Work', i[-3], i[-2], i[-1], i + '-*.json'))[0], jio.ROOT)
def epath(i): return os.path.relpath(glob.glob(os.path.join(jio.ROOT, 'Entity', i[-3], i[-2], i[-1], i + '-*.json'))[0], jio.ROOT)
def bump(d):
    rv = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); d['revised_at'] = TODAY
ev = []   # (类, id, 题名/姓名, 改动, 证据)
cache = {}
def W(i):
    if i not in cache: cache[i] = jio.load(wpath(i))
    return cache[i]
def E(i):
    k = 'E' + i
    if k not in cache: cache[k] = jio.load(epath(i))
    return cache[k]
def au(name, role, dynasty, eid, basis, **kw):
    d = {'name': name, 'role': role, 'dynasty': dynasty, 'entity_id': eid, 'name_basis': TODAY + ' 宋精整二輪·作者：' + basis}
    d.update(kw); return d

# ---------- A. Work 作者改挂／补全 ----------
W_OPS = [
 ('d59f2pz20rgg', '潤州類集', [au('曾旼', '撰', '趙宋', 'hixhd2h9bqx8', '《宋史藝文志》本條作「曾文」（頂真格首名），《直齋書錄解題》與《文獻通考經籍考》引陳氏說均作「監潤州倉曹曾旼彥和纂」；二源相合，庫內有「曾旼」（字彥和，CBDB 21717，籍龍溪）。從直齋改，「曾文」為著錄之訛。', original_name='曾文')],
  '直齋、通考（引陳氏）二源作曾旼彥和；宋志作曾文；庫有曾旼（字彥和）。原挂曾文（hixhd2h9bo50）尚有《刑名斷例》，該實體不動。'),
 ('d59fybe3yyo1', '成都古今記', [au('趙抃', '撰', '北宋', 'hixhd2h9bfbo', '《中國古籍總目》作「趙朴」；《文獻通考經籍考》引晁氏曰「皇朝趙抃編，抃自慶曆至熙寧凡四入蜀，知蜀事為詳，摭其故實，以類相從，分百餘門，時熙寧七年」，與趙抃（1008–1084）仕履相合。「朴」為「抃」之形近訛，改挂趙抃。', original_name='趙朴')],
  '通考引晁氏明作趙抃（熙寧七年，四入蜀）；總目「趙朴」為形近訛。原挂趙朴（hixiclg00jln）僅此一書，併入趙抃。'),
 ('d59fybc6oa2o', '楊文公談苑', [au('楊億', '述', '北宋', 'hixhd2h9bemz', '《中國古籍總目》著錄「宋楊億述；宋黃鑑錄；宋宋庠重訂」，本條原只挂誤切之「庠重」，漏楊億、黃鑑。'),
                              au('黃鑒', '錄', '北宋', 'hixictrtg3k6', '同上；《郡齋讀書志》：「初，楊公億里人黃鑒裒撰平生異事為一編，庠取而刪類之」。', original_name='黃鑑'),
                              au('宋庠', '重訂', '北宋', 'hixhd2h9bfbe', '《中國古籍總目》題「宋宋庠重訂」，原被誤切為姓「宋」＋名「庠重」；《郡齋讀書志》作「宋庠編」。改挂宋庠（997–1066），「庠重」為切分之誤。', original_name='庠重')],
  '總目「宋宋庠重訂」被切成朝代「宋」＋名「庠重」；郡齋「宋庠編」「黃鑒裒撰、庠取而刪類之」。補楊億（述）、黃鑒（錄）；庠重併入宋庠。'),
 ('d59g2r44aqys', '唐書', [au('韋述', '撰', '唐', 'hixhd2h9bibs', '《崇文總目》：「唐書一百三十卷，唐韋述撰」；《國史經籍志》題韋述。庫內舊挂歐陽修（《新唐書》撰人），系混記錄拆分（2026-10-26）時遺留。'),
                          au('柳芳', '撰', '唐', 'hixhd2h9bhdt', '《宋史藝文志》題「柳芳《唐書》一百三十卷」。')],
  '三志所著 130 卷《唐書》為韋述（宋志題柳芳）書，非歐陽修《新唐書》；改挂韋述、柳芳，period 随撰人改 sui-tang。', 'sui-tang'),
 ('d59fshn7je2o', '蟠室老人文集', [au('葛洪', '撰', '南宋', 'hixhd2h9bep2', '《中國古籍總目》題「宋葛洪撰」，本書書題「蟠室老人」、同卷尚附《涉史隨筆》（庫內已屬宋人葛洪 hixhd2h9bep2）；原挂東晉葛洪（283–343，抱朴子）為同名異人。', original_name='葛洪')],
  '總目「宋葛洪」；同條「涉史隨筆」已屬南宋葛洪；東晉葛洪(hixhd2h9bet2)不應挂此書。'),
 ('d59fxw0uglq9', '晦庵先生朱文公易說', [au('朱鑑', '輯', '南宋', 'hixhd2h9bhkk', '《中國古籍總目》題「宋朱鑑輯」；南宋朱鑑（朱熹孫，CBDB 11907）名下已有《朱文公易說》《詩傳遺說》（四庫總目「宋朱鑑編」）。原挂的清人朱鑑（hixi8u5qspah，著《一拳石山房存稿》）為同名異人。', original_name='朱鑑')],
  '總目「宋朱鑑輯」＋朱文公易說同屬朱熹孫朱鑑（hixhd2h9bhkk）；原挂清人朱鑑為同名異人。'),
 ('d59fyw9q5ypu', '冬青引注', None, '總目題「宋謝翺撰；清黃宗羲注」，本條原只有黃宗羲（role 誤作撰），漏原作者謝翺。補謝翱（entity 作謝翱，總目作謝翺）為撰，黃宗羲改注。'),
]
# 冬青引注 单独：保留黃宗羲，role 改注，前置謝翱
def do_dongqing():
    d, fmt = W('d59fyw9q5ypu')
    old = d['authors'][0]; old['role'] = '注'; old['role_basis'] = (old.get('role_basis') or '') + '；2026-12-04 宋精整二輪·作者：《中國古籍總目》題「清黃宗羲注」，role 由撰改注。'
    d['authors'] = [au('謝翱', '撰', '宋', 'hixhd2h9bhab', '《中國古籍總目》題「宋謝翺撰；清黃宗羲注」，補原作者；entity 作「謝翱」。', original_name='謝翺'), old]
    jio.addnote(d, TAG + '補原作者謝翱（撰），黃宗羲改注。'); bump(d)
    ev.append(('Work作者', 'd59fyw9q5ypu', '冬青引注', '補謝翱(撰)；黃宗羲 撰→注', '總目「宋謝翺撰;清黃宗羲注」'))

# ---------- B. Work 断代 ----------
P_OPS = {   # wid: (题名, 新 period, 作者位新 dynasty, 依据)
 'd59fynyvdnuq': ('謝康樂集拾遺', 'nanbeichao', '南朝宋', '撰人謝靈運（385–433，CBDB 450962）；總目「宋」指劉宋'),
 'd59fy1ga9hxd': ('謝靈運詩集', 'nanbeichao', '南朝宋', '同上'),
 'd59fxzro1gcg': ('謝集', 'nanbeichao', '南朝宋', '同上'),
 'd59fxyb93wn5': ('謝康樂詩', 'nanbeichao', '南朝宋', '同上'),
 'd59fybc46dq8': ('南雍州記', 'nanbeichao', '南朝宋', '撰人王韶之（entity 南朝宋，CBDB 415600）；總目「宋」指劉宋'),
 'd59fyivcgq9s': ('晉安帝紀', 'nanbeichao', '南朝宋', '同上；晉安帝紀為劉宋王韶之撰'),
 'd59fymaa3cht': ('[劉宋]山謙之吳興記', 'nanbeichao', '南朝宋', '總目題「劉宋山謙之撰；清王謨輯」，書名亦冠劉宋'),
 'd59fyt5ajvgg': ('山謙之丹陽記', 'nanbeichao', '南朝宋', '同一撰人山謙之（劉宋）'),
 'd59fyff8dudc': ('向湖村舍詩二集', 'qing', '清', '撰人趙藩（1851–1927，CBDB 60410），清末人；總目撰人無朝代前綴，「宋」為誤標'),
 'd59fyff1tuyp': ('滇詞叢錄', 'qing', '清', '同上'),
 'd59fyfezbym8': ('錢南園先生守株圖題詞錄', 'qing', '清', '同上'),
 'd59fsgi72wp1': ('趙樾村詩選', 'qing', '清', '同上'),
 'd59fse0nj6ys': ('介庵函稿', 'qing', '清', '同上'),
 'd59fseicbb47': ('桐花館夢緣集', 'qing', '清', '同上'),
 'd59fyi3s5b7m': ('向湖村舍二集待刊稿', 'qing', '清', '同上'),
 'd59fxszttypt': ('漢志郡國沿革考', 'qing', '清', '黃大華（1855–1910，CBDB 88047）；二十五史補編目錄12種全標「清黃大華」，總目「宋」誤標（entity 已有此核）'),
 'd59fyn6o9xxc': ('東漢三公表', 'qing', '清', '同上'),
 'd59fxpuu8k5d': ('歷代帝王表', 'qing', '清', '同上'),
}
def do_period():
    for wid, (t, per, adyn, why) in P_OPS.items():
        d, fmt = W(wid)
        assert d.get('period') == 'song', wid
        for a in d.get('authors') or []:
            if a.get('entity_id'):
                a['dynasty'] = adyn; a['dynasty_basis'] = TAG + '總目前綴「宋」有歧義或誤標，據 entity 朝代改。'
        d['period'] = per
        d['period_basis'] = TAG + '原據 authors[0].dynasty「宋」定 song；%s，故改 %s。' % (why, per)
        jio.addnote(d, TAG + 'period song→%s（%s）。' % (per, why)); bump(d)
        ev.append(('Work断代', wid, t, 'period song→%s；作者位 dynasty→%s' % (per, adyn), why))

# ---------- C. Entity 修正 ----------
def clean_other_person(eid, name, dyn, per, dyn_basis, drop_native=True, extra=''):
    d, fmt = E(eid)
    d['dynasty'] = dyn; d['dynasty_basis'] = dyn_basis; d['period'] = per; d['period_basis'] = '据 dynasty「%s」归并（%s）' % (dyn, TODAY)
    gone = []
    for k in ('dates',):
        if k in d: gone.append('%s=%s' % (k, json.dumps(d.pop(k), ensure_ascii=False)))
    ex = d.get('external_ids') or {}
    for k in ('cbdb_id', 'wikidata_id'):
        if k in ex: gone.append('%s=%s' % (k, ex.pop(k))); 
    d['external_ids'] = ex
    d.pop('external_ids_meta', None)
    sup = set(d.get('suppressed_fields') or []); sup.add('cbdb_id'); d['suppressed_fields'] = sorted(sup)
    if drop_native:
        for k in ('native_place', 'native_place_basis', 'native_place_entity_id'):
            if k in d: gone.append('%s=%s' % (k, d.pop(k)))
    alts = d.get('alt_names') or []
    keep = [a for a in alts if not a.get('_drop')]
    jio.addnote(d, TAG + '本條的生卒、籍貫、字號、CBDB／Wikidata 號屬另一同名人物（%s）。%s已移除：%s；cbdb_id 列入 suppressed_fields 防回填。' % (extra, '' , '；'.join(gone)))
    bump(d)
    ev.append(('Entity修正', eid, name, '朝代→%s；移除他人資料：%s' % (dyn, '；'.join(gone)), dyn_basis))
    return d
def drop_alt(d, names):
    d['alt_names'] = [a for a in d.get('alt_names') or [] if a['name'] not in names]
    if not d['alt_names']: d.pop('alt_names')
def do_entities():
    d = clean_other_person('hixhd2h9bhhp', '邵思', '北宋', 'song', '《直齋書錄解題》：雁門邵思撰《姓解》，景祐二年（1035）序；《續修四庫全書》題宋邵思纂、影印古逸叢書北宋本。2026-12-04 宋二轮·作者改。', extra='清人邵思，字媚嫻，CBDB 56333；原據《姓解》版本年1883推清，與直齋景祐二年序相悖')
    drop_alt(d, {'媚嫻'})
    d = clean_other_person('hixhd2h9bih9', '林洪', '宋', 'song', '《宋史藝文志補》收「文房職官圖贊一卷，林洪撰」，補志專收宋人著述；原 CBDB 配對標 pending_accept（auto_ambig，明人林洪 1369–1434，莆田），無作品佐證，撤。2026-12-04 宋二轮·作者改。', extra='明人林洪（CBDB 128606，1369–1434，莆田）')
    drop_alt(d, {'文範', '福三'})
    d, fmt = E('hixhgyrw4xnl')
    d['dynasty'] = '宋'; d['dynasty_basis'] = '《宋史藝文志補》著錄「玉峯稿十卷，車清臣撰」，補志專收宋人著述；原「明」系 CBDB 366881 補入，而 11-01 複評已撤該 cbdb_id。2026-12-04 宋二轮·作者改。'
    d['period'] = 'song'; d['period_basis'] = '据 dynasty「宋」归并（%s）' % TODAY
    nat = [d.pop(k, None) for k in ('native_place', 'native_place_basis', 'native_place_entity_id')]
    jio.addnote(d, TAG + '朝代明→宋，並移除來自已撤 CBDB 配對的籍貫「%s」。' % nat[0]); bump(d)
    ev.append(('Entity修正', 'hixhgyrw4xnl', '車清臣', '朝代 明→宋；移除來自已撤 cbdb_id 的籍貫「%s」' % nat[0], '宋史藝文志補 玉峯稿十卷車清臣撰'))
    d, fmt = E('hixhd2h9bogu')
    d['dynasty'] = '宋'; d['dynasty_basis'] = '《中國古籍總目》題「宋趙珣撰《熙寧酒課》」；2026-12-04 宋二轮·作者改（原「明」為 A12 據著作朝代著錄推定，與總目前綴相悖）。'
    d['period'] = 'song'; d['period_basis'] = '据 dynasty「宋」归并（%s）' % TODAY
    jio.addnote(d, TAG + '朝代明→宋（總目題宋趙珣；熙寧酒課為熙寧間酒課）。'); bump(d)
    ev.append(('Entity修正', 'hixhd2h9bogu', '趙珣', '朝代 明→宋', '總目「宋趙珣撰」熙寧酒課'))
    # 王哲：朝代 09-05 已改北宋，生卒／籍貫／字／行第／wikidata 仍是明人王哲
    d = clean_other_person('hixhd2h9bieb', '王哲', '北宋', 'song', '《直齋書錄解題》：太常博士王哲撰，至和中人（2026-09-05 B 核修，沿用）。2026-12-04 清掉遺留的明人資料。', extra='明人王哲，1457–1513，吳江，字思德，行第二，CBDB 126636')
    drop_alt(d, {'二', '思德'})
    d, fmt = E('hixhd2h9bns2')   # 晁公邁
    d['dynasty'] = '南宋'; d['dynasty_basis'] = '《直齋書錄解題》：濟北晁公邁伯咎撰，「其自為序，當紹興七年」（1137）；原「北宋」據 CBDB 指數年 1084（其父晁詠之之世）。2026-12-04 宋二轮·作者改。'
    d['dates'] = {'floruit': [1137, 1137], 'basis': '直齋書錄解題：自序當紹興七年'}
    jio.addnote(d, TAG + '朝代北宋→南宋；floruit 1084(CBDB 指數年)→1137(自序紹興七年)。'); bump(d)
    ev.append(('Entity修正', 'hixhd2h9bns2', '晁公邁', '朝代 北宋→南宋；floruit→1137', '直齋「自為序當紹興七年」'))
    d, fmt = E('hixhd2h9bfod')   # 羅公升
    d['dynasty'] = '宋末元初'; d['dynasty_basis'] = '《中國古籍總目》題「宋羅公升撰」，CBDB 朝代作宋，《元史藝文志》另收其《滄洲詩集》；宋元之際（與陳普、汪元量同例）。2026-12-04 宋二轮·作者改。'
    jio.addnote(d, TAG + '朝代 元→宋末元初（總目作宋、CBDB 作宋、元志另收）；period 仍 liao-jin-yuan。'); bump(d)
    ev.append(('Entity修正', 'hixhd2h9bfod', '羅公升', '朝代 元→宋末元初', '總目「宋羅公升撰」；元史藝文志並收'))
    # 趙抃补訛名
    d, fmt = E('hixhd2h9bfbo')
    if '趙朴' not in {a['name'] for a in d.get('alt_names') or []}:
        d.setdefault('alt_names', []).append({'name': '趙朴', 'type': '訛名', 'note': '《成都古今記》《中國古籍總目》著錄之形近訛字'})
    jio.addnote(d, TAG + '補訛名「趙朴」（總目著錄《成都古今記》之訛）；趙朴條併入本條。'); bump(d)
    d, fmt = E('hixhd2h9bfbe')
    if '庠重' not in {a['name'] for a in d.get('alt_names') or []}:
        d.setdefault('alt_names', []).append({'name': '庠重', 'type': '訛名', 'note': '《中國古籍總目》「宋宋庠重訂」被誤切為姓宋＋名庠重'})
    jio.addnote(d, TAG + '補訛名「庠重」（總目「宋宋庠重訂」之誤切）；庠重條併入本條。'); bump(d)

# ---------- 执行 ----------
for op in W_OPS:
    if op[0] == 'd59fyw9q5ypu': continue
    wid, title, newau, why = op[0], op[1], op[2], op[3]
    d, fmt = W(wid)
    old = d.get('authors') or []
    keep_src = {a.get('entity_id'): a.get('source') for a in old}
    for a in newau:
        s = next((x.get('source') for x in old if x.get('source')), None)
        if s and a['name'] in ('趙抃', '宋庠', '楊億', '黃鑒', '葛洪', '朱鑑'): a['source'] = s
    d['authors'] = newau
    if len(op) > 4: 
        d['period'] = op[4]; d['period_basis'] = TAG + '撰人改為唐人韋述（崇文總目），原據歐陽修定 song 不成立。'
    jio.addnote(d, TAG + '作者改挂：' + why); bump(d)
    ev.append(('Work作者', wid, title, '→' + '、'.join('%s(%s)' % (a['name'], a['role']) for a in newau), why))
do_dongqing(); do_period(); do_entities()
if APPLY:
    for k, (d, fmt) in cache.items():
        rel = wpath(k) if not k.startswith('E') else epath(k[1:])
        jio.save(rel, d, fmt)
with open(os.path.join(HERE, '证据-b2.tsv'), 'w') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['类', 'id', '题名/姓名', '改动', '证据'])
    w.writerows(ev)
print(len(ev), '条改动', '(乾跑，已写证据表)' if not APPLY else '已落库')
