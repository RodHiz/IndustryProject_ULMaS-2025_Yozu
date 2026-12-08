# Predicting Road Damage in Leeds

A probit model that estimates how likely a pothole repair job in Leeds is to get a FAIL result, using road length, speed limit, temperature and rainfall.

This is the data modelling part of a team project set by Yozu, a software company, for the University of Liverpool Maths School's Aspiring Mathematician Programme (2024-25). The team had 2 hours a week for 5 weeks and finished with a 10 minute pitch.

## The brief

Yozu asked us to find a set of weighted measures that predict road surface damage in Leeds, and to show how that could work in software that helps a council plan road repairs and budget. The deliverables were a data model, an executive summary, a user interface concept and the pitch. This repository only holds the model and its data.

## What the model does

The outcome is the council's recorded result for each repair job, PASS or FAIL. We treated FAIL as a sign the road was not in a safe, damage-free state. The inputs are:

- speed limit
- road length
- temperature
- rainfall
- speed limit multiplied by rainfall, as a rough stand-in for accident risk, because we had no accident or traffic data

## Results

The model fits 6,228 repair jobs from 2019 to 2024. 76.5% of them are PASS.

| Input | Coefficient | p-value |
|---|---|---|
| speed limit | 0.0120 | 0.001 |
| road length | 0.0003 | 0.051 |
| rainfall | 0.0304 | 0.063 |
| temperature | 0.0051 | 0.147 |
| speed limit x rainfall | -0.0002 | 0.700 |

Speed limit is the only input with a clear effect. The model as a whole explains very little (pseudo R² of 0.01). On rows it hadn't seen, it was right 77.5% of the time, which matches the 77.5% PASS share in those rows, so it does no better than guessing PASS every time. Its predicted chance of FAIL stays between about 2% and 32%.

This is a weak result, and that was expected. We did not get the data a good model needs. See the limits below.

![Predicted chance of FAIL](figures/predicted_fail_probability.png)

## Limits

- **Every row is already a reported pothole.** There are no roads without potholes in the data. The model separates PASS from FAIL among roads that already had one. It cannot say how likely a road is to get a pothole in the first place.
- **Too little data for machine learning.** A machine learning model needs many more rows and variables than we had, so we used a probit model.
- **Missing inputs.** The brief pointed to road condition scores (the Road Condition Indicator, measured by SCANNER survey vehicles), traffic volume, surface material and road age. We did not have these for Leeds.
- **No location for a third of the rows.** 2,078 of the 6,228 rows have an easting and northing of 0.
- **The line plot is a smoothed trend over report order**, not a map or a ranking of roads.

With the data we wanted, the next step would be a machine learning model using historic pothole data, weather (rainfall, temperature and freeze-thaw cycles), traffic (vehicle volume and share of HGVs), road attributes (surface material and age) and geography (elevation, slope, urban or rural).

## Running it

You need Python 3. From the repository root:

```bash
pip install -r requirements.txt
python probit_model.py
```

It prints the model summary and the held-out check, and saves two plots in `figures/`.

## Data

| File | What it is |
|---|---|
| `data/merged_data_final.csv` | The file the model reads. 6,228 repair jobs with result, speed limit, road length, urban or rural, temperature and rainfall. |
| `data/merged_data.csv` | An earlier, larger merge of pothole reports with road details, joined on street name. It has 453,375 rows for about 49,000 distinct reports, so many reports appear more than once. |
| `data/cleanedRoadData.csv` | Pothole reports joined to the road network on street name. |
| `data/leedsWeather.csv`, `data/leeds_weather_2.csv` | Daily Leeds temperature and rainfall from Visual Crossing, two exports with overlapping dates. |
| `raw_data/lcc_pothole_reports_data_mill.csv` | Leeds City Council pothole reports (about 66,000), from Data Mill North. |
| `raw_data/newCLEANnetwork.csv` | Leeds road network sections, with speed limit, length and urban or rural. |
| `raw_data/dft_rawcount_local_authority_id_63.csv` | Department for Transport traffic counts for Leeds. Not used in the final model. |
| `raw_data/local_authority_data_for_roads.csv` | Department for Transport road data by local authority, downloaded 29 January 2025. Not used in the final model. |
| `raw_data/leedsWeather.csv` | An earlier, shorter weather export with a conditions column. |

The team also built a SQL database of road factors for the project. It is not in this repository.

Check the licence of each source before reusing the data.

## Project documents

- [Executive summary](docs/executive_summary.pdf): one page, as written for the project.
- [Presentation slides](docs\Industry_Project_Yozu_slides.pdf): the team's slides for the pitch. I removed a draft notes slide and screenshots of emails with other people. Some slides describe more than this repository contains, including a Random Forest model that Hardy built. That code is not here. This repository holds the probit model.

## Credits

This was a team project with Hardy Chan, Isla Roberts and Caitlin Nield. I built the probit model, and did the literature review and research into other papers. That research covered how road damage has been scored before, including the Road Condition Indicator and the AASHTO equations.

Data sources: Leeds City Council (pothole reports and road network details), the Department for Transport, and Visual Crossing (weather).
