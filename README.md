# Hard Drive Failure Prediction

Data center teams can't look into every small error on thousands of drives. This
notebook builds a model that predicts which drives will fail in the next 30 days,
so a team can spend 5 checks a day on the riskiest ones.

## The problem

When a drive dies without warning, someone has to drop what they're doing to
replace it and restore its data. Drives report daily health readings, but a team
can't look into every small error across 18,500 drives.

This model scores each drive every day. I assume the team has time to check 5 new
drives a day, so the goal is to make those 5 checks count.

## Results

Tested on April and May 2026, with 5 checks a day:

| | PR-AUC | Failing drives caught | Checks that found one |
|---|---|---|---|
| Simple rule (SMART 187 errors rising) | 0.196 | 70 of 144 | 23% |
| **XGBoost** | **0.305** | **76 of 144** | **25%** |

Only about 1 in 500 rows comes before a failure, so a random model would have a
PR-AUC of about 0.002. The model beats the rule, but not by much, and the gap
could partly be luck.

## Data

[Backblaze Drive Stats](https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data),
July 2025 to June 2026. Each row is one drive on one day. I used one drive model,
the Seagate ST12000NM0008, because it reports all the main warning signs.

## Approach

- **Target:** does the drive fail in the next 30 days? I dropped rows where the
  answer isn't known yet.
- **Split:** by date, with 30-day gaps. Train on Jul to Dec, validate on Feb,
  test on Apr and May.
- **Features:** error counts, how much they changed over 7 and 30 days, age, and
  temperature.
- **Main finding:** drives with rising SMART 187 errors failed 14 times as often
  as drives with stable ones.
- **Models:** two simple rules, logistic regression, and XGBoost, with the last
  two tuned.

The full analysis and the reasons behind each choice are in `notebook.ipynb`.

## Files

| File | What it does |
|---|---|
| `notebook.ipynb` | EDA, features, models, and final test |
| `prepare_data.py` | Turns the raw zips into `data/drives.csv` |
| `features.py` | Feature code shared by training and the API |
| `train.py` | Trains the final model and saves `model.bin` |
| `predict.py` | API that scores one drive |
| `make_examples.py`, `examples.json` | Two real drives for testing |
| `test.py` | Sends the examples to the API |
| `Dockerfile`, `render.yaml` | Container and cloud setup |

## Setup

Built with Python 3.14.
```bash
git clone https://github.com/egodd/hard-drive-reliability
cd hard-drive-reliability
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

`model.bin` is included, so you don't need to download the data.

```bash
python predict.py
```

Then, in a second terminal with the environment activated:

```bash
python test.py
```

You can also try it in the browser at http://localhost:9696/docs.

## Train it yourself

This downloads about 6 GB. You don't need to unzip anything.

```bash
mkdir -p data
for q in Q3_2025 Q4_2025 Q1_2026 Q2_2026; do
  curl -fL -o data/data_$q.zip https://f001.backblazeb2.com/file/Backblaze-Hard-Drive-Data/data_$q.zip
done
python prepare_data.py
python train.py
```

## Docker

```bash
docker build -t drive-failure .
docker run -it --rm -p 9696:9696 drive-failure
```

Then run `python test.py` in a second terminal.

## Cloud deployment

The API runs on Render: https://drive-failure.onrender.com/docs

```bash
python test.py https://drive-failure.onrender.com
```

It's on a free plan that sleeps when idle, so the first request can take about a
minute.

![Test of the deployed API](images/cloud_test.png)

To deploy your own copy, fork this repo, then choose **New > Blueprint** in Render
and select it. The settings are in `render.yaml`.

## Limitations

- Covers one drive model only.
- The team's time and costs are my assumptions.
- I left out the last 30 days of drives that disappeared from the data, since
  their outcome is unknown. Real results may be slightly worse.

## Next steps

- Test on newer data
- Try a sequence model that reads each drive's last 30 days