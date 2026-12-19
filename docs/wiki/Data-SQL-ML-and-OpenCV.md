# Data, SQL, ML, and OpenCV

Follow the six chapters in the [curriculum map](Curriculum-and-Book-Map.md) from CSV through SQL, data science, data mining, OpenCV, and machine learning. Start by recording which columns are missing, invalid, or duplicated. Then compare a query or model against a result you can explain by hand.

## Follow a measurement through the workbook

| Chapter | Experiment | Check your result |
| --- | --- | --- |
| `#csv` | Step through a line break inside quotes | The field keeps the line break |
| `#sql` | Move a two-row window from East to West | The first West total contains only West |
| `#datascience` | Give two releases the same workload | The faster release regains its 10 ms advantage |
| `#datamining` | Double both word counts | The vector grows and the cosine stays at one |
| `#opencv` | Open a square mask with and without a pinhole | With the hole, every possible 3 × 3 patch misses a pixel |
| `#ml` | Compare one vote with three at 30 °C | Two normal neighbours outvote one fault |

## Local tools

Use the book's offline exercises for the introductory examples. For the local examples, create a virtual environment in your own working directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install pandas opencv-python scikit-learn
python -c 'import pandas, cv2, sklearn, sqlite3'
```

Python includes `sqlite3`. OpenCV imports as `cv2`, and scikit-learn imports as `sklearn`. Use the supplied examples and split training and evaluation data before fitting transformations or models.
