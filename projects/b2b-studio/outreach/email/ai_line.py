"""EU AI Act Art. 50 transparency line (owner 3 Dec 2026: "add it"), in the email language, inserted above the opt-out line of a built email.
   python3 ai_line.py <email dir> <key->lang json>     (lang: en mk sr sr_ij hr sl sq fr)"""
import json,re,sys,glob,os,shutil
AI={"en":"All our films are made with AI and labelled as AI-generated, in line with Article 50 of the EU AI Act.",
"mk":"Сите наши филмови се направени со AI и се означени како AI-генерирани, во согласност со член 50 од Актот на ЕУ за вештачка интелигенција.",
"sr":"Svi naši filmovi su napravljeni pomoću AI i označeni su kao AI sadržaj, u skladu sa članom 50 Akta EU o veštačkoj inteligenciji.",
"sr_ij":"Svi naši filmovi su napravljeni pomoću AI i označeni su kao AI sadržaj, u skladu sa članom 50 Akta EU o vještačkoj inteligenciji.",
"hr":"Svi naši filmovi izrađeni su pomoću umjetne inteligencije i označeni kao takvi, u skladu s člankom 50. Akta EU o umjetnoj inteligenciji.",
"sl":"Vsi naši filmi so ustvarjeni z umetno inteligenco in označeni kot taki, v skladu s 50. členom Akta EU o umetni inteligenci.",
"sq":"Të gjithë filmat tanë janë krijuar me AI dhe janë të shënuar si të tillë, në përputhje me nenin 50 të Aktit të BE-së për Inteligjencën Artificiale.",
"fr":"Tous nos films sont créés avec l’IA et identifiés comme des contenus générés par IA, conformément à l’article 50 du règlement européen sur l’intelligence artificielle."}
def patch(D,LM):
  n=0
  for h in glob.glob(f'{D}/email_*.html'):
      k=os.path.basename(h)[6:-5]
      if k not in LM: continue
      t=AI[LM[k]]; x=open(h,encoding='utf-8').read()
      if t in x: continue
      shutil.copy(h,h+'.bak_ai'); i=x.rfind('text-align:center">'); assert i>0, k
      i+=len('text-align:center">'); x=x[:i]+t+'<br><br>'+x[i:]; open(h,'w',encoding='utf-8').write(x)
      tp=h[:-5]+'.txt'; y=open(tp,encoding='utf-8').read().rstrip('\n'); shutil.copy(tp,tp+'.bak_ai')
      a,_,b=y.rpartition('\n'); open(tp,'w',encoding='utf-8').write(a+'\n'+t+'\n'+b+'\n'); n+=1
  return n
if __name__=='__main__': print('patched',patch(sys.argv[1],json.load(open(sys.argv[2]))))
