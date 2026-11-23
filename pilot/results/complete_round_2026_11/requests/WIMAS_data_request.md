# Getting the WIMAS water-right data: step by step

What Stage 2 needs that the public points-of-diversion table lacks: the **water right** each point of diversion
belongs to, the **place of use** of each right, and the **reported crop** in each year's water use report.

## Step 1. Find the right office (5 minutes)

The data live in the Water Rights Information System (WRIS) of the Kansas Department of Agriculture, Division of
Water Resources (KDA-DWR); WIMAS (KGS) is the public window onto it.

1. Open the KDA-DWR website in your browser (agriculture.ks.gov -> Divisions & Programs -> Division of Water
   Resources). Look for the **Water Use Program** or **Water Appropriation Program** contact, or a general data /
   GIS contact. The DWR main line is 785-564-6640.
2. Also find the **KORA (Kansas Open Records Act) request** page on the KDA site. A KORA request is the formal route
   if an informal data request is slow; agencies may charge a small fee for staff time.
3. Optional second route: the WIMAS help contact at the Kansas Geological Survey (link on
   https://geohydro.kgs.ku.edu/geohydro/wimas/). KGS builds WIMAS from WRIS and may hold the same tables.

## Step 2. Send the request (draft below)

Attach `study_counties_kansas.csv` (37 counties, FIPS and names). Adjust the signature and the purpose line.

> **Subject:** Data request: WRIS groundwater irrigation water rights and water use, 37 western Kansas counties,
> 2011-2023
>
> Dear Water Use Program staff,
>
> I am a graduate researcher at [university / department], studying how groundwater availability in the High
> Plains aquifer relates to irrigation water use and crop water use during drought. For research use only, I
> would like to request an extract from the Water Rights Information System for **groundwater water rights with
> irrigation use** in the 37 counties listed in the attached file, covering reporting years **2011-2023**:
>
> 1. **Water rights**: file number, status, priority date, source of supply, authorized quantity (acre-feet),
>    authorized rate (gpm), authorized acres, and any LEMA or IGUCA designation and its period.
> 2. **Points of diversion**: point-of-diversion ID (PDIV_ID, as in WIMAS), the file numbers it serves, location
>    (latitude/longitude or legal description).
> 3. **Places of use**: file number, legal description down to quarter-quarter section, authorized acres.
> 4. **Annual water use reports, 2011-2023**: file number, point(s) of diversion, year, acre-feet used, acres
>    irrigated, **crop code(s) and acres by crop**, and irrigation method, with the **crop-code table**.
>
> CSV, Excel or Access files are all fine, with a short description of the fields. If any part is easier to
> provide than the rest, the water use reports with crop and the file-number-to-point-of-diversion link are the
> most important. Please let me know of any fee or form required.
>
> Thank you,
> [name, position, institution, email, phone]

## Step 3. While you wait

- Nothing is blocked: the Stage 2 WIMAS part can run on points of diversion meanwhile (labelled as a departure),
  and be rerun with units by right and place of use when the extract arrives.
- The 50 hand checks (Stage 2) can use the public WIMAS query tool by hand: one water right at a time, the
  "Water Right Information Sheet" shows place of use, points of diversion and reported crop. That is normal manual
  use of the tool. I can prepare the list of 50 units and a sheet to fill in.

## Step 4. When the files arrive

Put them in `pilot test/downloaded_<date>/wimas_wris/` (do not edit them) and tell me. I will check the counts
(rights, points of diversion, years, missing crop codes) before using them, and record the source and date
received in the data sources list.
