# Attribution for the third-party flight data

Thiago A. Rodrigues, Jay Patrikar, Arnav Choudhry, Jacob Feldgoise, Vaibhav Arcot, Aradhana Gahlaut, Sophia Lau, Brady Moon, Bastian Wagner, H Scott Matthews, Sebastian Scherer, Constantine Samaras. *Data Collected with Package Delivery Quadcopter Drone*. Carnegie Mellon University, 2021, version 1. https://doi.org/10.1184/R1/12683453.v1

The flight data are distributed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). See `raw/datacite` for the DOI metadata and `raw/2txt` for the original documentation. The data descriptor is at https://doi.org/10.1038/s41597-021-00930-x .

The binary copy used here came from a [public mirror at a fixed revision](https://github.com/zippermergegh/finalpaper/tree/90dfad6ae5b6de1cd071c597e45c8ba5fba0a539/data). We preserved the bytes of flights.zip, parameters.csv (local name 2parameters.csv) and README.txt (local name 2txt). The Git blob identities, ZIP contents and row counts were checked. We did not verify byte identity with a download from the DOI host. The three input URLs have keys 2flights.zip, 2parameters.csv and 2txt in evidence/download.json. Other URLs there document alternative retrieval sources.

We selected R1, derived local coordinates, crossing times, phase rates and timing ratios, computed prediction errors and propagated the empirical ratios to synthetic plans. These transformations and interpretations are ours. The dataset authors have no implied role in or endorsement of this analysis. The data attribution license above applies to the third-party data. It does not confer a license to the separate scheduling software.
