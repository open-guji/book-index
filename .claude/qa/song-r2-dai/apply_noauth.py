"""补无撰人 Work 的作者（宋线二轮，接手作者线余项）。只取本条 indexed_by 自带的硬证据，同名且朝代相容的唯一 Entity。"""
import sys,subprocess,os,json,csv
sys.path.insert(0,'.claude/qa'); import jio
files=[f for f in subprocess.run(['git','ls-files','-z','Work','Entity'],capture_output=True).stdout.decode().split('\0') if f]
fp={os.path.basename(f).split('-')[0]:f for f in files}
DY={'hixhd2h9bdrf':'南宋','hixhd2h9bgah':'南宋','hixhd2h9bf4g':'宋','hixicxi8cw79':'北宋','hixhd2h9bet7':'北宋','hixhd2h9bdqp':'北宋','hixi8u62nq1j':'宋','hixhd2h9bhgp':'宋','hixhd2h9bfh2':'南宋','hixhd2h9bnr0':'北宋','hixhd2h9bdrj':'南宋','hixhd2h9bhep':'北宋','hixhd2h9bhh6':'北宋','hixhd2h9bhdl':'北宋','hixhd2h9be5r':'北宋'}
# (work_id, [(姓名, entity_id, role)], 依据)
B=[
('d59f2ptd92wx',[('呂祖謙','hixhd2h9bdrf','撰')],'《直齋書錄解題》本條「呂祖謙撰」。'),
('d59f2q8kg3cw',[('呂祖謙','hixhd2h9bdrf','撰')],'《直齋書錄解題》本條「呂祖謙撰」，《經義考》引朱子、陳振孫皆作呂祖謙；《宋史藝文志》頂真格尾名程大昌屬下一條。'),
('d59f2pxh7ke8',[('呂祖謙','hixhd2h9bdrf','撰')],'《直齋書錄解題》本條「呂祖謙撰」。'),
('d59f2q6c83k0',[('朱熹','hixhd2h9bgah','撰')],'《直齋書錄解題》、《文獻通考經籍考》引陳氏皆作「朱熹撰」。'),
('d59f2pt0543m',[('任廣','hixhd2h9bf4g','撰')],'《直齋書錄解題》本條「任廣撰。崇寧中人」。'),
('d59f2q1g69ds',[('石公弼','hixicxi8cw79','撰')],'《直齋書錄解題》本條「石公弼撰」。'),
('d59f2hjolbeq',[('唐慎微','hixhd2h9bet7','撰')],'《直齋書錄解題》本條「唐慎微撰」。'),
('d59f2q0ngfep',[('司馬光','hixhd2h9bdqp','撰')],'《直齋書錄解題》本條「司馬光撰」。'),
('d59f2q5cbthc',[('聶奉先','hixi8u62nq1j','撰')],'《直齋書錄解題》本條「聶奉先撰」。'),
('d59f2px2jev5',[('王希先','hixhd2h9bhgp','撰')],'《直齋書錄解題》本條「東陽布衣王希先撰」。'),
('d59f2q3ansox',[('文天祥','hixhd2h9bfh2','撰')],'《欽定四庫全書總目》本條「宋文天祥撰」。'),
('d59f2hupyewy',[('王黼','hixhd2h9bnr0','撰')],'《欽定四庫全書總目》本條考定「是書實王黼撰」（晁氏作王楚為傳寫之訛），《書目答問》亦作宋王黼等。'),
('d59f2q7qhb0h',[('李心傳','hixhd2h9bdrj','編')],'《直齋書錄解題》本條「李心傳所編，合三書為一」。'),
('d59f2hif0o3l',[('丁謂','hixhd2h9bhep','撰'),('李宗諤','hixhd2h9bhh6','撰')],'《宋史藝文志》本條注「丁謂、李宗諤等撰」。'),
('d59f2hghpzib',[('呂夷簡','hixhd2h9bhdl','撰'),('夏竦','hixhd2h9be5r','撰')],'《宋史藝文志》本條注「呂夷簡、夏竦等撰」。'),
]
rows=[['id','题名','撰人','依据']]
for wid,au,basis in B:
    rel=fp[wid]; d,fmt=jio.load(rel); assert not d.get('authors') and d['period']=='song'
    d['authors']=[{'name':n,'role':r,'dynasty':DY[e],'entity_id':e,'name_basis':'2026-12-04 宋线二轮补撰人：'+basis} for n,e,r in au]
    jio.addnote(d,'2026-12-04 宋线二轮补撰人：'+basis+'撰人繫庫中同名、朝代相容之 Entity。period 不動。')
    d['revision']='1.1.0' if d.get('revision','1.0.0').startswith('1.0') else d['revision']; d['revised_at']='2026-12-04'
    jio.save(rel,d,fmt)
    rows.append([wid,d['title'],'、'.join(n for n,_,_ in au),basis])
csv.writer(open('.claude/qa/song-r2-dai/证据-无撰人补挂.tsv','w',encoding='utf8'),delimiter='\t',lineterminator='\n').writerows(rows)
print(len(B))
