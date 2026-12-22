# Database

Reviews are stored in SQLite: one file on your own computer, `database/reviews.db`.
It is not in git. It is created by the cleaning step, so there is nothing to set up.

```
sources ──< businesses ──< products
                 │             │
                 ├──< reviews >┘
                 └──< collection_runs
```

| Table | One row is |
|---|---|
| `sources` | a review platform |
| `businesses` | a company on one platform, with its category |
| `products` | a product of a business |
| `reviews` | one cleaned review: rating, title, text, date, language, verified or not |
| `collection_runs` | what one collection run did for one business |

There is no users table on purpose. Names are personal data and are not needed to
learn sentiment.

| File | Job |
|---|---|
| `schema.sql` | The tables and their rules, such as "rating is 1 to 5" and "no review twice" |
| `db.py` | Opens the database and writes to it |

## Looking at the data
In VS Code, install the extension "SQLite Viewer" and click `reviews.db`. Or query it
from the repo root:

```bash
python -c "
from database.db import connect
for row in connect().execute('''
    SELECT category, COUNT(*), ROUND(AVG(rating), 2)
    FROM reviews JOIN businesses USING (business_id) GROUP BY category'''):
    print(*row)"
```

## Moving to PostgreSQL later
The design stays the same. What changes: `connect()` in `db.py`, `?` and `:name`
placeholders become `%s` and `%(name)s`, `INTEGER PRIMARY KEY` becomes
`GENERATED ALWAYS AS IDENTITY`, and new IDs are read with `RETURNING` instead of
`lastrowid`. A few checks in `data_cleaning/checks.sql` use SQLite functions.
