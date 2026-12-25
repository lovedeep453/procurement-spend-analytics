import sqlite3
import pandas as pd
from scipy.stats import ttest_ind

def compare(path="procurement.db"):
    with sqlite3.connect(path) as db:
        df=pd.read_sql_query("SELECT supplier_id,contracted,AVG(actual_delivery>expected_delivery) late_rate FROM purchase_orders JOIN suppliers USING(supplier_id) GROUP BY supplier_id,contracted",db)
    a=df[df.contracted==1].late_rate
    b=df[df.contracted==0].late_rate
    result=ttest_ind(a,b,equal_var=False)
    ci=result.confidence_interval()
    return {"contracted_suppliers":len(a),"other_suppliers":len(b),"contracted_mean":float(a.mean()),"other_mean":float(b.mean()),"difference":float(a.mean()-b.mean()),"ci_95":[float(ci.low),float(ci.high)],"p_value":float(result.pvalue)}
if __name__=="__main__": print(compare())
