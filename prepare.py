"""Сборка снимка из закреплённой версии открытых таблиц Gapminder."""
from pathlib import Path
import pandas as pd

VERSION = "1f82fd693b2cf3cdba4e55c1a3770350d01b6c30"
BASE = f"https://raw.githubusercontent.com/open-numbers/ddf--gapminder--fasttrack/{VERSION}"

def prepare(read=pd.read_csv):
    countries = read(f"{BASE}/ddf--entities--geo--country.csv")
    countries = countries.loc[countries.un_state.eq(True), ["country", "name", "world_4region"]]
    keys = ["country", "time"]
    panel = None
    for indicator in ["lex", "gdp_pcap", "pop"]:
        url = f"{BASE}/countries_etc_datapoints/ddf--datapoints--{indicator}--by--country--time.csv"
        series = read(url).query("1960 <= time <= 2023")
        panel = series if panel is None else panel.merge(series, on=keys, how="outer", validate="1:1")
    return panel.merge(countries, on="country", validate="m:1").sort_values(keys)

if __name__ == "__main__":
    path = Path(__file__).parent / "data/gapminder.csv.gz"
    path.parent.mkdir(exist_ok=True)
    prepare().to_csv(path, index=False, compression={"method": "gzip", "mtime": 0})
