"""Check that pd.concat([a, b]) equals the removed DataFrame.append(b) used at t5_nga_frame.py line 148.
Old behaviour is emulated without calling .append (removed in pandas 2): the pandas 1.x
implementation of append(other) for a DataFrame is concat([self, other]) with sort=False, so the
emulation here builds the expected frame independently from row lists. If pandas < 2 is present,
the real .append is also compared. A negative control must differ. Run: python3 t5_concat_equiv_check.py"""
import pandas as pd
cols = ["objectid", "title", "beginyear"]
el = pd.DataFrame({"objectid": [5, 3, 9], "title": ["a", "b", "c"], "beginyear": [1640, 1650, 1660], "x": 1})[cols]
un = pd.DataFrame({"objectid": [7, 3], "title": ["d", None], "beginyear": [1670, 1645], "x": 2})[cols]
el = el.assign(eligibility="eligible"); un = un.assign(eligibility="unresolved")
new = pd.concat([el, un])
rows = [list(r) for r in el.itertuples(index=False)] + [list(r) for r in un.itertuples(index=False)]
idx = list(el.index) + list(un.index)
emul = pd.DataFrame(rows, columns=el.columns, index=idx)   # old append: rows in order, original indices kept
print("pandas", pd.__version__)
ok = new.equals(emul) and list(new.columns) == list(emul.columns)
print("concat == emulated old append (values, index, columns):", ok)
assert ok
if hasattr(pd.DataFrame, "append"):
    real = el.append(un)
    ok2 = new.equals(real); print("concat == real DataFrame.append:", ok2); assert ok2
tsv_new = new.to_csv(sep="\t", index=False)
tsv_old = emul.to_csv(sep="\t", index=False)
print("TSV text identical:", tsv_new == tsv_old); assert tsv_new == tsv_old
# negative control: swapped order must NOT match
neg = pd.concat([un, el])
print("negative control (swapped order) equals old:", neg.equals(emul)); assert not neg.equals(emul)
neg2 = pd.concat([el, un]).drop(index=[0]) if False else pd.concat([el, un.iloc[:1]])
print("negative control (row dropped) equals old:", neg2.equals(emul)); assert not neg2.equals(emul)
print("ALL CHECKS PASSED; controls fired")
