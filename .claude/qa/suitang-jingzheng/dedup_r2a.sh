#!/bin/bash
# 隋唐二輪 A：志書層與總目層同題同撰人（或撰人異寫、一方不著撰人）並條。用法：dedup_r2a.sh [--apply]
A="$1"; R="python3 .claude/qa/mergework.py"
$R --keeper d59f28k54a2t --drop d59fy1h988w1 --rule "同題同撰人·志書層與總目層" --why "杜陽雜編，撰人同為蘇鶚（同 entity hixhd2h9bexx）；總目一卷本為節本（歷代小史本），與諸志三卷本一書；原 auto-split 存疑未并" $A
$R --keeper d59fy3rxv6dd --drop d59f28kra4na --rule "同題同撰人·志書層與總目層" --why "帝範，撰人唐太宗（同 entity hixhd2h9bd25），清史稿輯佚條與總目諸本同一書" $A
$R --keeper d59fxwxlr8qq --drop d59fyu8kkr9c --rule "同題同書·撰人名誤字" --why "殘地志（貞元十道錄）一卷，總目二條題同卷同，撰人「賈耽」「賈眈」為一人之誤字（賈耽）；叢書子目重出" $A
$R --keeper d59f2pwravpd --drop d59fybdv8bgg --rule "同題·志書層與總目層" --why "芝田錄一卷，新唐志、崇文總目、國史經籍志著錄一卷不著撰人；總目叢書子目題丁用晦撰一卷（說郛本、百川學海本），卷數同、同題，應為一書（總目一條朝代題宋、一條題唐，撰人與朝代另列作者考證）" $A
$R --keeper d59f28np3ksj --drop d59fxwp1cpaa --rule "同題注疏本·注註異體" --why "儀禮注疏／儀禮註疏，十七卷，皆鄭玄注賈公彥疏之合刻本；注註異體，總目分列兩種刊本系統，同一注疏書；原 auto-split 同名无主责任者未并" $A
$R --keeper d59f28na46pw --drop d59fxwg7l4ap --rule "同題注疏本·注註異體" --why "春秋穀梁傳注疏／註疏，二十卷，范甯集解楊士勛疏之合刻本，總目責任者含陸德明音義楊士勛疏，同一注疏書；原 auto-split 存疑未并" $A
$R --keeper d59fyt59xedc --drop d59fyjr046ww --rule "同題同書·佚名實為道宣" --why "釋迦方志二卷，總目責任者「唐釋終南太一山釋氏」即終南太一山釋道宣（日本訪書志「唐終南太一山釋道宣撰」；開元釋教錄、貞元錄皆作釋迦方志二卷釋道宣）" $A
$R --keeper d59f28lxqeio --drop d59fypgcpedc --rule "同題同撰人異寫" --why "旌異記，總目「隋侯白（君素）撰」，侯白字君素，與隋志、兩唐志「侯君素」為一人一書（補南北史藝文志亦作侯白旌異記十五卷）" $A
$R --keeper d59f28mq4zy9 --drop d59fxt81qupt --rule "同題·志書層與總目層" --why "天隱子一卷，直齋、國史經籍志、四庫提要著錄不著撰人（司馬承禎序），總目諸本題司馬承禎撰一卷，同題同卷同書；撰人託名之疑見 keeper ai_note，不因並條改動" $A
$R --keeper d59f28mbguf8 --drop d59fy11ioiyo --rule "同題同書·卷數異" --why "大唐開元占經，新唐志一百一十卷、崇文總目三卷、總目一百二十卷目錄二卷，卷數異而題同；撰人瞿曇悉達（總目）" $A
$R --keeper d59f2pxt2lfm --drop d59fyqwrmy2o --rule "同題·志書層與總目層" --why "玉泉子一卷，諸志、四庫提要著錄一卷不著撰人，總目諸本題玉泉子一卷（個別條題盧仝撰，四庫提要云盧仝說無據）；同題同卷同書" $A
$R --keeper d59f28n8v8jn --drop d59fybbq4pa8 --rule "同題同撰人異寫" --why "女論語，總目題唐宋若昭撰一卷，諸志題尚宮宋氏撰十卷或十篇（宋若昭為尚宮）；同題同書，卷數與撰人異寫" $A
