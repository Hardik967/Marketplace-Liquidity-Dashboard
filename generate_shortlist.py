import pandas as pd
import numpy as np

jobs = pd.read_csv("data/postings.csv")

jobs = jobs[["job_id","applies"]]

jobs["applies"] = jobs["applies"].fillna(0)

records = []

for _, row in jobs.iterrows():

    applications = int(row["applies"])

    shortlisted = int(applications * 0.25)

    records.append(
        {
            "job_id": row["job_id"],
            "applications": applications,
            "shortlisted": shortlisted
        }
    )

pd.DataFrame(records).to_csv(
    "data/shortlisted.csv",
    index=False
)

print("shortlisted.csv generated")