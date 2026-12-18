#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三國志：据知乎周旭列表把在线影像／书目链接挂到对应版本 Book.resources。用法：links.py [--apply]
目标写 Book id（并条后的留存条）或 'ED:<edition>'（本批新建 Book，按 edition 精确匹配）。只挂列表里写明了版本的链接；已有同 URL 不重复。"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BI = os.path.abspath(os.path.join(HERE, '../../..'))
APPLY = '--apply' in sys.argv; TODAY = '2026-12-18'
NLC = ('nlc', '中華古籍資源庫（國家圖書館）', 'http://read.nlc.cn/allSearch/searchDetail?searchType=10024&showType=1&indexName=data_892&fid=%s', 'image')
def nlc(fid, lab): return ('nlc', '國圖藏本：' + lab, '中華古籍資源庫（國家圖書館）', 'http://read.nlc.cn/allSearch/searchDetail?searchType=10024&showType=1&indexName=data_892&fid=' + fid, 'image')
def nlcg(i, lab): return ('nlc-guji', lab, '中華古籍智慧化服務平台（國家圖書館 guji.nlc.cn）', 'https://guji.nlc.cn/resource/resourceDetail?id=%s&type=ziyuan' % i, 'image')
def ncl(item, lab): return ('ncl-tw', '臺灣國家圖書館藏本：' + lab, '古籍與特藏文獻資源（臺灣國家圖書館）', 'https://rbook.ncl.edu.tw/NCLSearch/Search/SearchDetail?item=%s&page=&SourceID=1&HasImage=' % item, 'image')
def shl(u, lab): return ('shlib', '上海圖書館藏本書目：' + lab, '上海圖書館古籍書目', 'https://gj.library.sh.cn/org/info/shl?uri=http://data.library.sh.cn/gj/resource/instance/' + u, 'catalog')
def shh(u, lab): return ('shlib', '哈佛燕京圖書館藏本書目（上圖古籍平臺）：' + lab, '上海圖書館古籍書目', 'https://gj.library.sh.cn/org/info/harvard?uri=http://data.library.sh.cn/gj/resource/instance/' + u, 'catalog')
def nai(i, lab): return ('nat-archives-jp', '內閣文庫藏本：' + lab, '國立公文書館デジタルアーカイブ（內閣文庫）', 'https://www.digital.archives.go.jp/file/' + str(i), 'image')
def sdg(path, lab, t=('text', 'image')): return ('shidianguji', lab, '识典古籍', 'https://www.shidianguji.com/zh/book/' + path, list(t))
def shuge(u, lab): return ('shuge', lab, '書格', u, 'image')
def kyu(c, lab): return ('kyujanggak', '首爾大學奎章閣藏本：' + lab, '首爾大學奎章閣韓國學研究院 古典籍', 'https://kyudb.snu.ac.kr/book/view.do?book_cd=' + c, 'image')
def hn(frag, lab): return ('hnlib', '湖南圖書館藏本：' + lab, '湖南圖書館古籍庫', 'https://hnlib.ydzh.net/pancient/index.html#/' + frag, 'image')
T = {
 '995529sbgg': [nlc('412004000353', '目錄卷一至二配清抄本'), nlc('412004000354', '元明遞修'), nlcg('1400419', '吉林省圖書館藏本（元明遞修，經國圖古籍智慧化平臺）'),
                ncl('d37db3ba38bd45bd9271107a98072687fDQxMjg30._zDUlHVaGtQiJ5snyarWMl0vG6AvGt6zah91QMPzQbQ_', '元明遞修')],
 'ED:南宋寧宗建陽刊本': [nlc('412004000356', '存三卷（卷十六至十八）'), shuge('https://www.shuge.org/view/san_guo_zhi/', '書格：三國志（宮內廳書陵部藏本）')],
 '99552dueio': [nlc('412004000355', '清韓應陛跋本')],
 '99552cwow0': [nlc('412004000358', '存五卷（卷十五至十九）'), ncl('239dd55680cd412d91b96519ea460c9dfDQxMjg40.6s8j4ltM07YMqzaVCyTl__La_SiqtTcb8H8Zc_hiP_I_', '大德十年池州路學刻本')],
 '994xrvl4ap': [ncl('5fd750234f1843e59f5c4cec984d88c4fDQxMjg50.QR3lzbtY94D2zC00oFPtq2p89edAlbsLx8HNYHw0NPE_', '吳志卷十九、二十配補明修宋衢州州學刊本'),
                ncl('2deae43044ba44d79c62a0708faf00b0fDQxMjkw0._sap5KTxHfGxTFJQ7EEbzciGmngUAsDh54OBYqiVWjs_', '存吳志二十卷；明嘉靖萬曆間南監修補；黃丕烈舊藏'), hn('swk_detail?type=guji&id=543', '元刻明遞修')],
 '99552byz9c': [nlc('411999024981', '蔣杲校跋並錄，清何焯批校題識'), nlc('411999016500', '汪能肅跋'), nlc('411999012425', '佚名錄清何焯批校'), nlc('411999029646', '佚名錄清何焯批校題識，清韓應陛跋'),
                nlc('411999021146', '清朱邦衡校跋並錄，何焯、惠士奇批校圈點，蔣炯校並題款，秦更年跋'), nlc('CBM0500', ''),
                shl('1e835z8ka83ssdwu', '萬曆二十四年南京國子監刻本'), shl('xuf36b46xrm38xgj', '清錢陸燦批並跋，龐超跋'), shl('djwzkwx5zjcberjd', '清張若靄、劉履芬、吳增僅校，吳炳祥跋'),
                shl('j88kqggslg24tz3s', '清陳樹華錄清何焯、陳景雲批校，清王芑孫跋'), shl('3z6r0th4hyjh680z', '卷三至十四配清刻本；清包安保跋並錄、清何焯評點並題識'),
                ncl('b1ebae37b49f4e9a965209a5f6c58a7cfDg5MzE0MQ2.k7AEe_8aaDf_J6pFX87ACQZ1K_7PzIayzFT_TWogy9U_', '萬曆二十四年南京國子監刻本'),
                ncl('697533f053f141a690c99894e1c197cbfDQxMjkx0.nwAgiHpfHuiEitrzmxfJRlWn6oVvfeKpSyJ8yeHPkXg_', '清錢陸燦批點，過錄陳見復批點')],
 '995529sbgh': [nlcg('1001155', '梅州市劍英圖書館藏本（經國圖古籍智慧化平臺）'), nlc('411999012424', '存二十六卷（卷一至二十六）；清翁同書跋並錄，何焯、姚範、汪全泰、汪全德批校'), kyu('GI41041_00', '陳仁錫評閱本；天啓六年序')],
 '994zdrsbuo': [nai(1068701, '高野山釋迦文院舊藏'), nai(1067703, '昌平坂學問所舊藏'), ncl('d0837bde1c784b9aa21e801d5f268328fDQxMjkz0.QD17COphlcA0akwO34siPKqd_OtlhbryFlQLiwrJ604_', '萬曆二十八年北京國子監刻本')],
 '994zds3ke8': [nlcg('1047717', '湖南圖書館藏本（清何紹基批校，經國圖古籍智慧化平臺）'), hn('cDetail?id=166', '清何紹基批校'), hn('cDetail?id=1900', '清何紹基批校'), hn('swk_detail?type=guji&id=562', '清何紹基批校'),
                nlcg('1016560', '常州圖書館藏本（清吳鋌校、丁紹基校並跋，經國圖古籍智慧化平臺）'), nlc('411999012209', '佚名錄清何焯批校，翁同書校注並跋，龐鍾璐跋'), nlc('411999021463', '佚名錄清何焯批校'),
                nlc('411999023540', '清錢孫保批校並跋'), nlc('412000002876', '清李慈銘校並跋'), nlc('411999003679', '清周星詒校並跋、周紹寅校'), nlc('411999012210', '清翁心存錄、清何焯批校、清翁同龢跋（國圖存二十八卷）'),
                shh('ocwv26fndi7po8im', '哈佛燕京圖書館藏毛氏汲古閣本'), sdg('HY2028', '识典古籍：哈佛燕京圖書館藏汲古閣本（影像）'), nai(1073458, '汲古閣刻本'),
                shuge('https://shuge.hanjihebi.com/%E4%B9%A6%E6%A0%BC%E7%BD%91%E7%AB%99%E8%B5%84%E6%BA%90/%E6%88%8F%E6%9B%B2%E5%B0%8F%E8%AF%B4/%E4%B8%89%E5%9B%BD%E5%BF%971-65.%E9%99%B3%E5%AF%BF%E6%92%B0.%20%E8%A3%B4%E6%9D%BE%E4%B9%8B%E6%B3%A8.%E5%B4%87%E7%A6%8E17%E5%B9%B4%E5%88%8A.pdf', '書格：三國志1-65 崇禎十七年刊')],
 'ED:明崇禎十七年毛氏汲古閣刻費氏養和閣印本': [nlc('411999024501', '章鈺校跋並錄，清何焯、惠周惕批校，朱邦衡題識')],
 '994zdrh3b4': [shl('7oo7al4gftjth6xj', '清龔心釗跋')],
 '99552byz9d': [nlc('411999019955', '明抄本')],
 '988g5vd2ir': [nlcg('1012975', '嘉興市圖書館藏本（清孫爾準校、沈衍純校並跋，經國圖古籍智慧化平臺）'), nlcg('1398968', '哈佛燕京圖書館藏本（經國圖古籍智慧化平臺）'), shh('dzfwf0suyxqbr1fv', '哈佛燕京圖書館藏武英殿本'),
                shuge('https://www.shuge.org/view/dian_ben_san_guo_zhi/', '書格：三國志（武英殿本）'),
                shuge('https://shuge.hanjihebi.com/%E4%B9%A6%E6%A0%BC%E7%BD%91%E7%AB%99%E8%B5%84%E6%BA%90/%E5%8F%B2%E6%96%99%E7%BA%AA%E4%BC%A0/%E4%B8%89%E5%9B%BD%E5%BF%97.%E6%B8%85%E4%B9%BE%E9%9A%86%E6%97%B6%E6%9C%9F%E6%AD%A6%E8%8B%B1%E6%AE%BF%E5%88%8A%E6%9C%AC', '書格：三國志 清乾隆武英殿刊本'),
                sdg('HY2495', '识典古籍：哈佛燕京圖書館藏武英殿本（影像）'), kyu('GC02559_00', '武英殿本')],
 '988g44mdch': [sdg('SK0709', '识典古籍：文淵閣四庫全書本')],
 '99552bci68': [nlc('001095212', '天津圖書館藏本'), nlc('411999000033', '傅增湘校並跋')],
 '994zdsesxs': [shl('e71zko6bnjz99uj5', '屠掄過錄、批校'), shl('6hvpntvp38smr5u8', '清潘志萬題跋'), ('waseda', '早稻田大學圖書館藏本', '早稲田大学図書館 古典籍総合データベース', 'https://www.wul.waseda.ac.jp/kotenseki/html/bunko11/bunko11_d0265/index.html', 'image')],
 '988g28vvgp': [('ndl', 'NDL藏本：清同治十年成都書局殿版摹刻本', '國立國會圖書館デジタルコレクション', 'https://dl.ndl.go.jp/en/pid/2609307', 'image'), ('bsb', '巴伐利亞州立圖書館藏本', 'MDZ 數字館藏（巴伐利亞州立圖書館）', 'https://ostasien.digitale-sammlungen.de/view/bsb11178821', 'image')],
 'ED:清光緒十三年江南書局刻本': [kyu('GG43710_00', '江南書局刻本')],
 'ED:清光緒二十九年五洲同文書局石印本': [sdg('CADAL01027428', '识典古籍：CADAL 藏五洲同文書局石印本')],
 '988g1jlngu': [sdg('LS0004', '识典古籍：百衲本二十四史·三國志')],
 'ED:清抄本': [nlc('411999019954', '存三十二卷；目錄卷一至二配另一清抄本')],
 'ED:民國五年上海商務印書館影印武英殿本': [('nlc', '永青文庫藏本（國圖讀者雲）', '中華古籍資源庫（國家圖書館）', 'http://read.nlc.cn/allSearch/searchDetail?searchType=85&showType=1&indexName=data_016&fid=HWRB201817004', 'image')],
 '994xrvwcu8': [('nlc', '永青文庫藏本（國圖讀者雲）', '中華古籍資源庫（國家圖書館）', 'http://read.nlc.cn/allSearch/searchDetail?searchType=85&showType=1&indexName=data_016&fid=009900823', 'image')],
 '99jv424b28': [('ndl', 'NDL藏本：寬文十年刊本', '國立國會圖書館デジタルコレクション', 'https://dl.ndl.go.jp/en/pid/2610256', 'image'), nai(1073459, '昌平坂學問所舊藏'), nai(1068702, '昌平坂學問所舊藏'), nai(1073457, '昌平坂學問所舊藏'), nai(1075359, '昌平坂學問所舊藏')],
 '99jwfmvfnr': [nai(1068703, '明治十八年刻本')],
 'ED:朝鮮刻本': [nai(3610304, '朝鮮刻本')],
}
byid, byed = {}, {}
for p in (list(glob.iglob(BI + '/Book/*/*/*/*-三國志*.json')) + list(glob.iglob(BI + '/Book/*/*/*/988g1jlngu-*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    if d.get('work_id') != 'd59f282rkphc' or d.get('merged_into'): continue
    byid[d['id']] = p
    if '知乎周旭' in (d.get('ai_note') or ''): byed[d.get('edition')] = p
miss = []; n = 0
for k, items in T.items():
    p = byed.get(k[3:]) if k.startswith('ED:') else byid.get(k)
    if not p: miss.append(k); continue
    d = json.load(open(p, encoding='utf-8')); res = d.setdefault('resources', []); have = {r.get('url') for r in res}; add = 0
    for sid, lab, name, url, ty in items:
        if url in have: continue
        r = {'id': sid, 'name': name, 'url': url, 'types': ty if isinstance(ty, list) else [ty]}
        if lab: r['label'] = lab
        res.append(r); have.add(url); add += 1
    if add:
        n += add
        a, b, c = (d.get('revision') or '1.0.0').split('.'); d['revision'] = '%s.%d.0' % (a, int(b) + 1); d['revised_at'] = TODAY
        rv = d.pop('revision'); ra = d.pop('revised_at'); d['revision'] = rv; d['revised_at'] = ra
        if APPLY: open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(k, add)
print('新增资源', n, '缺目标', miss)
