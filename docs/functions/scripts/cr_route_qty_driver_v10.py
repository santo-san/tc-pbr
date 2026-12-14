"""CR 14-Dec-26 (user): Route Percentage gets a Qty Delivery (trip / day) column; Pricing Data gets a Fix Cost Driver component
(like the Fix Cost Truck); PR Creation detail = route x Qty Delivery (not set = 1), header x working days = monthly mileage cost.
UISS: Master Route Percentage 0.4, Master Price 0.4, PR Creation 0.8, PR Approval 0.7, PR Inquiry 0.7.
Usage: python3 cr_route_qty_driver_v10.py <repo> <screenshot dir>   (run once)"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uiss_paths import locate
R, SHOTS = sys.argv[1], sys.argv[2]
DATE, WHO, CR = '14-Dec-26', 'Susanto', '[CR 14-Dec-26]'


def edit(name, prev, rev, desc, fn, imgs=()):
    p = locate(name, R); s = json.load(open(p['src']))
    assert s['revisions'][-1]['revision'] == prev, f"{name}: expected {prev}, found {s['revisions'][-1]['revision']}"
    fn(s)
    d = os.path.join(p['src_dir'], 'img', name)
    for src, dst in imgs:
        shutil.copyfile(os.path.join(SHOTS, src), os.path.join(d, dst))
    s['revisions'].append({'revision': rev, 'author': WHO, 'date': DATE, 'reviewed_by': '', 'description': desc})
    s['header']['updated_date'], s['header']['updated_by'] = DATE, WHO
    json.dump(s, open(p['src'], 'w'), indent=1, ensure_ascii=False); print('patched', name, rev)


def item(name, source, field, typ, ln, io, control, desc, just='Left', initial='', req='N', fmt='', val=''):
    return {'name': name, 'source': source, 'field': field, 'type': typ, 'len': ln, 'io': io, 'control': control, 'justified': just,
            'initial': initial, 'required': req, 'format': fmt, 'validation': val, 'description': desc}


def find(lst, pred):
    return next(i for i, x in enumerate(lst) if pred(x))


def op(s, start):
    return next(o for o in s['operation'] if (o.get('text') or '').startswith(start))


def dbtable(s):
    return next(o for o in s['operation'] if o.get('type') == 'table' and o['columns'][0]['title'] == 'UI field / element')


def gaps(s):
    return next(o for o in s['operation'] if o.get('type') == 'bullets' and any(str(x).startswith('G-') for x in o['items']))


QTY_DB = 'DB: new column ielp.MS_ROUTE_HEADER.QTY_DELIVERY int NULL - existing logic kept, DCR-45 (no qty column on the route; MS_ROUTE_PERCENTAGE_HIST.ROUTE_TOTAL_CYCLE varchar(4) is the period history only).'


# ====================================================================== Master Route Percentage 0.4
def route(s):
    g = s['general']
    g['objective'].append('To maintain the Qty Delivery (number of trips per day) of each route, used by PR Creation to calculate the planned mileage cost (CR 14-Dec-26).')
    i = find(g['buttons'], lambda b: b['name'] == 'Percentage in list')
    g['buttons'].insert(i + 1, {'name': 'Qty Delivery in list', 'function': 'To change the Qty Delivery (trip / day) directly in the list.'})
    i = find(g['buttons'], lambda b: b['name'] == 'Percentage')
    g['buttons'].insert(i + 1, {'name': 'Qty Delivery', 'function': 'To key-in the Qty Delivery (trip / day) of the route; optional.'})
    for m in g['screen_modes']:
        for sec in m['sections']:
            b = sec['buttons']; new = {}
            for k, v in b.items():
                new[k] = v
                if k == 'Percentage': new['Qty Delivery'] = v
                if k == 'Percentage in list': new['Qty Delivery in list'] = v
            sec['buttons'] = new

    it = s['items']
    i = find(it, lambda r: r.get('name') == 'Percentage')
    it.insert(i + 1, item('Qty Delivery (Trip/Day)', 'ielp.MS_ROUTE_HEADER', 'QTY_DELIVERY (new - DCR-45)', 'Int', '3', 'I', 'Text box',
                          f'{CR} Number of deliveries (trips) per day on the route. Optional: empty = not set - PR Creation then uses 1 (RP-13). '
                          "Placeholder '1 (default when empty)'.\n" + QTY_DB, initial='Blank', fmt='ZZ9', val='Empty, or whole number 1 - 999 (msg 17)'))
    i = find(it, lambda r: r.get('name') == 'Percentage (%)')
    it.insert(i + 1, item('Qty Delivery (Trip/Day)', 'ielp.MS_ROUTE_HEADER', 'QTY_DELIVERY (new - DCR-45)', 'Int', '3', 'I/O', 'Text box in grid',
                          f"{CR} Editable in the list: saved on Enter / leaving the box (5.10). Empty shows the placeholder '1 (default)'.\n" + QTY_DB,
                          fmt='ZZ9', val='Same as Qty Delivery (msg 17)'))
    for r in it:
        if r.get('name') == 'Kolom':
            r['description'] = 'Show / hide columns (incl. Qty Delivery). Default hidden: Created By, Changed Dt.'

    o = op(s, "Route Entry in Add Mode")
    o['text'] = 'Route Entry in Add Mode: Route Code, Route Description and Distance blank; stops table empty; Percentage and Qty Delivery blank.'
    o = op(s, 'Edit loads stops and percentage')
    o['text'] = "Edit loads stops, percentage and Qty Delivery into Route Entry (title 'Route Entry - Edit {Code}'); Clear returns to Add Mode."
    b = next(o for o in s['operation'] if o.get('type') == 'bullets' and any(str(x).startswith('Step 4 - Total') for x in o['items']))
    k = b['items'].index(next(x for x in b['items'] if str(x).startswith('Step 4 - Total')))
    b['items'].insert(k + 1, f'Step 4b {CR} - Qty Delivery empty, or a whole number 1 - 999 (no. 17). Checked together with steps 1-4 (all errors shown at once).')
    o = op(s, 'PR creation splits the quantity')
    o['text'] = (f'{CR} PR Creation uses every active route (% > 0) with its Distance and Qty Delivery: Planned Cost = Distance x Qty Delivery x Price per KM; '
                 'a route without Qty Delivery counts as 1 trip per day (RP-13). The percentage is no longer used for the PR cost (PR Creation 5.3); '
                 'whether it still splits a quantity is TBD (OP-02).')
    j = find(s['operation'], lambda o: o.get('type') == 'page_break')   # after 5.9, before the Database Specification
    s['operation'][j:j] = [
        {'type': 'heading', 'text': f'5.10 Qty Delivery (RP-13) {CR}', 'level': 1},
        {'type': 'item', 'marker': 'a.', 'level': 2, 'text': "Route Entry field 'Qty Delivery (Trip/Day)' and list column of the same name (after Percentage). Optional; empty = not set."},
        {'type': 'item', 'marker': 'b.', 'level': 2, 'text': 'Valid value: whole number 1 - 999 (no. 17). In the list the value is saved on Enter / leaving the box; error: old value restored (no. 17); success: no. 12.'},
        {'type': 'item', 'marker': 'c.', 'level': 2, 'text': 'PR Creation: Qty Delivery not set = 1 trip per day (default). Qty Delivery is per route, the same for every trucking company (TBD, OP-07).'},
        {'type': 'table', 'level': 2, 'row_lines': 'all', 'columns': [{'title': 'Input', 'width': 10}, {'title': 'Result', 'width': 26}],
         'rows': [['(empty)', 'Saved as not set; PR Creation uses 1'], ['3', 'Saved; PR Creation uses 3'], ['0 / 1000 / 1.5 / abc', 'Error no. 17; not saved']]},
    ]
    t = dbtable(s)
    k = find(t['rows'], lambda r: r[0] == 'Percentage')
    t['rows'].insert(k + 1, ['Qty Delivery (Trip/Day)', 'TBD (new MS_ROUTE_HEADER.QTY_DELIVERY)', 'int', 'N', 'R/W', 'empty = not set (PR Creation uses 1)', 'Revised (DCR)'])
    gaps(s)['items'].append('G-MRP-04 Qty Delivery (CR 14-Dec-26): Existing logic kept: Qty Delivery (trips per day) per route, optional, default 1 in PR Creation (master-route-percentage.js checkQty / qtyOf). '
                            'DCR-45: ADD ielp.MS_ROUTE_HEADER.QTY_DELIVERY int NULL.')
    opq = next(o for o in s['operation'] if o.get('type') == 'table' and o['columns'][0]['title'] in ('No', 'No.') and any(r[0].startswith('OP-') for r in o['rows'])) \
        if any(o.get('type') == 'table' and o['columns'][0]['title'] in ('No', 'No.') for o in s['operation']) else None
    if opq is not None:
        opq['rows'].append(['OP-07', 'Qty Delivery: per route for all trucking companies, or per route and trucking company? Upper limit 999?', 'Per route, the same for every trucking company; 1 - 999; empty = 1 in PR Creation.'])
    else:
        tb = find(s['operation'], lambda o: o.get('type') == 'text' and o.get('text', '').startswith('TBD - Not confirmed'))
        s['operation'][tb + 1]['items'].append(f'{CR} OP-07 Qty Delivery per route for all trucking companies (assumed) or per route and trucking company; upper limit 999 (assumed).')

    for blk in s['data_map']['blocks']:
        d = blk['destination']
        if d['table'] == 'ielp.MS_ROUTE_HEADER' and d['operation'] == 'Insert':
            k = find(blk['mappings'], lambda m: m.get('dest_field') == 'ROUTE_PERCENTAGE_VALUE')
            blk['mappings'].insert(k + 1, {'source_field': 'Qty Delivery (Trip/Day)', 'dest_field': 'QTY_DELIVERY',
                                           'description': f'{CR} Whole number, NULL when empty [DCR: QTY_DELIVERY not in ielp.MS_ROUTE_HEADER - existing logic kept, DCR-45]'})
        if d['table'] == 'ielp.MS_ROUTE_HEADER' and d['description'] == 'Edit Mode - [Save]':
            blk['mappings'][0]['source_field'] = 'Route Code / Description / Distance / Percentage / Qty Delivery'
            blk['mappings'][0]['dest_field'] = 'ROUTE_PERCENTAGE_VALUE, QTY_DELIVERY (ROUTE_CODE / ROUTE_DESCR in MS_ROUTE_DETAIL; distance: no column)'
    s['data_map']['blocks'].append({'source': 'List', 'destination': {'table': 'ielp.MS_ROUTE_HEADER', 'operation': 'Update', 'description': 'Qty Delivery in list',
                                                                      'keys': [{'field': 'ROUTE_HEADER_ID', 'value': 'Route of the row'},
                                                                               {'field': 'VERSION (new column - DCR, existing logic kept)', 'value': 'Version loaded'}]},
                                    'mappings': [{'source_field': 'Qty Delivery (Trip/Day)', 'dest_field': 'QTY_DELIVERY',
                                                  'description': f'{CR} Whole number; NULL when cleared [DCR: QTY_DELIVERY not in ielp.MS_ROUTE_HEADER - existing logic kept, DCR-45]'},
                                                 {'dest_field': 'UPDATED_BY / UPDATED_DATE', 'description': 'Login user ID / server date'},
                                                 {'dest_field': 'VERSION (new column - DCR, existing logic kept)', 'description': 'VERSION + 1'}]})

    s['display_messages'].append({'group': f'Qty Delivery {CR}'})
    s['display_messages'].append({'event': 'Click [Save] / change Qty Delivery in list', 'cause': 'Not a whole number, < 1 or > 999 (RP-13)', 'type': 'Error', 'msg_id': 'TBD',
                                  'message': 'Qty Delivery must be a whole number from 1 to 999, or empty (PR Creation then uses 1).', 'action': 'Correct or clear the Qty Delivery'})
    for m in s['logging_messages']:
        if m['cause'] == 'Route updated':
            m['message'] = 'Route {Code} updated by {User}: percentage {old} -> {new}, Qty Delivery {old} -> {new}, stops {old} -> {new}.'
            m['event'] = 'Click [Save] (Edit) / change % or Qty Delivery in list'

    IMG = 'img/UISS_Screen_Master_Route_Percentage/'
    for c in s['screen_layout']:
        if c['image'].endswith('r01_initial.png'):
            c['caption'] = '2. Add Mode - initial display, with Qty Delivery field and column (HTML mock-up, CR 14-Dec-26)'
    s['screen_layout'] += [{'caption': '14. Edit Mode - Qty Delivery 0: message no. 17 (HTML mock-up, CR 14-Dec-26)', 'image': IMG + 'r13_qty_invalid.png'},
                           {'caption': "15. Qty Delivery saved; empty Qty Delivery shows '1 (default)' (HTML mock-up, CR 14-Dec-26)", 'image': IMG + 'r14_qty_saved.png'}]


edit('UISS_Screen_Master_Route_Percentage', '0.3', '0.4',
     f'{CR} New Qty Delivery (Trip/Day) per route: Route Entry field and editable list column (Item Desc), Save step 4b, Operation 5.10 (RP-13), '
     'message no. 17, Data Map QTY_DELIVERY (DCR-45, G-MRP-04), 5.7 PR Creation usage, OP-07, screenshots.', route,
     [('r01_initial.png', 'r01_initial.png'), ('r13_qty_invalid.png', 'r13_qty_invalid.png'), ('r14_qty_saved.png', 'r14_qty_saved.png')])


# ====================================================================== Master Price 0.4
def price(s):
    g = s['general']
    g['objective'][0] = 'To monitor the price data from eCatalogue per Logistic Partner (Trucking Company): Fix Cost Truck and Fix Cost Driver (Monthly Price) and Mileage (Price per KM).'
    DB = '\nDB: Existing logic kept (DCR-10) - component column PRICE_COMPONENT (FIX / DRV / KM) on ielp.MS_ROUTE_PRICE.'
    for r in s['items']:
        if r.get('name') == 'Component' and r['io'] == 'I':
            r['description'] = ("Options: 'Fix Cost Truck (Monthly Price)' = FIX, 'Fix Cost Driver (Monthly Price)' = DRV (CR 14-Dec-26), 'Mileage (Price per KM)' = KM. Blank = all." + DB)
        if r.get('name') == 'Component' and r['io'] == 'O':
            r['description'] = ("FIX -> 'Fix Cost Truck' badge (blue), DRV -> 'Fix Cost Driver' badge (green, CR 14-Dec-26), both with sub text 'Monthly Price'; "
                                "KM -> 'Mileage' badge with sub text 'Price per KM'." + DB)
        if r.get('name') == 'Price':
            r['description'] = r['description'].replace('Fix Cost = per month;', 'Fix Cost Truck / Fix Cost Driver = per month;')
        if r.get('name') == 'Periode':
            r['description'] = r['description'].replace('Mileage before Fix Cost,', 'Mileage, Fix Cost Truck, Fix Cost Driver,')
    o = op(s, 'Pricing Data List shows all price data')
    o['text'] = 'Pricing Data List shows all price data, sorted by Periode descending, then Mileage, Fix Cost Truck, Fix Cost Driver, then Trucking Company; 10 rows per page. No data: message no. 1.'
    o = op(s, 'Component: Fix Cost (Monthly Price)')
    o['text'] = f'Component: Fix Cost Truck (Monthly Price) = FIX, Fix Cost Driver (Monthly Price) = DRV {CR}, Mileage (Price per KM) = KM.'
    o = op(s, 'Meaning by component')
    o['text'] = ('Meaning by component: Fix Cost Truck = IDR per month (SPK GAD: truck / vehicle rental for one month); '
                 f'Fix Cost Driver = IDR per month (SPK GAD: driver for one month) {CR}; Mileage = IDR per KM (vehicle maintenance cost x actual KM).')
    b = next(o for o in s['operation'] if o.get('type') == 'bullets' and any(str(x).startswith('Exactly one valid price') for x in o['items']))
    b['items'].append(f'{CR} Fix Cost Truck and Fix Cost Driver are shown in PR Creation as information only (not part of the PR amount); a missing Fix Cost Driver does not block PR Creation.')
    t = dbtable(s)
    for r in t['rows']:
        if r[0] == 'Component (FIX / KM)':
            r[0], r[5] = 'Component (FIX / DRV / KM)', 'DCR-10: PRICE_COMPONENT'
    gi = gaps(s)['items']
    gi[0] = ('G-MPR-01 Price component: Existing logic kept: price components FIX (truck, per month), DRV (driver, per month, CR 14-Dec-26) and KM (per km) per partner and period '
             '(master-price.js). DCR-10: ADD ielp.MS_ROUTE_PRICE.PRICE_COMPONENT varchar(3) (FIX / DRV / KM).')
    tb = find(s['operation'], lambda o: o.get('type') == 'text' and o.get('text', '').startswith('TBD - Not confirmed'))
    if s['operation'][tb + 1].get('type') == 'bullets':
        s['operation'][tb + 1]['items'].append(f'{CR} eCatalogue material / feature that identifies the Fix Cost Driver price (ROUTE_PRICE_MAT_CODE / ROUTE_PRICE_MAT_FEATURE?).')
    s['data_map']['note'] = s['data_map']['note'] + ' Fix Cost Driver (DRV) comes from the same interface (material TBD, CR 14-Dec-26).'
    k = 0
    for m in s['display_messages']:
        if 'event' not in m: continue
        k += 1
        if k in (7, 8, 9):
            m['message'] = m['message'].replace('{Monthly Price | Price per KM}', '{Monthly Price | Fix Cost Driver (Monthly Price) | Price per KM}')
        if k == 7:
            m['action'] += '. Fix Cost Driver (CR 14-Dec-26): information only, PR Creation still calculates'
    IMG = 'img/UISS_Screen_Master_Price/'
    for c in s['screen_layout']:
        if c['image'].endswith('a01_initial.png'): c['caption'] = '2. Initial Mode - all price data: Mileage, Fix Cost Truck, Fix Cost Driver (HTML mock-up, CR 14-Dec-26)'
        if c['image'].endswith('a03_search_result.png'): c['caption'] = '4. Result Mode - Periode 202608 + PNJ: three components (HTML mock-up, CR 14-Dec-26)'
    s['screen_layout'].append({'caption': '9. Result Mode - Component Fix Cost Driver (HTML mock-up, CR 14-Dec-26)', 'image': IMG + 'a08_fix_cost_driver.png'})


edit('UISS_Screen_Master_Price', '0.3', '0.4',
     f"{CR} New price component Fix Cost Driver (DRV, Monthly Price) like the truck fix cost; 'Fix Cost' renamed 'Fix Cost Truck'. Objective, Item Desc Component (filter / grid), "
     'sort order, Operation 5.x, PR Monthly usage (information only), DCR-10 extended to FIX / DRV / KM, screenshots. Messages no. 7-9 also name the Fix Cost Driver.', price,
     [('a01_initial.png', 'a01_initial.png'), ('a03_search_result.png', 'a03_search_result.png'), ('a05_status_expired.png', 'a05_status_expired.png'), ('a08_fix_cost_driver.png', 'a08_fix_cost_driver.png')])


# ====================================================================== PR Creation 0.8
def prc(s):
    it = s['items']
    for r in it:
        n = r.get('name')
        if n == 'Fixed Cost (IDR/Month)':
            r['name'] = 'Fixed Cost Truck (IDR/Month)'
            r['description'] = ('Fix Cost Truck (Monthly Price, component FIX) of the trucking company and period: information only, not part of the Monthly Delivery Cost (OP-16); '
                                "'-' when not found (tooltip = reason).\nDB: ielp.MS_ROUTE_PRICE.ROUTE_PRICE_VALUE float NULL [Revised - existing logic kept, see DCR-10] PRICE_COMPONENT = FIX.")
        if n == 'Delivery Cost (IDR/Day)':
            r['description'] = 'Σ Planned Cost of the detail pop-up of the trucking company = Total Cost (IDR/Day) (5.3).'
        if n == 'Monthly Delivery Cost (IDR)':
            r['description'] = ('Delivery Cost (IDR/Day) × Working Days (5.3) = PR monthly mileage cost = PR amount of the trucking company. '
                                'Fixed Cost Truck / Driver are not added. The PR Amount column was removed.')
        if n == 'Total row':
            r['description'] = 'Σ Fixed Cost Truck, Σ Fixed Cost Driver, Σ Delivery Cost (IDR/Day), Σ Monthly Delivery Cost.'
        if n == 'Planned Cost (IDR)':
            r['description'] = f'{CR} Distance (Km) × Qty Delivery (Trip/Day) × Mileage Cost (IDR/Km). Replaces "Distance × Mileage Cost".'
        if n == 'Total Cost (row)':
            r['description'] = ("'Total Cost (IDR/Day)' = Σ Planned Cost of the routes = Delivery Cost (IDR/Day) of the List Summary; "
                                f'the Qty Delivery column shows Σ Qty Delivery (trips per day) {CR}.')
        if n == 'Export':
            r['description'] = ("Options 'List Summary (.xls)' (incl. Fixed Cost Truck / Driver) and 'Route Plan Detail (.xls)' "
                                f'(Route, Description, Distance, Qty Delivery, Mileage Cost, Planned Cost) {CR}.')
    i = find(it, lambda r: r.get('name') == 'Fixed Cost Truck (IDR/Month)')
    it.insert(i + 1, item('Fixed Cost Driver (IDR/Month)', 'ielp.MS_ROUTE_PRICE', 'ROUTE_PRICE_VALUE', 'Float', '-', 'O', 'Grid',
                          f"{CR} Fix Cost Driver (Monthly Price, component DRV, Master Price / Pricing Data) of the trucking company and period: information only like the "
                          "Fixed Cost Truck, not part of the Monthly Delivery Cost and not an abnormality; '-' when not found (tooltip = reason).\n"
                          'DB: ielp.MS_ROUTE_PRICE.ROUTE_PRICE_VALUE float NULL [Revised - existing logic kept, see DCR-10] PRICE_COMPONENT = DRV.', just='Right', req='', fmt='ZZZ,ZZZ,ZZ9'))
    i = find(it, lambda r: r.get('name') == 'Distance (Km)')
    it.insert(i + 1, item('Qty Delivery (Trip/Day)', 'ielp.MS_ROUTE_HEADER', 'QTY_DELIVERY (new - DCR-45)', 'Int', '3', 'O', 'Label',
                          f"{CR} Qty Delivery of the route in Master Route Percentage. Not set: 1 with the grey mark '(default)' (tooltip: 'Qty Delivery not set in Master "
                          "Route Percentage: default 1').\nDB: new column ielp.MS_ROUTE_HEADER.QTY_DELIVERY int NULL - DCR-45.", just='Center', fmt='ZZ9'))

    t = next(o for o in s['operation'] if o.get('type') == 'table' and o['columns'][0]['title'] == 'Data')
    for r in t['rows']:
        if r[0] == 'Fixed Cost': r[0], r[1], r[2] = 'Fixed Cost Truck', 'E-Catalogue (Master Price) FIX', 'Same lookup; information only (OP-16)'
        if r[0] == 'Routes': r[2] = 'Active routes, % > 0, distance Km, Qty Delivery (not set = 1)'
        if r[0] == 'Order Sharing': r[2] = 'Defines the list of trucking companies paid By Resources (OP-11) and the sharing %; not part of the cost'
    k = find(t['rows'], lambda r: r[0] == 'Fixed Cost Truck')
    t['rows'].insert(k + 1, ['Fixed Cost Driver', 'E-Catalogue (Master Price) DRV', f'Same lookup; information only, not found = \'-\' (no abnormality) {CR}'])

    b = next(o for o in s['operation'] if o.get('type') == 'bullets' and any(str(x).startswith('Number of Orders (route, per day)') for x in o['items']))
    b['items'] = [
        f'Qty Delivery (route, trips per day) = Qty Delivery of the route in Master Route Percentage; route without Qty Delivery = 1 (default) {CR}.',
        f'Planned Cost (route) = Distance (Km) × Qty Delivery × Mileage Cost (IDR/Km) {CR}.',
        'Total Cost = Σ Planned Cost of the routes; shown as the Total Cost row of the pop-up (with Σ Qty Delivery).',
        'Delivery Cost (IDR/Day) = Total Cost.',
        'Monthly Delivery Cost (IDR) = Delivery Cost (IDR/Day) × Working Days = PR monthly mileage cost = PR amount of the trucking company (Fixed Cost Truck / Driver not added, OP-16).',
        'PR quantity (TOTAL_TRIP) = Σ Qty Delivery of the new routes × Working Days. The route percentage and the Order Sharing are not part of the cost.',
        'Example DNX, December 2026: DPCMR_CYKRW 57 Km × 3 × 2,700 = 461,700; D1_S1_D3 (Qty Delivery not set) 18 Km × 1 × 2,700 = 48,600; '
        'Total Cost = Σ Distance × Qty of the 11 routes (742 Km) × 2,700 = 2,003,400 = Delivery Cost / day; Monthly Delivery Cost 2,003,400 × 22 = 44,074,800; Total QTY 23 × 22 = 506.',
    ]
    o = op(s, 'No header information. Table: Route, Distance (Km), Planned Cost (IDR)')
    o['text'] = ('No header information. Table: Route, Distance (Km), Qty Delivery (Trip/Day), Planned Cost (IDR), then the Total Cost (IDR/Day) row (= Delivery Cost of the List Summary, '
                 f"with Σ Qty Delivery). Qty Delivery not set in Master Route Percentage: '1 (default)' {CR}. Route Percentage and Number of Orders are not shown; "
                 'Total Cost = Σ Planned Cost (5.3). Data from Master Route Percentage. Sticky header / footer; scrolls.')
    opt = next(o for o in s['operation'] if o.get('type') == 'table' and o['columns'][0]['title'] == 'No' and any(r[0] == 'OP-14' for r in o['rows']))
    for r in opt['rows']:
        if r[0] == 'OP-14':
            r[2] = f'Decided by user review 26-Nov-26 and {CR}: Total Cost = Σ Planned Cost = Σ Distance × Qty Delivery × Mileage Cost; Number of Orders not shown and not part of the cost.'
    opt['rows'].append(['OP-17', f'{CR} Qty Delivery is per route (Master Route Percentage), so every trucking company gets the same trips and quantity per route. '
                                 'Should the Qty Delivery be split over the trucking companies (e.g. by Order Sharing) or kept per trucking company?',
                        'Same Qty Delivery for every trucking company (as requested); route without Qty Delivery = 1.'])
    opt['rows'].append(['OP-18', f'{CR} Fixed Cost Driver: information only like the Fixed Cost Truck, or part of a (future) Fixed Cost PR?', 'Information only; not stored in the PR.'])
    dt = dbtable(s)
    for r in dt['rows']:
        if r[0] == 'Mileage / Fixed cost price': r[0], r[5] = 'Mileage / Fixed Cost Truck / Fixed Cost Driver price', 'PRICE_COMPONENT KM / FIX / DRV (DCR-10)'
    k = find(dt['rows'], lambda r: r[0] == 'Distance (Km)')
    dt['rows'].insert(k + 1, ['Qty Delivery (Trip/Day)', 'TBD (new MS_ROUTE_HEADER.QTY_DELIVERY)', 'int', 'N', 'R', 'NULL = 1 (default)', 'Revised (DCR)'])
    gaps(s)['items'].append('G-MRP-04 Qty Delivery (CR 14-Dec-26): read from the route (DCR-45: ADD ielp.MS_ROUTE_HEADER.QTY_DELIVERY int NULL); NULL = 1.')

    for blk in s['data_map']['blocks']:
        for m in blk['mappings']:
            if m.get('dest_field') == 'TOTAL_TRIP': m['description'] = f'Σ Qty Delivery of the new routes × Working Days {CR}'
            if m.get('dest_field') == 'TOTAL_ORDER_SHARING' and blk['destination']['table'] == 'ielp.CRITERIA_SCORE_DETAIL_ROUTE':
                m['source_field'], m['description'] = 'Qty Delivery', f'Qty Delivery (trips per day) of the route, not set = 1 - TBD (column meaning not confirmed) {CR}'
            if m.get('dest_field') == 'ROUTE_QTY': m['description'] = f'Qty Delivery × Working Days - TBD {CR}'
            if m.get('dest_field') == 'TOTAL_PRICE_ALL': m['description'] = f'Planned Cost of the route = Distance × Qty Delivery × Mileage Cost (IDR/Day; Total Cost = Σ Planned Cost) - TBD {CR}'
            if m.get('source_field') == 'Number of Orders': m['source_field'] = 'Qty Delivery'

    for c in s['screen_layout']:
        if c['image'].endswith('c02_staff_list.png'):
            c['caption'] = '4. VPLD Staff after Create PR: all trucking companies, Fixed Cost Truck / Driver (information), PR Sequence, Total PR Cost (bundle) (HTML mock-up, CR 14-Dec-26)'
        if c['image'].endswith('c03_detail.png'):
            c['caption'] = "5. PR Detail pop-up - read only: Route, Distance, Qty Delivery ('(default)' = not set), Planned Cost, Total Cost (IDR/Day) row (HTML mock-up, CR 14-Dec-26)"
        if c['image'].endswith('c11_inquiry_detail.png'):
            c['caption'] = '11. Submitted PR in PR Inquiry - detail with Qty Delivery and bundle (HTML mock-up, CR 14-Dec-26)'


edit('UISS_Screen_PR_Creation', '0.7', '0.8',
     f'{CR} Detail from Master Route Percentage × Qty Delivery (not set = 1): Planned Cost = Distance × Qty Delivery × Mileage Cost, new detail column Qty Delivery; '
     'Monthly Delivery Cost = Delivery Cost × Working Days (PR monthly mileage cost); TOTAL_TRIP = Σ Qty Delivery × Working Days. '
     "List column 'Fixed Cost' renamed 'Fixed Cost Truck', new column 'Fixed Cost Driver' (information only). Item Desc, 5.2 / 5.3 / 5.7, Data Map, OP-14, OP-17, OP-18, screenshots.",
     prc, [(f, f) for f in ['c01_ip_view_only.png', 'c02_staff_list.png', 'c03_detail.png', 'c04_submit_confirm.png', 'c06_submitted.png', 'c07_abnormal_blocked.png',
                             'c11_inquiry_detail.png', 'c12_submit_blocked.png']])


# ====================================================================== PR Approval / PR Inquiry 0.7
def monthly(pref):
    def f(s):
        for r in s['items']:
            if r.get('name') == 'Route-based PR from PR Creation (bundle): columns':
                r['description'] = (f'{CR} Route, Distance (Km), Qty Delivery (Trip/Day) - not set in Master Route Percentage = 1 (default), Mileage Cost (IDR/Km), '
                                    'Planned Cost (IDR/Day) = Distance × Qty Delivery × Mileage Cost. Route Percentage and Number of Orders are no longer shown. CSV download: same columns.')
            if r.get('name') == 'Route-based PR from PR Creation (bundle): footer':
                r['description'] = ("'Delivery Cost: IDR x / day × n working days', Total QTY = Σ Qty Delivery × working days, 'Total PR Cost (Monthly Delivery Cost)'. "
                                    "Info line: PR type, PR Sequence, 'Bundle MM/YYYY-n: {trucking companies} (approved / rejected together)', working days, next process.")
        o = op(s, 'Route-based PR from PR Creation (bundle')
        o['text'] = (f'Route-based PR from PR Creation (bundle) {CR}: per route Distance, Qty Delivery (trips per day, not set = 1), Mileage Cost and Planned Cost = Distance × '
                     'Qty Delivery × Mileage Cost (Σ = Delivery Cost); footer Delivery Cost × Working Days = Total PR Cost, Total QTY = Σ Qty Delivery × Working Days. '
                     'The info line names the trucking companies of the bundle.')
        for c in s['screen_layout']:
            if c['image'].endswith('_05_bundle_detail.png'):
                c['caption'] = 'Detail of a PR from PR Creation: bundle info line, Qty Delivery and Planned Cost columns (HTML mock-up, CR 14-Dec-26)'
            if c['image'].endswith('_07_bundle_selected.png'):
                c['caption'] = 'PR bundle: ticking one PR ticks all 5 PR of the bundle; amounts with Qty Delivery (HTML mock-up, CR 14-Dec-26)'
    return f


edit('UISS_Screen_PR_Approval', '0.6', '0.7',
     f'{CR} PR Creation detail: route columns Distance, Qty Delivery (not set = 1), Mileage Cost, Planned Cost = Distance × Qty Delivery × Mileage Cost; '
     'Total QTY = Σ Qty Delivery × working days; screenshots of the bundle retaken.', monthly('pra'),
     [('c09_approval_bundle_list.png', 'pra_07_bundle_selected.png'), ('c10_approval_bundle_confirm.png', 'pra_08_bundle_confirm.png')])
edit('UISS_Screen_PR_Inquiry', '0.6', '0.7',
     f'{CR} PR Creation detail: route columns Distance, Qty Delivery (not set = 1), Mileage Cost, Planned Cost = Distance × Qty Delivery × Mileage Cost; '
     'Total QTY = Σ Qty Delivery × working days; screenshot retaken.', monthly('pri'), [('c11_inquiry_detail.png', 'pri_05_bundle_detail.png')])
