"""清集部線：period 明顯錯、證據確鑿者改正（單獨 PR）。每條：id、新 period、dynasty、period_basis、ai_note 依據。自 book-index 根目錄執行。"""
import glob,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import jio
FIX=[('d59fyzmsop34','ming','明','據 authors[0].dynasty「明」',
 '撰人蕭士瑋實體朝代為明，《中國古籍總目》著錄此書於「集部/別集類/明代之屬」「叢書部/獨撰類/明代」，同叢書子目《春浮園集》《春浮園偶錄》皆 period=ming；原 period=qing 為去重併條後殘留的機械推導（authors[0].dynasty 誤傳為清），與撰人朝代自相矛盾。')]
apply=sys.argv[1]=='apply'
for wid,per,dyn,basis,note in FIX:
    rel=glob.glob(f'Work/{wid[-3]}/{wid[-2]}/{wid[-1]}/{wid}-*.json')[0]; d,fmt=jio.load(rel)
    print(wid,d['title'],d.get('period'),'->',per)
    if apply:
        d['period']=per; d['dynasty']=dyn; d['period_basis']=basis
        jio.addnote(d,'2026-12-04 清集部精整：period 由 qing 改 ming。'+note)
        rv=(d.get('revision') or '1.0.0').split('.'); d['revision']='%s.%d.0'%(rv[0],int(rv[1])+1); d['revised_at']='2026-12-04'
        jio.save(rel,d,fmt)
