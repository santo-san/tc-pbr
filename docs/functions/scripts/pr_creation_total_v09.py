"""PR Creation 0.9 - Total per trucking company (LP) row + Total All LP row (CR 14-Dec-26, LP Total)."""
import json, pathlib
P = pathlib.Path('docs/functions/03_Monthly/15_PR_Creation/uiss/src/UISS_Screen_PR_Creation.json')
d = json.loads(P.read_text())
if d['revisions'][-1]['revision'] == '0.9':
    raise SystemExit('already 0.9')
d['revisions'].append({'revision': '0.9', 'author': 'Susanto', 'date': '14-Dec-26', 'reviewed_by': '',
    'description': "[CR 14-Dec-26, LP Total] List Summary: new column 'Total (IDR/Month)' per trucking company (LP) = Fixed Cost Truck + "
                   "Fixed Cost Driver + Monthly Delivery Cost (information only, PR amount unchanged); total row renamed 'Total All LP (n)' "
                   "and sums every cost column including Total; Export List Summary incl. Total. Item Desc, 5.3, OP-19, screenshots."})
it = d['items']
i = next(k for k, x in enumerate(it) if x.get('name') == 'Monthly Delivery Cost (IDR)')
it.insert(i + 1, {"name": "Total (IDR/Month)", "source": "--", "field": "--", "type": "Number", "len": "", "io": "O", "control": "Label",
    "justified": "Right", "initial": "", "required": "N", "format": "999,999,999", "validation": "",
    "description": "[CR 14-Dec-26, LP Total] Total monthly cost of the trucking company (LP) = Fixed Cost Truck + Fixed Cost Driver + "
                   "Monthly Delivery Cost (5.3); a Fixed Cost Truck / Driver not found counts as 0; '-' when the Monthly Delivery Cost is '-'. "
                   "Bold, highlighted; tooltip shows the three amounts. Information only: not stored, the PR amount stays the Monthly "
                   "Delivery Cost (OP-16, OP-19). Can be hidden with Column."})
tr = next(x for x in it if x.get('name') == 'Total row')
tr['description'] = ("Label 'Total All LP (n)', n = trucking companies shown [CR 14-Dec-26, LP Total]: Σ Fixed Cost Truck, Σ Fixed Cost Driver, "
                     "Σ Delivery Cost (IDR/Day), Σ Monthly Delivery Cost, Σ Total (IDR/Month) of all trucking companies of the list "
                     "('-' rows count as 0). Mileage Cost and Working Days are not summed ('-').")
ex = next(x for x in it if x.get('name') == 'Export')
ex['description'] = ex['description'].replace("(incl. Fixed Cost Truck / Driver)", "(incl. Fixed Cost Truck / Driver and Total (IDR/Month) [CR 14-Dec-26, LP Total])")
op = d['operation']
b = next(x for x in op if x.get('type') == 'bullets' and any('Monthly Delivery Cost (IDR) = Delivery Cost' in s for s in x.get('items', [])))
k = next(j for j, s in enumerate(b['items']) if s.startswith('Monthly Delivery Cost (IDR) ='))
b['items'].insert(k + 1, "Total (IDR/Month) per trucking company (LP) = Fixed Cost Truck + Fixed Cost Driver + Monthly Delivery Cost; a fixed price "
                  "not found counts as 0; '-' when the Monthly Delivery Cost is '-'. Information only (OP-19). Total All LP row = Σ of each cost "
                  "column over all trucking companies of the list [CR 14-Dec-26, LP Total].")
b['items'] = [s.replace("Total QTY 23 × 22 = 506.", "Total QTY 23 × 22 = 506; Total (IDR/Month) 28,500,000 + 6,650,000 + 44,074,800 = 79,224,800.") for s in b['items']]
t = next(x for x in op if x.get('type') == 'table' and any(r[0] == 'OP-18' for r in x.get('rows', [])))
t['rows'].append(["OP-19", "[CR 14-Dec-26, LP Total] 'Total' per LP row: which costs are added (Fixed Cost Truck + Fixed Cost Driver + Monthly "
                  "Delivery Cost, or Monthly Delivery Cost only)? Is the Total part of the PR amount?",
                  "Total = Fixed Cost Truck + Fixed Cost Driver + Monthly Delivery Cost (all monthly costs of the LP); information only, the PR "
                  "amount (TOTAL_PRICE) stays the Monthly Delivery Cost."])
for s in d['screen_layout']:
    if s['image'].endswith('c02_staff_list.png'):
        s['caption'] = ("4. VPLD Staff after Create PR: all trucking companies, Fixed Cost Truck / Driver (information), Total (IDR/Month) per LP and "
                        "Total All LP row, PR Sequence, Total PR Cost (bundle) (HTML mock-up, CR 14-Dec-26)")
P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
print('ok')
