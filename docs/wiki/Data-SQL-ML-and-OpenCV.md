# Data, SQL, ML, and OpenCV

Follow the fifteen chapters of the parts Databases and Data Analysis and Machine Learning in the [curriculum map](Curriculum-and-Book-Map.md): tables and databases first, then analysis, then models. In Data Science, count missing records by group and check duplicates by keys before deleting anything. Then compare a query or model against a result you can explain by hand.

## Follow a measurement through the workbook

| Chapter | Experiment | Check your result |
| --- | --- | --- |
| `#csv` | Step through a quoted hall name that contains a line feed | The record keeps both lines of the name |
| `#sql` | Slide a two-row window from the last East row into West | The last East reading does not follow you into West |
| `#sql-analytics` | Solve the six questions from the operations desk | Any query that returns the same rows counts as correct |
| `#db-engine` | Give `events` an index and explain the same query | SCAN becomes SEARCH |
| `#db-tx` | Let two programs sell the last seat | Both read one free seat, both write zero, and both confirm |
| `#datascience` | Compare two server versions on mixed file sizes | A saves 10 ms on either size, yet the observed means reverse |
| `#stats` | Look at the data ten times and stop at the first good moment | The false alarms multiply |
| `#datamining` | Move the new log to (4, 2) | The square lies twice as far from the origin, and the cosine stays at one |
| `#ml` | Compare one vote with three at 30 °C | Two normal neighbours outvote one fault |
| `#opencv` | Open a square mask with and without a pinhole | With the hole, every possible 3 × 3 patch misses a pixel |
| `#ml-neural` | Train three neurons on a ring | The three neurons draw a triangle |

## Local tools

Use the book's offline exercises for the introductory examples. For the local examples, create a virtual environment in your own working directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install pandas opencv-python scikit-learn
python -c 'import pandas, cv2, sklearn, sqlite3'
```

The SQL labs need nothing: the page contains SQLite itself, compiled to WebAssembly. Python includes `sqlite3`. OpenCV imports as `cv2`, and scikit-learn imports as `sklearn`. Use the supplied examples and split training and evaluation data before fitting transformations or models.
