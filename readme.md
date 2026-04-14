Data Audit \& Matching Engine (D.A.M.E.)

a) Description

A Python-based Decision Engine designed for data validation and auditing. The system
processes input datasets against scraped web outputs, using a Weighted Scoring System,
Multi-Level Tie-Breaking, and Fuzzy String Matching to identify the most reliable
records that match among multiple candidates.

Disclaimer: This script is not an universal data cleaner. It is purpose-built to
operate within a specific ecosystem where the input and output
datasets follow a strict excel schema.

Changelog:

ver2.0
- Extended company name matching to also compare against company_legal_names 
  and company_commercial_names fields, improving resolution of subsidiaries 
  and brand variations (e.g. SFDC → Salesforce)
- Added QC_Flags column surfacing data quality issues per row: missing revenue, 
  modelled/estimated revenue, missing headcount, missing website, and suspicious 
  year founded values
- Added Summary sheet to the Excel output with a high-level breakdown of 
  Auto-Accept, Manual Review, and Rejected matches for faster manual client-facing review

ver1.0 
- Initial Release

b) Tech Stack

Python 3.x

Pandas: For data manipulation, grouping, and batch processing.

TheFuzz: Utilizes Levenshtein Distance and Token Set Ratio algorithms for
non-exact string matching.

XlsxWriter: Generates automated Excel reports with conditional formatting,
UI color-coding, and tiered shading.

Unicodedata \& Re: For advanced text normalization.

c) Scoring Tiers \& Matching Logic

The engine categorizes attributes into three importance tiers. This ensures that a match in
a critical field (like Company Name) outweighs multiple matches in low-priority fields
(like Street Number).

High Importance, 5 pts

input\_company\_name vs company\_name: Fuzzy Matching
Scoring: 5 pts (≥85%), 3 pts (≥70%), 1 pt (≥30%).

input\_main\_country vs main\_country: Normalized Exact Match

Medium Importance, 3 pts

input\_main\_region vs main\_region: Normalized Exact Match

input\_main\_city vs main\_city: Normalized Exact Match

generated\_business\_tags vs main\_industry: Word Intersection (1-word match)

Low Importance, 1 pt

input\_main\_postcode vs main\_postcode: Normalized Exact Match

input\_main\_street vs main\_street: Normalized Exact Match

input\_main\_street\_number vs main\_street\_number: Alphanumeric Comparison

1. Refined Fuzzy Matching (Company Names)

Used primarily for Company Names to handle suffixes (Inc, LLC, SRL) or brand variations.

Algorithm: token\_set\_ratio (ignores word order and repeated tokens).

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

Used for Industry Tags (generated\_business\_tags).

Logic: Splits strings into sets of individual words.

Threshold: If at least one common word (longer than 2 characters) exists in both fields,
it triggers a Tier 2 match (3 pts). This allows "Software Development" to successfully
match with "Global Tech/Software".

d) Advanced Decision Logic
Smart Tie-Breaking

When two candidates for the same input row achieve the same Total Score,
the engine applies a priority-based tie-breaker:

Primary: Highest p\_company score.

Secondary: Highest p\_country score.
This ensures that a candidate with a better name match is ranked higher than
one that matched on a low tier match like street names.

The "Safety Net" (Recall Guarantee)

The engine checks if a group of candidates contains at least one High or Medium Confidence
result.

If all candidates are low-confidence, the engine automatically "promotes" the 1st Ranked
(Highest) candidate to Medium Confidence (Manual Review).

This forces a human auditor to verify the best available option instead
of automatically rejecting the whole data.

e) Mathematical Logic: Why the 5-3-1 System?

Instead of a linear 3-2-1 system, the 5-3-1 weighting creates a "Quality Gap":

A match in Tier 1 (Company + Country = 10 pts) should be impossible to beat by
matching Tier 2 and Tier 3 attributes.

This creates a clear separation in the Total Score, making the Match\_Rating
(Highest to Lowest) statistically significant for automated decision-making.

f) UI \& Reporting

The final Excel output is designed for rapid human auditing:

Green (Auto-Accept): Perfect matches (Tier 1 ≥10 pts).

Yellow (Manual Review): Likely matches or "Safety Net" promotions.

Red (Reject/Low): Failed matches or extremely low similarity.

Tier Shading: Visual blue-to-grey gradients help auditors focus on high-priority
score columns first.

g) Requirements

To run the code you will need to run the following command with the necessary libraries:

pip install pandas thefuzz xlsxwriter openpyxl

