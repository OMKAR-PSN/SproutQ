# Synthetic Food Bank Network Dataset

Version 1.0.1 · Concept DOI [10.5281/zenodo.20558879](https://doi.org/10.5281/zenodo.20558879)

Each version of this dataset has its own DOI; this version's is shown on the
record page beside the version number. The concept DOI above is stable and
always resolves to the newest version, so it is the one to use when you mean
"this dataset" rather than "these exact files". Version 1.0.0 remains published
and citable.

A fully synthetic dataset describing a multi-stakeholder food bank network:
clients, partner pantries, grocery-store and residential donors, volunteers, an
inventory catalog, a year of donation events, simulated pickup, delivery and
volunteer-shift histories, fitted food-preference models, and driving-time
origin-destination matrices.

The data is modeled on the West Alabama Food Bank nine-county service area and
contains **no real individuals, addresses, or identifying information**.

## Start here

| If you want to | Read |
| --- | --- |
| Know what a column means | `DATA_DICTIONARY.md` (every table, column, type and join key) |
| Load the dictionary programmatically | `data_dictionary.csv` (one row per file and column) |
| Take everything in one download | `synthetic_foodbank_network_dataset_v1.0.1.zip` |
| Understand how the data was made | the Methods of the accompanying Data Descriptor, and the pipeline in the archive |

## Reading the tables

Everything tabular is Apache Parquet, which loads directly in pandas, polars,
DuckDB, R (arrow) and Spark.

```python
import pandas as pd
clients = pd.read_parquet("clients.parquet")
pantries = pd.read_parquet("pantries.parquet")
visits  = pd.read_parquet("client_pickup_history.parquet")
```

Entities join on `client_id`, `pantry_id`, `donor_id`, `volunteer_id`, `sku_id`
and `block_group_geoid`. The origin-destination matrices join through
`locations.parquet` on `latLongKey`, except the three `od_bg_to_bg_*` files,
which key on block-group GEOIDs directly. `DATA_DICTIONARY.md` has the full
join-key reference and worked join recipes.

## Two things that commonly trip people up

**Pantry utilization comes in two views.** The realized view is tabulated from
the simulated pickup history. The predicted view is a Huff-model forecast and
carries a `huff_` filename prefix here, because a Zenodo record is a flat
namespace and the two views share base names. They are complementary, not
competing, and `bg_pantry_visit_probabilities` genuinely has **different
columns** in each view. The dictionary tabulates both.

**A visit is a (client, pantry, date) triple**, not a line item. A client who
picks up six items on one trip is one visit, not six.

## Regenerating the data

The archive carries the full generation pipeline. Stages 1 and 3 consume
licensed inputs that are not redistributed (CoreLogic residential records and
Dewey Data visit flows; see `docs/data_provenance.md` in the archive), so
regeneration from a clean clone requires supplying those. The artifacts here are
fixed and checksummed, so they reproduce exactly without regeneration. All
randomized components use a fixed seed.

## Citing

Please cite the accompanying Data Descriptor (Nature Scientific Data, in
preparation; citation forthcoming). Until it appears, cite this dataset by DOI.
Use the version DOI for these exact files, or the concept DOI to refer to the
dataset generally.

## License

Data and documentation: CC-BY-4.0. Source code in the archive: MIT.

Funded under the U.S. National Science Foundation SHARING program (Award No.
2125600). Any opinions, findings, and conclusions or recommendations expressed
in this material are those of the authors and do not necessarily reflect the
views of the National Science Foundation.
