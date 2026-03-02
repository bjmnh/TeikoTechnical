
## Instructions to Run the Code

Run the following commands in the root directory:

1. **Install dependencies:**
```bash
make setup

```

*This installs all required Python packages (Pandas, SciPy, Matplotlib, Seaborn, and Streamlit) from `requirements.txt`.*

2. **Execute the data pipeline:**
```bash
make pipeline

```

*This command runs `load_data.py` (which initializes the SQLite database and loads the CSV data) followed by `analysis.py` (which calculates relative frequencies, runs statistical T-tests, outputs `Statistical_Analysis.txt`, and generates the boxplot).*

3. **Launch the interactive dashboard:**
```bash
make dashboard

```

*This starts a local Streamlit server. GitHub Codespaces should automatically prompt you to open the forwarded port (usually `http://localhost:8501`) in your browser.*

---

## Database Schema & Scalability Rationale

Instead of importing the flat `cell-count.csv` directly into a single table, the database was normalized into a relational schema consisting of three linked tables: `subjects`, `samples`, and `cell_counts`. 

Here is why:

After reviewing the data, I noticed that patient-level metadata was being reused across multiple samples. Instead of storing this information redundantly for each sample, I created a separate `subjects` table to hold unique patient records. The `samples` table then references the `subjects` table via a foreign key. This space optimization will be increasingly important as the dataset scales to hundreds of projects/thousands of samples. Furthermore, if a patient's metadata needs to be updated (e.g., correcting an age or treatment response), we only need to update one record in the `subjects` table, and all related samples will automatically reflect that change through the foreign key relationship.

Secondly, I noticed each cell population was originally represented as a separate column in the CSV. Taking into account scalability best practices and the need for total cell counts for the summary table, I transformed this wide format into a long format to create the `cell_counts` table. Each row now represents a single cell type count for a given sample, with columns for `sample`, `cell_type`, and `cell_count`. This `cell_counts`table then references the `samples` table via a foreign key. This will ensure that as new cell populations are added in future iterations of the trial, we can simply insert new rows without needing to alter the database schema.


### Schema Design

1. **`subjects`**: Contains patient-level metadata (`subject` [PK], `project`, `condition`, `age`, `sex`, `treatment`, `response`).
2. **`samples`**: Contains metadata about the specific biological sample/blood draw (`sample` [PK], `subject` [FK], `sample_type`, `time_from_treatment_start`).
3. **`cell_counts`**: Contains the flow cytometry readouts (`sample` [FK], `cell_type`, `cell_count`).

---

## Code Structure Overview

* **`load_data.py` (ETL Layer):** Handles the extraction of raw CSV data, transformation into normalized DataFrames, and loading into the SQLite database (`clinical_trial.db`). It safely overwrites the database if run multiple times.
* **`analysis.py` (Analytics Layer):** Connects to the initialized database to perform queries.
* It calculates relative frequencies and writes a `summary_table` directly back into the database.
* It utilizes `scipy.stats` for Welch's independent t-tests, saving results to `Statistical_Analysis.txt`, and `seaborn` to render and save the `boxplot_miraclib_melanoma.png` visualization.
* **`dashboard.py` (Presentation Layer):** A Streamlit application. It fetches the `summary_table` from SQLite and displays the generated assets (`.png` and `.txt`).

I designed it this way to match the requested structure of 'make setup', 'make pipeline', and 'make dashboard' commands. It follows a logical progression from data ingestion to analysis to presentation.
---

## Dashboard Link

When running in GitHub Codespaces, after executing `make dashboard`, you can access the live dashboard via the "Ports" tab or by clicking the pop-up notification.

If running locally, the dashboard is available at:
http://localhost:8501