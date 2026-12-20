"""Prepare daily merchandise totals from the archived UCI workbook."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parent
URL = 'https://archive.ics.uci.edu/static/public/352/online+retail.zip'
DIGEST = 'f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b'


def extract():
    archive = ROOT / '.cache/retail.zip'
    archive.parent.mkdir(exist_ok=True)
    if not archive.exists():
        with urlopen(URL, timeout=120) as response:
            archive.write_bytes(response.read())
    if sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Source changed. Review the archived release before refreshing.")
    with ZipFile(archive) as z:
        raw = pd.read_excel(BytesIO(z.read('Online Retail.xlsx')), engine='openpyxl')
    if len(raw) != 541909:
        raise ValueError('Unexpected transaction count')
    # Use positive prices and product-like codes. Keep signed quantities for returns.
    eligible = (raw.CustomerID.notna() & raw.UnitPrice.gt(0) & raw.Quantity.ne(0)
                & raw.StockCode.astype(str).str.fullmatch(r'[0-9]{5}[A-Za-z]*'))
    lines = raw[eligible].copy()
    lines['customer'] = lines.CustomerID.astype(int)
    lines['day'] = lines.InvoiceDate.dt.strftime('%Y-%m-%d')
    lines['amount'] = (lines.UnitPrice * lines.Quantity * 100).round().astype(int)
    lines['orders'] = lines.InvoiceNo.where(lines.Quantity > 0)
    day = lines.groupby(['customer', 'day'], as_index=False).agg(
        orders=('orders', 'nunique'), net_pence=('amount', 'sum'))
    print('Workbook rows, retained lines, customer-days', len(raw), len(lines), len(day))
    print('Total pence', day.net_pence.sum(), 'customers', day.customer.nunique())
    folder = ROOT / 'data'
    folder.mkdir(exist_ok=True)
    day.to_csv(folder / 'daily.csv', index=False, lineterminator='\n')


if __name__ == '__main__':
    extract()
