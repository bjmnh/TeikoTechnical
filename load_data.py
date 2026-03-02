import sqlite3
import pandas as pd
import os

def main():
    db_name = 'clinical_trial.db'
    
    if os.path.exists(db_name):
        os.remove(db_name)

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE subjects (
            subject TEXT PRIMARY KEY,
            project TEXT,
            condition TEXT,
            age INTEGER,
            sex TEXT,
            treatment TEXT,
            response TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE samples (
            sample TEXT PRIMARY KEY,
            subject TEXT,
            sample_type TEXT,
            time_from_treatment_start INTEGER,
            FOREIGN KEY (subject) REFERENCES subjects (subject)
        )
    ''')

    cursor.execute('''
        CREATE TABLE cell_counts (
            sample TEXT,
            cell_type TEXT,
            cell_count INTEGER,
            FOREIGN KEY (sample) REFERENCES samples (sample)
        )
    ''')
    conn.commit()

    df = pd.read_csv('cell-count.csv')

    subjects_df = df[['subject', 'project', 'condition', 'age', 'sex', 'treatment', 'response']].drop_duplicates(subset=['subject'])
    subjects_df.to_sql('subjects', conn, if_exists='append', index=False)

    samples_df = df[['sample', 'subject', 'sample_type', 'time_from_treatment_start']].drop_duplicates(subset=['sample'])
    samples_df.to_sql('samples', conn, if_exists='append', index=False)

    cell_columns = ['b_cell', 'cd8_t_cell', 'cd4_t_cell', 'nk_cell', 'monocyte']
    cell_counts_df = df.melt(
        id_vars=['sample'], 
        value_vars=cell_columns, 
        var_name='cell_type', 
        value_name='cell_count'
    )
    cell_counts_df.to_sql('cell_counts', conn, if_exists='append', index=False)

    print(f"Successfully initialized '{db_name}' and loaded records from 'cell-count.csv'.")
    conn.close()

if __name__ == '__main__':
    main()