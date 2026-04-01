import pandas as pd
import re
import unicodedata
from thefuzz import fuzz

# --- CONFIGURATION ---
input_file = 'presales_data_sample.xlsx'
output_file = 'Audit_Decision_Engine_Final.xlsx'


# --- UTILS ---
def remove_accents(text):
    if not text or pd.isna(text): return ""
    return "".join(
        [c for c in unicodedata.normalize('NFKD', str(text)) if not unicodedata.combining(c)]).lower().strip()


def clean_hard(text):
    return re.sub(r'[^a-z0-9]', '', remove_accents(text))


def get_fuzzy_points_refined(val1, val2):
    if pd.isna(val1) or pd.isna(val2): return 0
    s1, s2 = str(val1).lower().strip(), str(val2).lower().strip()
    ratio = fuzz.token_set_ratio(s1, s2)
    if ratio >= 85: return 5
    if ratio >= 70: return 3
    if ratio >= 30: return 1
    return 0


def exact_match_points(val1, val2, points):
    v1, v2 = clean_hard(val1), clean_hard(val2)
    if not v1 or not v2: return 0
    return points if (v1 in v2 or v2 in v1) else 0


try:
    print("🚀 Running Audit Engine with Advanced Tie-Breaking Logic...")
    df = pd.read_excel(input_file)
    df.columns = [c.lower().strip() for c in df.columns]

    # --- 1. CALCULATE SCORES ---
    df['p_company'] = df.apply(lambda r: get_fuzzy_points_refined(r.get('input_company_name'), r.get('company_name')),
                               axis=1)
    df['p_country'] = df.apply(lambda r: exact_match_points(r.get('input_main_country'), r.get('main_country'), 5),
                               axis=1)
    df['p_region'] = df.apply(lambda r: exact_match_points(r.get('input_main_region'), r.get('main_region'), 3), axis=1)
    df['p_city'] = df.apply(lambda r: exact_match_points(r.get('input_main_city'), r.get('main_city'), 3), axis=1)


    def industry_score(r):
        s1 = set(re.findall(r'\w+', str(r.get('generated_business_tags', '')).lower()))
        s2 = set(re.findall(r'\w+', str(r.get('main_industry', '')).lower()))
        common = {w for w in s1 if len(w) > 2}.intersection(s2)
        return 3 if len(common) > 0 else 0


    df['p_industry'] = df.apply(industry_score, axis=1)

    df['p_postcode'] = df.apply(lambda r: exact_match_points(r.get('input_main_postcode'), r.get('main_postcode'), 1),
                                axis=1)
    df['p_street'] = df.apply(lambda r: exact_match_points(r.get('input_main_street'), r.get('main_street'), 1), axis=1)
    df['p_street_no'] = df.apply(
        lambda r: exact_match_points(r.get('input_main_street_number'), r.get('main_street_number'), 1), axis=1)

    scoring_cols = ['p_company', 'p_country', 'p_region', 'p_city', 'p_industry', 'p_postcode', 'p_street',
                    'p_street_no']
    df['total_score'] = df[scoring_cols].sum(axis=1)

    # --- 2. RANKING (REPARAT - TIE BREAKING) ---
    # Sortăm după:
    # 1. Row Key (Grupare)
    # 2. Total Score (Performanța generală)
    # 3. p_company (Dacă scorul e egal, cine are numele mai bun câștigă)
    # 4. p_country (Dacă și numele e egal, cine are țara mai bună câștigă)
    df = df.sort_values(
        by=['input_row_key', 'total_score', 'p_company', 'p_country'],
        ascending=[True, False, False, False]
    )

    df['rank_idx'] = df.groupby('input_row_key').cumcount()
    rank_labels = {0: '1. Highest', 1: '2. High', 2: '3. Medium', 3: '4. Low', 4: '5. Lowest'}
    df['Match_Rating'] = df['rank_idx'].map(rank_labels)


    # --- 3. INITIAL STATUS ---
    def classify_status(row):
        t1_sum = row['p_company'] + row['p_country']
        if row['Match_Rating'] == '1. Highest' and t1_sum >= 10:
            return "High Confidence (Auto-Accept)"
        if t1_sum >= 8:
            return "Medium Confidence (Manual Review)"
        if t1_sum == 0:
            return "Reject"
        return "Low Confidence (Verify)"


    df['Audit_Status'] = df.apply(classify_status, axis=1)

    # --- 4. SAFETY NET ---
    valid_statuses = ["High Confidence (Auto-Accept)", "Medium Confidence (Manual Review)"]
    keys_with_valid_match = set(df[df['Audit_Status'].isin(valid_statuses)]['input_row_key'])
    mask_upgrade = (df['Match_Rating'] == '1. Highest') & (~df['input_row_key'].isin(keys_with_valid_match))
    df.loc[mask_upgrade, 'Audit_Status'] = "Medium Confidence (Manual Review)"

    # --- 5. EXCEL GENERATION ---
    cols_audit = ['input_row_key', 'Audit_Status', 'Match_Rating', 'total_score'] + scoring_cols
    cols_rest = [c for c in df.columns if c not in cols_audit + ['rank_idx']]
    df_final = df[cols_audit + cols_rest]

    writer = pd.ExcelWriter(output_file, engine='xlsxwriter')
    df_final.to_excel(writer, index=False, sheet_name='Audit_Results')
    workbook = writer.book
    worksheet = writer.sheets['Audit_Results']

    # FORMATS
    f_green = workbook.add_format({'bg_color': '#C6EFCE', 'font_color': '#006100', 'bold': True})
    f_yellow = workbook.add_format({'bg_color': '#FFEB9C', 'font_color': '#9C6500'})
    f_red = workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'})
    f_blue1 = workbook.add_format({'bg_color': '#BDD7EE'})
    f_blue2 = workbook.add_format({'bg_color': '#DDEBF7'})
    f_grey = workbook.add_format({'bg_color': '#F2F2F2'})

    worksheet.conditional_format('B2:B50000',
                                 {'type': 'text', 'criteria': 'containing', 'value': 'Auto-Accept', 'format': f_green})
    worksheet.conditional_format('B2:B50000',
                                 {'type': 'text', 'criteria': 'containing', 'value': 'Review', 'format': f_yellow})
    worksheet.conditional_format('B2:B50000',
                                 {'type': 'text', 'criteria': 'containing', 'value': 'Reject', 'format': f_red})
    worksheet.conditional_format('B2:B50000',
                                 {'type': 'text', 'criteria': 'containing', 'value': 'Low Confidence', 'format': f_red})

    worksheet.set_column('E:F', None, f_blue1)
    worksheet.set_column('G:I', None, f_blue2)
    worksheet.set_column('J:L', None, f_grey)

    writer.close()
    print(f"✅ Audit Complete with Smart Sorting: {output_file}")

except Exception as e:
    print(f"❌ Error: {e}")