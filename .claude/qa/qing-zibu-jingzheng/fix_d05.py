#!/usr/bin/env python3
"""D05 红灯修复：《中國通俗小說書目》条目中 description 误抄了馆藏标记【…】的 7 条，改为纯著录事实句；原文逐字存 ai_note。
用法（在仓根）：python3 .claude/qa/qing-zibu-jingzheng/fix_d05.py"""
import glob, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import jio
S = ["中國通俗小說書目"]
F = {
"d59f2mpehaf6": "清無名氏撰，才子佳人小說，《玉嬌梨小傳》四卷二十回，題「荻岸山人編次」（一作荻岸散人），後來刊本有改題《雙美奇緣》者；日本內閣文庫藏本疑是清康熙刊本，另有聚錦堂刊天花藏七才子書本、雍正庚戌退思堂刊七才子書本，七才子書本有天花藏主人序。劉廷璣《在園雜誌》卷二已引及。",
"d59f2mpf3ri9": "清無名氏撰，才子佳人小說，十六回，原本題「新鐫批評繡像秘本定情人」，半葉八行、行二十字，寫刻；序署「素政堂主人題於天花藏」。另有乾隆覆刻本，四卷。",
"d59f2mppelfk": "清姜振名、哈輔源演說，公案俠義小說，《永慶昇平前傳》二十四卷九十七回。有清光緒十八年壬辰北京寶文堂刊本、光緒二十一年上海書局石印本及排印本；首有光緒辛卯（十七年）洗心主人序、郭廣瑞序，又光緒壬辰周澤民序、樊壽岩序。",
"d59f2mpsu7eo": "清無名氏撰，諷諭類小說，《療妬緣》八回，後來坊刊本易書名為《鴛鴦會》，實為一書。首庚戌（無年號）靜恬主人序；孫楷第按《金石緣》亦署「靜恬主人」，當是一人，《金石緣》為乾隆時書，疑此亦乾隆間所作。",
"d59f2mpsu7ep": "清無名氏撰，諷諭類小說，四卷十六回，題「古吳娥川主人編次」「青門逸客點評」，孫楷第謂即《炎涼岸》作者。今存坊刊本。",
"d59fxpiylg5e": "清無名氏撰，《左文襄公征西演義》四卷三十二回，演左宗棠西征事，題《新輯左公平西全傳》。今存上海共和書局石印本。",
"d59fxrwysc8x": "清無名氏撰，題「古吳墨浪子搜輯」，《西湖佳話》十六卷十六篇，專演西湖故事；目錄及正文一行均題「西湖佳話古今遺蹟」，首康熙間自序（會敬堂本有乾隆庚午東谷老人序）。金陵王衙精刊本有西湖全圖及西湖佳景十圖，五色套板印；另有乾隆辛未（十六年）會敬堂藏板杭州文翰樓本、金綠蔭堂袖珍本。",
}
for wid, text in F.items():
    p = glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]
    d, fmt = jio.load(p)
    old = (d.get('description') or {}).get('text', '')
    new = {}
    for k, v in d.items():
        if k == 'description': continue
        if k in ('ai_note', 'revision') and 'description' not in new: new['description'] = {'text': text, 'sources': S}
        new[k] = v
    if 'description' not in new: new['description'] = {'text': text, 'sources': S}
    jio.addnote(new, '2026-12-04 清·子部精整：改寫 description（原文夾帶館藏標記【…】、為版本著錄摘抄），據本條 indexed_by 所載《中國通俗小說書目》原文寫成，只留作者、回目卷數、書名異稱與序跋事實，未引庫外材料。 原 description：' + old)
    rv = (d.get('revision') or '1.0.0').split('.'); new['revision'] = '%s.%d.0' % (rv[0], int(rv[1]) + 1); new['revised_at'] = '2026-12-04'
    jio.save(p, new, fmt)
    print('ok', wid, len(text))
