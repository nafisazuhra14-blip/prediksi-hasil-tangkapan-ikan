import json, joblib, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse
from sklearn.model_selection import train_test_split, cross_validate
from sklearn.metrics import mean_absolute_error, r2_score
plt.rcParams["font.family"]="DejaVu Serif"

pk=joblib.load("model_rf.pkl"); rf, kolom = pk["model"], pk["kolom"]
df=pd.read_csv("data_tangkapan_ikan.csv")
X=pd.get_dummies(df[["musim","suhu_udara_c","curah_hujan_mm","durasi_melaut_jam"]],columns=["musim"])[kolom]
y=df["hasil_tangkapan_kg"]
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)
musim_te=df.loc[Xte.index,"musim"]
pred=rf.predict(Xte)
res={}
# per lipatan
cv=cross_validate(rf,X,y,cv=5,scoring=("r2","neg_mean_absolute_error"))
res["fold"]=[{"fold":i+1,"R2":round(float(a),3),"MAE":round(float(-b),2)} for i,(a,b) in enumerate(zip(cv["test_r2"],cv["test_neg_mean_absolute_error"]))]
# per musim pada data uji
res["musim"]=[]
for m in ["Barat","Peralihan I","Timur","Peralihan II"]:
    idx=(musim_te==m).values
    res["musim"].append({"musim":m,"n":int(idx.sum()),"MAE":round(float(mean_absolute_error(yte[idx],pred[idx])),2),
        "rata_aktual":round(float(yte[idx].mean()),1),"MAPE":round(float(np.mean(np.abs(yte[idx]-pred[idx])/yte[idx])*100),1)})
res["MAPE_total"]=round(float(np.mean(np.abs(yte-pred)/yte)*100),1)
# sensitivitas (musim Peralihan I, variabel lain di median)
med={"suhu_udara_c":df.suhu_udara_c.median(),"curah_hujan_mm":df.curah_hujan_mm.median(),"durasi_melaut_jam":df.durasi_melaut_jam.median()}
def make(vals):
    r=dict(med); r.update(vals)
    row={"suhu_udara_c":r["suhu_udara_c"],"curah_hujan_mm":r["curah_hujan_mm"],"durasi_melaut_jam":r["durasi_melaut_jam"]}
    for m in ["Barat","Peralihan I","Timur","Peralihan II"]: row[f"musim_{m}"]=(m=="Peralihan I")
    return row
fig,axs=plt.subplots(3,1,figsize=(3.4,4.6))
spec=[("suhu_udara_c","Suhu udara (°C)"),("curah_hujan_mm","Curah hujan (mm)"),("durasi_melaut_jam","Durasi melaut (jam)")]
res["sens"]={}
for ax,(c,lab) in zip(axs,spec):
    g=np.linspace(df[c].quantile(0.02),df[c].quantile(0.98),40)
    P=rf.predict(pd.DataFrame([make({c:v}) for v in g])[kolom])
    ax.plot(g,P,color="#4c72b0"); ax.set_xlabel(lab,fontsize=8); ax.set_ylabel("Prediksi (kg)",fontsize=8); ax.tick_params(labelsize=7)
    res["sens"][c]={"min_x":round(float(g[0]),1),"max_x":round(float(g[-1]),1),"pred_min":round(float(P[0]),1),"pred_max":round(float(P[-1]),1),
                    "x_puncak":round(float(g[P.argmax()]),1),"pred_puncak":round(float(P.max()),1)}
plt.tight_layout(); plt.savefig("fig/sensitivitas.png",dpi=220); plt.close()
res["median"]={k:round(float(v),1) for k,v in med.items()}

# residual
r=(yte-pred).values
res["resid"]={"mean":round(float(r.mean()),2),"sd":round(float(r.std()),2),"p5":round(float((np.abs(r)<=5).mean()*100),1),"p10":round(float((np.abs(r)<=10).mean()*100),1),"maks":round(float(np.abs(r).max()),1)}
fig,ax=plt.subplots(figsize=(3.4,2.2)); ax.hist(r,bins=22,color="#4c72b0",edgecolor="black",lw=0.5); ax.axvline(0,color="red",ls="--",lw=0.8)
ax.set_xlabel("Galat (aktual − prediksi, kg)",fontsize=8); ax.set_ylabel("Jumlah data uji",fontsize=8); ax.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig("fig/residual.png",dpi=220); plt.close()
json.dump(res,open("analisis.json","w"),indent=1,ensure_ascii=False)

# grafik rata-rata tangkapan per musim (untuk naskah)
order=["Barat","Peralihan I","Timur","Peralihan II"]
mm=df.groupby("musim")["hasil_tangkapan_kg"].mean().reindex(order)
fig,ax=plt.subplots(figsize=(3.4,2.4)); ax.bar(order,mm.values,color="#4c72b0",edgecolor="black",lw=0.6)
for i,v in enumerate(mm.values): ax.text(i,v+0.5,f"{v:.1f}",ha="center",fontsize=7)
ax.set_ylabel("Rata-rata tangkapan (kg)",fontsize=8); ax.tick_params(labelsize=7.5)
plt.tight_layout(); plt.savefig("fig/musim.png",dpi=220); plt.close()

def box(ax,x,y,w,h,t,fc="#fff",fs=7.5,shape="round"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.06" if shape=="round" else "square,pad=0.02",fc=fc,ec="black",lw=0.8))
    ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs)
def arr(ax,x1,y1,x2,y2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=9,lw=0.8,color="black"))
# use case
fig,ax=plt.subplots(figsize=(3.4,2.7)); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(-1,8)
ax.add_patch(plt.Rectangle((2.6,0.2),6.8,7.6,fc="white",ec="black",lw=1)); ax.text(6,7.4,"Sistem prediksi hasil tangkapan",ha="center",fontsize=7.5,fontweight="bold")
uc=[("Memilih musim",6.3),("Mengatur suhu, hujan,\ndurasi",5.0),("Menjalankan prediksi",3.7),("Melihat performa model",2.4),("Melatih ulang model",1.1)]
for t,y0 in uc:
    ax.add_patch(Ellipse((6,y0),4.6,1.05,fc="#e8f0fe",ec="black",lw=0.8)); ax.text(6,y0,t,ha="center",va="center",fontsize=6.5)
for (x,y0,lab) in [(1.0,4.2,"Pengguna"),(9.9,1.1,"Pengembang")]:
    pass
ax.plot([1.0,1.0],[4.3,3.4],color="k"); ax.plot([0.5,1.5],[3.9,3.9],color="k"); ax.add_patch(plt.Circle((1.0,4.7),0.35,fc="white",ec="k")); ax.plot([1.0,0.6],[3.4,2.8],color="k"); ax.plot([1.0,1.4],[3.4,2.8],color="k"); ax.text(1.0,2.35,"Pengguna",ha="center",fontsize=7)
for y0 in (6.3,5.0,3.7,2.4): ax.plot([1.5,3.7],[3.9,y0],color="gray",lw=0.7)
ax.add_patch(plt.Circle((1.0,1.6),0.3,fc="white",ec="k")); ax.plot([1.0,1.0],[1.3,0.6],color="k"); ax.plot([0.55,1.45],[1.05,1.05],color="k"); ax.plot([1.0,0.65],[0.6,0.05],color="k"); ax.plot([1.0,1.35],[0.6,0.05],color="k"); ax.text(1.0,-0.45,"Pengembang",ha="center",fontsize=7)
ax.plot([1.5,3.7],[1.05,1.1],color="gray",lw=0.7)

plt.tight_layout(); plt.savefig("fig/usecase.png",dpi=220); plt.close()
# diagram alir sistem
fig,ax=plt.subplots(figsize=(3.4,5.2)); ax.axis("off"); ax.set_xlim(0,4); ax.set_ylim(0,12)
steps=["Mulai","Pengguna mengisi musim,\nsuhu, hujan, durasi","Tombol Prediksi\nditekan?","Susun vektor fitur\n(one-hot musim)","Muat model_rf.pkl","Hitung prediksi\n(rata-rata pohon)","Tampilkan prediksi\n+ MAE model","Selesai"]
ys=[11.0,9.6,8.0,6.4,5.1,3.8,2.3,0.9]
for i,(s,y0) in enumerate(zip(steps,ys)):
    fc="#fff4e5" if i==2 else ("#e8f0fe" if i in(0,len(steps)-1) else "#fff")
    box(ax,0.7,y0,2.6,0.85 if i!=2 else 1.0,s,fc=fc,fs=7)
    if i<len(steps)-1: arr(ax,2,y0,2,ys[i+1]+(0.85 if i+1!=2 else 1.0))
ax.text(2.1,7.7,"Ya",fontsize=7,ha="left"); ax.plot([3.3,3.8,3.8,3.3],[8.5,8.5,10.0,10.0],color="k",lw=0.8); arr(ax,3.8,10.0,3.35,10.0); ax.text(3.45,9.0,"Tidak",fontsize=7,rotation=90)
plt.tight_layout(); plt.savefig("fig/alir_sistem.png",dpi=220); plt.close()
print(json.dumps(res,indent=1,ensure_ascii=False))
