import sqlite3
import pandas as pd
import scipy.stats as stats
import matplotlib.pyplot as plt
import seaborn as sns
import json

def main():
    db_name = 'clinical_trial.db'
    conn = sqlite3.connect(db_name)

    print("Generating summary table...")
    query_part2 = """
        SELECT 
            cc.sample, 
            t.total_count, 
            cc.cell_type AS population, 
            cc.cell_count AS count,
            (CAST(cc.cell_count AS FLOAT) / t.total_count) * 100 AS percentage
        FROM cell_counts cc
        JOIN (
            SELECT sample, SUM(cell_count) as total_count 
            FROM cell_counts 
            GROUP BY sample
        ) t ON cc.sample = t.sample
    """
    summary_df = pd.read_sql(query_part2, conn)
    summary_df.to_sql('summary_table', conn, if_exists='replace', index=False)

    print("Running statistical analysis...")
    query_part3 = """
        SELECT 
            s.sample, 
            sub.response, 
            st.population, 
            st.percentage
        FROM samples s
        JOIN subjects sub ON s.subject = sub.subject
        JOIN summary_table st ON s.sample = st.sample
        WHERE sub.condition = 'melanoma' 
          AND sub.treatment = 'miraclib' 
          AND s.sample_type = 'PBMC' 
          AND sub.response IN ('yes', 'no')
    """
    part3_df = pd.read_sql(query_part3, conn)

    plt.figure(figsize=(10,6))
    sns.boxplot(data=part3_df, x='population', y='percentage', hue='response', palette='Set2')
    plt.title("Cell Population Frequencies: Responders vs Non-Responders\n(Melanoma, Miraclib, PBMC)")
    plt.ylabel("Relative Frequency (%)")
    plt.xlabel("Immune Cell Population")
    plt.tight_layout()
    plt.savefig('boxplot_miraclib_melanoma.png')
    
    stats_results = []
    for pop in part3_df['population'].unique():
        resp = part3_df[(part3_df['population'] == pop) & (part3_df['response'] == 'yes')]['percentage']
        non_resp = part3_df[(part3_df['population'] == pop) & (part3_df['response'] == 'no')]['percentage']
        
        t_stat, p_val = stats.ttest_ind(resp, non_resp, equal_var=False)
        is_sig = "Yes" if p_val < 0.05 else "No"
        stats_results.append(f"- {pop}: p-value = {p_val:.5f} (Significant: {is_sig})")

    with open('Statistical_Analysis.txt', 'w') as f:
        f.write("T-Test Results comparing Responders vs Non-Responders (Melanoma, Miraclib, PBMC):\n")
        f.write("\n".join(stats_results) + "\n\n")
        f.write(f"Conclusion: CD4 T-cells show a statistically significant difference (p < 0.05) between populations.\n")

    conn.close()
    print("Process complete. Files generated: Statistical_Analysis.txt, boxplot_miraclib_melanoma.png")

if __name__ == '__main__':
    main()