"""Build the Excel-sized dataset for the retail media uplift project.

Source: The Complete Journey (84.51), shared as the CC0-licensed
`completejourney` package: https://github.com/bradleyboehmke/completejourney
Run:    pip install pandas pyreadr
        python prepare_data.py
Output: data/retail_media_data.csv and data/products.csv
"""
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd
import pyreadr

BASE = "https://github.com/bradleyboehmke/completejourney/raw/master/data/"
RAW, OUT = Path("data/raw"), Path("data")
FILES = ["transactions.rds", "promotions.rds", "products.rda"]
CATEGORY = "SOFT DRINKS"
WEEKS = range(2, 54)          # week 1 holds a single day, so it is dropped
N_STORES, N_PRODUCTS = 40, 25
KEY = ["product_id", "store_id", "week"]
PACKS = {
    "SFT DRNK 2 LITER BTL CARB INCL": "2L bottle",
    "SOFT DRINKS 12/18&15PK CAN CAR": "Can multipack",
    "SFT DRNK SNGL SRV BTL CARB (EX": "Single bottle",
    "SFT DRNK MLT-PK BTL CARB (EXCP": "Bottle multipack",
}


def load(name):
    path = RAW / name
    if not path.exists():
        print("Downloading", name)
        urlretrieve(BASE + name, path)
    return next(iter(pyreadr.read_r(str(path)).values()))


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    sales, promo, products = (load(f) for f in FILES)
    drinks = products[products.product_category == CATEGORY]
    sales = sales[sales.product_id.isin(drinks.product_id) & sales.week.isin(WEEKS)]
    promo = promo[promo.product_id.isin(drinks.product_id)].copy()
    for col in ["display_location", "mailer_location"]:
        promo[col] = promo[col].astype(str)

    # Biggest stores that have promotion records
    top = sales[sales.store_id.isin(promo.store_id)]
    stores = top.groupby("store_id").sales_value.sum().nlargest(N_STORES).index
    top = top[top.store_id.isin(stores)]

    # Best sellers that were on sale all year (no launches or delistings)
    span = top.groupby("product_id").week.agg(["min", "max"])
    all_year = span[(span["min"] <= 6) & (span["max"] >= 49)].index
    units = top[top.product_id.isin(all_year)].groupby("product_id").quantity.sum()
    chosen = units.nlargest(N_PRODUCTS).index

    # One row per product, store and week, INCLUDING weeks with zero sales
    grid = pd.MultiIndex.from_product([chosen, stores, WEEKS], names=KEY)
    df = (top.groupby(KEY)[["quantity", "sales_value", "retail_disc"]].sum()
          .reindex(grid, fill_value=0).reset_index())
    # Drop product/store pairs that never sold: probably not stocked there
    df = df[df.groupby(["product_id", "store_id"]).quantity.transform("sum") > 0]

    # Some rows list two display spots in one week: keep one so units don't double
    promo = (promo.sort_values(["display_location", "mailer_location"], ascending=False)
             .drop_duplicates(KEY))
    df = df.merge(promo, on=KEY, how="left")
    df[["display_location", "mailer_location"]] = (
        df[["display_location", "mailer_location"]].fillna("0"))

    # Average price cut that week, measured across every store in the data
    week = sales.groupby(["product_id", "week"])[["sales_value", "retail_disc"]].sum()
    week["price_cut_pct"] = (week.retail_disc / (week.sales_value + week.retail_disc)).round(4)
    df = df.merge(week[["price_cut_pct"]].reset_index(), on=["product_id", "week"], how="left")

    df["week_start"] = pd.Timestamp("2017-01-02") + pd.to_timedelta((df.week - 2) * 7, unit="D")
    df = df.rename(columns={"quantity": "units", "sales_value": "sales_usd",
                            "display_location": "display_code",
                            "mailer_location": "mailer_code"})
    df[["product_id", "store_id"]] = df[["product_id", "store_id"]].astype(int)
    df["units"] = df.units.astype(int)
    df["sales_usd"] = df.sales_usd.round(2)
    df = df[["week", "week_start", "store_id", "product_id", "units", "sales_usd",
             "display_code", "mailer_code", "price_cut_pct"]]
    df = df.sort_values(["week", "store_id", "product_id"])

    info = drinks[drinks.product_id.isin(chosen)].copy()
    info["product_id"] = info.product_id.astype(int)
    info["pack_type"] = info.product_type.map(PACKS)
    info = info.rename(columns={"brand": "brand_type"})
    info = info[["product_id", "manufacturer_id", "brand_type", "pack_type"]]

    df.to_csv(OUT / "retail_media_data.csv", index=False)
    info.sort_values("product_id").to_csv(OUT / "products.csv", index=False)
    print(f"{len(df):,} rows, {df.units.sum():,} units, ${df.sales_usd.sum():,.2f} sales")


if __name__ == "__main__":
    main()
