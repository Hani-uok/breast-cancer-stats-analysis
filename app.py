"""Interactive probability and statistics lab, with no classification model."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from stats_core import *
from pathlib import Path

df=load_data(); fts=features(df)
class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Wisconsin | Statistics Lab"); self.geometry("1200x790+50+30"); self.minsize(1000,690); self.configure(bg="#F2F6F8")
        style=ttk.Style(self);style.theme_use("clam")
        style.configure(".",font=("Segoe UI",10),background="#F2F6F8",foreground="#193644")
        style.configure("TNotebook.Tab",padding=(18,10),font=("Segoe UI",10,"bold"))
        style.configure("TButton",padding=(9,5),background="#DDECEB")
        style.configure("Treeview",rowheight=28,background="#FFFFFF",fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading",font=("Segoe UI",10,"bold"),background="#DCE8EB")
        head=tk.Frame(self,bg="#123743",padx=27,pady=18);head.pack(fill="x")
        tk.Label(head,text="WISCONSIN  /  STATISTICS LAB",font=("Segoe UI",22,"bold"),bg="#123743",fg="white").pack(anchor="w")
        tk.Label(head,text="Probability & Statistics     |     569 observations     |     30 measurements     |     UCI Diagnostic dataset",font=("Segoe UI",11),bg="#123743",fg="#C9E4E4").pack(anchor="w")
        self.nb=ttk.Notebook(self);self.nb.pack(fill="both",expand=True,padx=18,pady=12)
        self.explore();self.visuals();self.probability();self.hypothesis()
        tk.Label(self,text="Academic statistical analysis • Not a clinical diagnostic tool",bg="#F2F6F8",fg="#56727C",font=("Segoe UI",9)).pack(pady=(0,8))
    def tab(self,name):
        t=ttk.Frame(self.nb,padding=12);self.nb.add(t,text=name);return t
    def control(self,p,label,values=None,default=None,width=23):
        ttk.Label(p,text=label).pack(side="left",padx=(8,4));v=tk.StringVar(value=default)
        w=ttk.Combobox(p,textvariable=v,values=values,state="readonly",width=width) if values else ttk.Entry(p,textvariable=v,width=width)
        w.pack(side="left",padx=4);return v
    def row(self,p): r=ttk.Frame(p);r.pack(fill="x",pady=5);return r
    def output(self,p):
        frame=ttk.Frame(p);frame.pack(fill="both",expand=True,pady=8)
        t=tk.Text(frame,wrap="word",font=("Consolas",11),bg="white",fg="#193644",relief="flat",padx=15,pady=12)
        scroll=ttk.Scrollbar(frame,orient="vertical",command=t.yview);scroll.pack(side="right",fill="y");t.configure(yscrollcommand=scroll.set)
        t.pack(side="left",fill="both",expand=True);return t
    def show(self,w,msg):
        w.config(state="normal");w.delete("1.0","end");w.insert("end",msg);w.config(state="disabled")
    def safely(self,action):
        try: action()
        except Exception as e: messagebox.showerror("Check input",str(e))
    def explore(self):
        p=self.tab("01  Data Explorer");r=self.row(p)
        g=self.control(r,"Diagnosis",["All","Benign","Malignant"],"All",12)
        f=self.control(r,"Variable",fts,"mean radius")
        mode=self.control(r,"Filter",["All rows","IQR outliers","Missing values"],"All rows",15)
        info=ttk.Label(p);info.pack(anchor="w",padx=8,pady=6)
        body=ttk.Frame(p);body.pack(fill="both",expand=True)
        top=ttk.Frame(body,height=225);top.pack(fill="x",expand=False);top.pack_propagate(False);bottom=ttk.Frame(body);bottom.pack(fill="both",expand=True)
        tree=ttk.Treeview(top,show="headings");ys=ttk.Scrollbar(top,orient="vertical",command=tree.yview);xs=ttk.Scrollbar(top,orient="horizontal",command=tree.xview)
        tree.configure(yscrollcommand=ys.set,xscrollcommand=xs.set);ys.pack(side="right",fill="y");xs.pack(side="bottom",fill="x");tree.pack(fill="both",expand=True)
        out=self.output(bottom)
        displayed_data = df
        def update():
            nonlocal displayed_data
            d=df if g.get()=="All" else df[df.diagnosis.eq(g.get())]; col=f.get()
            if mode.get()=="IQR outliers":d=d[outliers(d[col])]
            if mode.get()=="Missing values":d=d[d.isna().any(axis=1)]
            cols=["diagnosis",col]+[x for x in fts if x!=col];tree["columns"]=cols
            displayed_data = d[cols]
            for c in cols:tree.heading(c,text=c);tree.column(c,width=170,anchor="center",stretch=False)
            tree.delete(*tree.get_children())
            for record in d[cols].itertuples(index=False,name=None):tree.insert("","end",values=record)
            info.config(text=f"{len(d)} displayed rows    |    Missing cells: {df.isna().sum().sum()}    |    Duplicate records: {df.duplicated().sum()}    |    IQR flags in full dataset: {outliers(df[col]).sum()}")
            if d.empty:self.show(out,"No matching records.")
            else:self.show(out,describe(d).loc[col].round(5).to_string()+"\n\nMode: first tied mode is shown; mode count indicates tied values. Outliers are flags, not errors.")
        def export_csv():
            if displayed_data.empty:
                messagebox.showwarning("Export", "No records to export.")
                return

            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")]
            )

            if path:
                displayed_data.to_csv(path, index=False)
                messagebox.showinfo("Export", "CSV saved successfully.")

        ttk.Button(r,text="Export CSV",command=lambda:self.safely(export_csv)).pack(side="left",padx=8)
        ttk.Button(r,text="Apply",command=lambda:self.safely(update)).pack(side="left",padx=8);update()
    def visuals(self):
        p=self.tab("02  Descriptive & Visuals");r=self.row(p)
        kind=self.control(r,"Chart",["Histogram","Box Plot","Bar Chart","Scatter Plot","Heatmap","Normal Q-Q"],"Histogram",16)
        f=self.control(r,"X / variable",fts,"mean radius");other=self.control(r,"Y",fts,"mean texture")
        r2=self.row(p); bins=self.control(r2,"Histogram bins",None,"24",6)
        text=ttk.Label(p,wraplength=1050);text.pack(anchor="w",pady=6)
        area=ttk.Frame(p);area.pack(fill="both",expand=True);canvas=None;toolbar=None
        def refresh():
            nonlocal canvas,toolbar
            n=int(bins.get())
            if not 5<=n<=100:raise ValueError("Bins must be between 5 and 100.")
            fig=plot(df,kind.get(),f.get(),other.get(),n)
            if canvas:canvas.get_tk_widget().destroy();toolbar.destroy()
            canvas=FigureCanvasTkAgg(fig,master=area);canvas.draw();toolbar=NavigationToolbar2Tk(canvas,area,pack_toolbar=False);toolbar.pack(side="bottom",fill="x");canvas.get_tk_widget().pack(fill="both",expand=True)
            b=df.loc[df.diagnosis.eq("Benign"),f.get()].mean(); m=df.loc[df.diagnosis.eq("Malignant"),f.get()].mean()
            msg={"Histogram":"Compare distribution shape and overlap using common bin edges.","Box Plot":"Central line = median; box = Q1 to Q3; dots beyond whiskers flag possible outliers.","Bar Chart":"Benign: 357 (62.74%); malignant: 212 (37.26%).","Scatter Plot":"Compare the pattern and direction of association, not causation.","Heatmap":"Pearson r ranges from -1 to +1; stronger colors indicate stronger linear association.","Normal Q-Q":"For benign cases, deviations from the line suggest departures from normality."}[kind.get()]
            text.config(text=f"{msg}   |   Selected mean: Benign {b:.4g}; Malignant {m:.4g}.")
        ttk.Button(r2,text="Generate chart",command=lambda:self.safely(refresh)).pack(side="left",padx=8);refresh()
    def probability(self):
        p=self.tab("03  Probability Calculator");r=self.row(p)
        d=self.control(r,"Event A",["Malignant","Benign"],"Malignant",12);f=self.control(r,"Event B variable",fts,"mean radius")
        threshold=self.control(r,"B > threshold",None,"14",10)
        r2=self.row(p);n=self.control(r2,"Binomial n",None,"10",7);k=self.control(r2,"k",None,"4",7)
        group=self.control(r2,"Normal group",["All","Benign","Malignant"],"Benign",12)
        lo=self.control(r2,"Lower",None,"10",8);hi=self.control(r2,"Upper",None,"14",8)
        out=self.output(p)
        def calc():
            nn,kk=int(n.get()),int(k.get()); l,h=float(lo.get()),float(hi.get())
            if not 1<=nn<=100000 or not 0<=kk<=nn or l>h:raise ValueError("Require 1 <= n <= 100000, 0 <= k <= n, and lower <= upper.")
            e=empirical(df,d.get(),f.get(),float(threshold.get()));b=binomial(nn,kk,e["P(A)"]);norm=normal(df,f.get(),group.get(),l,h)
            fmt=lambda dic:"\n".join(f"  {x:<37} {y:.6g}" for x,y in dic.items())
            self.show(out,f"EMPIRICAL PROBABILITY  |  {len(df)} cases\nA = {d.get()}, B = {f.get()} > {threshold.get()}\n{fmt(e)}\n\nBINOMIAL DISTRIBUTION\nX counts A in {nn} independent draws with replacement; p = P(A).\n{fmt(b)}\n\nNORMAL MODEL  |  {group.get()} {f.get()}\n{fmt(norm)}\nShapiro p < 0.05 suggests a departure from normality. Compare fitted with observed interval fraction. This is a descriptive model, not a diagnosis.")
        ttk.Button(r2,text="Calculate",command=lambda:self.safely(calc)).pack(side="left",padx=8);calc()
    def hypothesis(self):
        p=self.tab("04  Hypothesis Testing Lab");r=self.row(p)
        kind=self.control(r,"Test",["One-sample t-test","Welch independent t-test","Chi-square test","One-way ANOVA","Pearson correlation","Spearman correlation"],"Welch independent t-test",25)
        f=self.control(r,"Variable",fts,"mean radius");other=self.control(r,"Second",fts,"mean texture")
        r2=self.row(p);alpha=self.control(r2,"Alpha",["0.01","0.05","0.10"],"0.05",7)
        ref=self.control(r2,"Reference / split",None,"14",8);group=self.control(r2,"One-sample group",["All","Benign","Malignant"],"All",12)
        nn=self.control(r2,"CI sample n",None,"50",7)
        out=self.output(p)
        def run():
            a=float(alpha.get());n=int(nn.get())
            if not 2<=n<=len(df):raise ValueError("Sample size must be between 2 and 569.")
            s,pv,h0,details=testing(df,kind.get(),f.get(),other.get(),float(ref.get()),float(ref.get()),group.get());ci,_=sample_ci(df,f.get(),n)
            if kind.get() == "Welch independent t-test":
                d = cohens_d(df, f.get())
                details += f"\nCohen's d: {d:.4f}"
	
            decision="Reject H0" if pv<a else "Fail to reject H0"; p_display = "< 1e-300 (numerical underflow)" if pv == 0 else f"{pv:.7g}"
            self.show(out,f"{kind.get().upper()}\n\nH0: {h0}\nH1: The corresponding difference or association is nonzero.\n\nTest statistic: {s:.7g}\np-value: {p_display}\nSignificance level: {a}\nDecision: {decision}\n\n{details}\n\nA p-value measures how surprising data at least this extreme would be under H0 and the test assumptions. It is not the probability H0 is true.\n\n95% CONFIDENCE INTERVAL (seed 42, simple random sample)\nn = {n}   sample mean = {ci['mean']:.5g}   sample SD = {ci['sample sd']:.5g}\nCI: [{ci['lower']:.6g}, {ci['upper']:.6g}]\nUnder repeated sampling from an appropriate population, about 95% of such intervals cover the true mean. The dataset is not a random global sample.")
        ttk.Button(r2,text="Run test",command=lambda:self.safely(run)).pack(side="left",padx=8);run()
if __name__=="__main__":
    App().mainloop()



