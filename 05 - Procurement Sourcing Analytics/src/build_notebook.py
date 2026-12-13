"""Create and execute notebooks/analysis.ipynb from the project's own modules."""
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor
import config as c
N = nbf.v4.new_notebook(); M, K = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
N.cells = [M(f"# Engro Urea procurement analytics notebook\n\n> **{c.DISCLAIMER}**\n\nRun the cells in order. In Colab, upload and unzip the project, run `pip install -r requirements.txt`, and open this notebook from the project's `notebooks` folder. All transactions are **synthetic** (seed 42)."),
 K("import sys, json\nfrom pathlib import Path\nROOT = Path.cwd() if (Path.cwd()/'src').exists() else Path.cwd().parent\nsys.path.insert(0, str(ROOT/'src'))\nimport pandas as pd, matplotlib.pyplot as plt\nimport config as c\npd.options.display.float_format = '{:,.2f}'.format\nplt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 110})"),
 M("## 1. approved BOM v1.0 plus separate procurement/MRO links: cost per tonne and requirements for 1,000 bags"),
 K("display(pd.read_csv(ROOT/'00_BOM'/'bom_rollup.csv'))\npd.read_csv(ROOT/'00_BOM'/'requirements_1000_bags.csv')"),
 M("## 2. Spend: committed, invoiced and paid\nEvery child table is totalled per PO line first, so nothing is counted twice."),
 K("f = pd.read_csv(ROOT/'data'/'p2p_po_line_fact.csv'); live = f[f.line_status != 'CANCELLED']\nt = live.groupby(['year','addressable'])[['committed_pkr','invoiced_net_pkr','invoiced_gross_pkr','paid_pkr','open_ap_pkr']].sum()/1e9\nt"),
 K("a = live[live.addressable == 1]\ncat = a.groupby('category').committed_pkr.sum().sort_values()/1e9\nfig, ax = plt.subplots(figsize=(7, 3)); b = ax.barh(cat.index, cat.values, color='#257de0', height=.6); ax.bar_label(b, fmt='%.1f', padding=3)\nax.set_title('Addressable spend by category, 2024-25 (PKR bn, synthetic)', loc='left', fontsize=10); plt.show()"),
 M("## 3. Supplier performance and segmentation"),
 K("pd.read_csv(ROOT/'outputs'/'supplier_scorecard.csv').sort_values('committed_pkr', ascending=False).head(12)[['supplier_name','committed_pkr','otif','acceptance_rate','score','segment']]"),
 K("pd.read_csv(ROOT/'outputs'/'kraljic.csv')[['category','spend_pkr','supply_risk','quadrant','approach']]"),
 M("## 4. Sourcing decision under the five scenarios"),
 K("T = pd.read_csv(ROOT/'outputs'/'sourcing_scenario_totals.csv'); p = T.pivot(index='scenario', columns='plan', values='total_cost_pkr')/1e6\np['regret_recommended'] = p['Recommended shares']-p['Re-optimised for scenario']; p['regret_as_is'] = p['As-is shares']-p['Re-optimised for scenario']; p.round(0)"),
 K("pd.read_csv(ROOT/'outputs'/'sourcing_inputs.csv')[['material','supplier_name','risk','asis_share','cost_optimal_share','recommended_share']]"),
 M("## 5. Validation and hand checks"),
 K("v = pd.read_csv(ROOT/'outputs'/'validation_results.csv'); print(v.result.value_counts().to_dict())\npd.read_csv(ROOT/'outputs'/'hand_checks.csv')[['check','hand_result','model_result','unit']]"),
 M("**Conclusion:** rebalance the four critical inputs, and pay for it by cutting emergency and off-contract buying. The full package pays only if at least about 21% of the avoidable premiums are recovered.")]
for i, x in enumerate(N.cells): x["id"] = f"cell-{i:02d}"
N.metadata["kernelspec"] = {"name":"python3","display_name":"Python 3","language":"python"}
nb = c.ROOT/"notebooks"; nb.mkdir(exist_ok=True); ExecutePreprocessor(timeout=300, kernel_name="python3").preprocess(N, {"metadata": {"path": str(nb)}})
nbf.write(N, nb/"analysis.ipynb"); print("analysis.ipynb executed, no errors")
