"""autotime.py <reel-folder>: Assets/voiceover.mp3 + TEXT uit render.py -> Assets/timings.json"""
import subprocess,re,sys,json,os,importlib.util
here=sys.argv[1]; f=os.path.join(here,"Assets","voiceover.mp3")
src=open(os.path.join(here,"render.py")).read()
text=eval(re.search(r"TEXT = (\[.*?\n\])",src,re.S).group(1))
out=subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=noise=-38dB:d=0.15","-f","null","-"],capture_output=True,text=True).stderr
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
ss=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; se=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
segs=[];t=0.0
for a,b in zip(ss,se):
    if a>t+0.05: segs.append([t,a])
    t=b
if dur>t+0.05: segs.append([t,dur])
N=len(text)
# split longest segments proportionally until enough segments
while len(segs)<N:
    i=max(range(len(segs)),key=lambda k:segs[k][1]-segs[k][0]); a,b=segs[i]; m=(a+b)/2
    segs[i:i+1]=[[a,m],[m,b]]
M=len(segs)
w=[len(s) for s in text]; tot=sum(w)
speech=sum(b-a for a,b in segs)
# DP: group M segments into N consecutive groups; cost = (group speech dur - expected)^2
exp=[speech*x/tot for x in w]
INF=1e18
D=[[INF]*(M+1) for _ in range(N+1)]; P=[[0]*(M+1) for _ in range(N+1)]; D[0][0]=0
pre=[0]
for a,b in segs: pre.append(pre[-1]+b-a)
for n in range(1,N+1):
    for m in range(n,M-(N-n)+1):
        for k in range(n-1,m):
            c=D[n-1][k]+(pre[m]-pre[k]-exp[n-1])**2
            if c<D[n][m]: D[n][m]=c; P[n][m]=k
tim=[];m=M
for n in range(N,0,-1):
    k=P[n][m]; tim.append([round(segs[k][0],2),round(segs[m-1][1],2)]); m=k
tim=tim[::-1]
json.dump(tim,open(os.path.join(here,"Assets","timings.json"),"w"))
for (a,b),s in zip(tim,text): print(f"{a:6.2f}-{b:6.2f} {b-a:5.2f}s exp {speech*len(s)/tot:5.2f} | {s}")
print("dur",dur,"segs",M)
