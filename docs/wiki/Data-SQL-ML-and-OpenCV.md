# Data, SQL, ML, and OpenCV

Follow the fifteen chapters of the parts Databases and Data Analysis and Machine Learning in the [curriculum map](Curriculum-and-Book-Map.md): tables and databases first, then analysis, then models. Start by recording which columns are missing, invalid, or duplicated. Then compare a query or model against a result you can explain by hand.

## Follow a measurement through the workbook

| Chapter | Experiment | Check your result |
| --- | --- | --- |
| `#csv` | Step through a line break inside quotes | The field keeps the line break |
| `#sql` | Move a two-row window from East to West | The first West total contains only West |
| `#sql-analytics` | Solve the tasks on real tables in the page | The checker compares your rows and not your text |
| `#db-engine` | Remove the index and run the same query | The plan changes from SEARCH to SCAN |
| `#db-tx` | Let two people book the last seat | Without a condition in the write, both get it |
| `#datascience` | Give two releases the same workload | The faster release regains its 10 ms advantage |
| `#stats` | Peek at a test every day and stop at the first success | False alarms rise far above five per cent |
| `#datamining` | Double both word counts | The vector grows and the cosine stays at one |
| `#opencv` | Open a square mask with and without a pinhole | With the hole, every possible 3 × 3 patch misses a pixel |
| `#ml` | Compare one vote with three at 30 °C | Two normal neighbours outvote one fault |
| `#ml-neural` | Train three neurons on a ring | The boundary becomes a triangle |

## Local tools

Use the book's offline exercises for the introductory examples. For the local examples, create a virtual environment in your own working directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install pandas opencv-python scikit-learn
python -c 'import pandas, cv2, sklearn, sqlite3'
```

The SQL labs need nothing: the page contains SQLite itself, compiled to WebAssembly. Python includes `sqlite3`. OpenCV imports as `cv2`, and scikit-learn imports as `sklearn`. Use the supplied examples and split training and evaluation data before fitting transformations or models.
