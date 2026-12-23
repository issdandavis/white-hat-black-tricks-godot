import subprocess,os,json,sys
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
R={}
def get(id,urls,ref=None):
    d=f"reference/{id}"; os.makedirs(d,exist_ok=True); n=len([f for f in os.listdir(d)])
    out=R.setdefault(id,[])
    for u in urls:
        tmp="work/tmp.bin"
        cmd=["curl","-sL","--max-time","40","-A",UA,"-o",tmp,"-w","%{http_code} %{content_type}",u]
        if ref: cmd[1:1]=["-e",ref]
        r=subprocess.run(cmd,capture_output=True,text=True).stdout
        t=subprocess.run(["file","-b",tmp],capture_output=True,text=True).stdout
        ext={"PNG":"png","JPEG":"jpg","RIFF":"webp","GIF":"gif"}.get(t.split()[0] if t else "",None)
        if not ext: print("FAIL",id,u,r,t[:40]); continue
        n+=1; p=f"{d}/{n}.{ext}"; os.rename(tmp,p); out.append((p,u)); print("ok",p,t.split(',')[1] if ',' in t else '')
json.dump(R,open("work/dl_"+sys.argv[1]+".json","w"),indent=1)
