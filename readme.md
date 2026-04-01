Data Audit & Matching Engine (D.A.M.E.)

a) Description

A Python-based Decision Engine designed for data validation and auditing. The system 
processes input datasets against scraped web outputs, using a Weighted Scoring System, 
Multi-Level Tie-Breaking, and Fuzzy String Matching to identify the most reliable 
records that match among multiple candidates.

Disclaimer: This script is not an universal data cleaner. It is purpose-built to 
operate within a specific ecosystem where the input and output 
datasets follow a strict excel schema.

b) Tech Stack

Python 3.x

Pandas: For data manipulation, grouping, and batch processing.

TheFuzz: Utilizes Levenshtein Distance and Token Set Ratio algorithms for 
non-exact string matching.

XlsxWriter: Generates automated Excel reports with conditional formatting, 
UI color-coding, and tiered shading.

Unicodedata & Re: For advanced text normalization.

c) Scoring Tiers & Matching Logic

The engine categorizes attributes into three importance tiers. This ensures that a match in 
a critical field (like Company Name) outweighs multiple matches in low-priority fields
(like Street Number).

High Importance, 5 pts

input_company_name vs company_name: Fuzzy Matching
Scoring: 5 pts (≥85%), 3 pts (≥70%), 1 pt (≥30%).

input_main_country vs main_country: Normalized Exact Match

Medium Importance, 3 pts

input_main_region vs main_region: Normalized Exact Match

input_main_city vs main_city: Normalized Exact Match

generated_business_tags vs main_industry: Word Intersection (1-word match)

Low Importance, 1 pt

input_main_postcode vs main_postcode: Normalized Exact Match

input_main_street vs main_street: Normalized Exact Match

input_main_street_number vs main_street_number: Alphanumeric Comparison

1. Refined Fuzzy Matching (Company Names)

Used primarily for Company Names to handle suffixes (Inc, LLC, SRL) or brand variations.

Algorithm: token_set_ratio (ignores word order and repeated tokens).

Tiered Scoring:

5 pts: Match ≥85% (Near Perfect).

3 pts: Match ≥70% (Strong Brand similarity).

1 pt: Match ≥30% (Partial/Weak match - captures one word similarities, in case manual 
verifing is needed for a row).

2. Normalized Exact Match (Location Data)

Used for Country, Region, City, and Street data to eliminate formatting inconsistencies.

Hard Cleaning Process:

Lowercase: Standardizes casing.

De-accenting: "București" → "Bucuresti".

Alphanumeric Filtering: Removes all special characters, spaces and punctuation 
(e.g., "alba-iulia!!!" → "albaiulia").

3. Word Intersection (The "1-Word" Rule)

Used for Industry Tags (generated_business_tags).

Logic: Splits strings into sets of individual words.

Threshold: If at least one common word (longer than 2 characters) exists in both fields, 
it triggers a Tier 2 match (3 pts). This allows "Software Development" to successfully 
match with "Global Tech/Software".

d) Advanced Decision Logic
Smart Tie-Breaking

When two candidates for the same input row achieve the same Total Score, 
the engine applies a priority-based tie-breaker:

Primary: Highest p_company score.

Secondary: Highest p_country score.
This ensures that a candidate with a better name match is ranked higher than 
one that matched on a low tier match like street names.

The "Safety Net" (Recall Guarantee)

The engine checks if a group of candidates contains at least one High or Medium Confidence 
result.

If all candidates are low-confidence, the engine automatically "promotes" the 1st Ranked 
(Highest) candidate to Medium Confidence (Manual Review).

This forces a human auditor to verify the best available option instead 
of automatically reject the whole data.

e) Mathematical Logic: Why the 5-3-1 System?

Instead of a linear 3-2-1 system, the 5-3-1 weighting creates a "Quality Gap":

A match in Tier 1 (Company + Country = 10 pts) is mathematically impossible to beat by
matching all Tier 2 and Tier 3 attributes combined.

This creates a clear separation in the Total Score, making the Match_Rating 
(Highest to Lowest) statistically significant for automated decision-making.

f) UI & Reporting

The final Excel output is designed for rapid human auditing:

Green (Auto-Accept): Perfect matches (Tier 1 ≥10 pts).

Yellow (Manual Review): Likely matches or "Safety Net" promotions.

Red (Reject/Low): Failed matches or extremely low similarity.

Tier Shading: Visual blue-to-grey gradients help auditors focus on high-priority 
score columns first.

g) Requirements

To run the code you will need to run the following command with the necessary libraries:

pip install pandas thefuzz xlsxwriter openpyxl