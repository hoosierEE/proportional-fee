""" python3 ../itemized.tsv

This assumes an itemized tab-separated-values file exists in the parent directory.

"""

import csv
from argparse import ArgumentParser, RawDescriptionHelpFormatter
from pathlib import Path
from typing import Any


def dsv(filename: Path, delimiter=",") -> list[list[str]]:
    with open(filename) as f:
        return list(csv.reader(f, delimiter=delimiter))


def match_titles(pricelist: dict[str, float], titles: str) -> list[str]:
    res = []
    while titles:
        for t in pricelist:
            if t in titles:
                res.append(t)
                titles = titles.replace(t, "", count=1)
                break
        else:
            break
    return res


def amend(ls: list[Any], idx: int, val: Any) -> list[Any]:
    assert 0 <= idx < len(ls), "index out of range"
    return ls[:idx] + [val] + ls[idx+1:]


def main(pricelist: dict[str, float], delim: str, filename: Path):
    ld = list(dsv(filename, delim))
    header = ld[0]
    amount = "Amount"
    net_ = "Net"
    fee_ = "Fee"
    offer_id = "Offer ID"
    offer_title = "Offer Title"
    i_a = header.index(amount)
    i_f = header.index(fee_)
    i_i = header.index(offer_id)
    i_n = header.index(net_)
    i_t = header.index(offer_title)
    dd = {x[0]:x[1:] for x in zip(*ld)}
    print(*header, sep=delim)
    for i, (amt, net, fe, ids, titles) in enumerate(
            zip(dd[amount],
                dd[net_],
                dd[fee_],
                dd[offer_id],
                dd[offer_title]),
            start=1):  # start=1 skips header
        ldi = ld[i]
        if "," in ids:
            famt = float(amt)
            ffe = float(fe)
            id_s = ids.split(",")
            title_list = match_titles(pricelist, titles)
            price_list = [pricelist[t] for t in title_list]
            assert sum(price_list) == famt, "sum(prices) != Amount"

            # compute proportional fee
            weighted_fee = [round(ffe*x/famt, 2) for x in price_list]
            fudge = round(sum(weighted_fee) - ffe, 2)
            max_i = weighted_fee.index(max(weighted_fee))

            # Rather than use fractions of a cent, give the remainder $0.01 back to the highest fee.
            # If there is a tie for max fee, refund only the first one.
            # This isn't fair, but it minimizes the unfairness somewhat.
            weighted_fee[max_i] -= fudge

            for amt, fee, oid, title in zip(price_list, weighted_fee, id_s, title_list):
                ldi = amend(ldi, i_i, oid)
                ldi = amend(ldi, i_t, title)
                ldi = amend(ldi, i_f, fee)
                ldi = amend(ldi, i_a, amt)
                ldi = amend(ldi, i_n, amt - fee)
                print(*ldi, sep=delim)
        else:
            print(*ldi, sep=delim)


if __name__ == "__main__":
    p = ArgumentParser(__doc__, formatter_class=RawDescriptionHelpFormatter)
    p.add_argument("itemized", type=Path, help="path to the itemized data file (.tsv)")
    args = p.parse_args()
    pl = dsv("list.tsv", "\t")[1:]
    pl_sort = sorted(pl, key=lambda x: -len(x[0]))
    pricelist = {k:float(v) for k,v in pl_sort}
    main(pricelist, "\t", args.itemized)
