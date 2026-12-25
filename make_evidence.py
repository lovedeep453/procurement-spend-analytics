"""Create small, trackable evidence from actual SQL results."""
import json
from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reporting import report

out=Path("evidence");out.mkdir(exist_ok=True)
metrics=report()
(out/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
with sqlite3.connect("procurement.db") as db:
    month=pd.read_sql_query("SELECT substr(order_date,1,7) month,SUM(amount)/1e8 spend_m FROM spend GROUP BY 1 ORDER BY 1",db)
    category=pd.read_sql_query("SELECT category,SUM(amount)/1e8 spend_m FROM spend GROUP BY 1 ORDER BY 2 DESC",db)
    supplier=pd.read_sql_query("SELECT supplier_name,SUM(amount)/1e8 spend_m FROM spend GROUP BY 1 ORDER BY 2 DESC LIMIT 8",db)
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none"})
fig,axes=plt.subplots(1,3,figsize=(12,3.6),layout="constrained")
axes[0].plot(month.month,month.spend_m,color="#147D80",lw=2)
axes[0].set_xticks(range(0,len(month),6))
axes[0].tick_params(axis="x",rotation=35)
axes[0].set_title("Monthly procurement spend")
axes[0].set_ylabel("INR million")
for ax,df,label,title in [(axes[1],category,"category","Spend by category"),(axes[2],supplier,"supplier_name","Top suppliers by spend")]:
    ax.barh(df[label],df.spend_m,color="#147D80")
    ax.invert_yaxis();ax.set_title(title);ax.set_xlabel("INR million")
fig.suptitle("Procurement performance | synthetic orders, 2023–2025",fontweight="bold",fontsize=13)
fig.savefig(out/"spend_overview.svg",bbox_inches="tight")
