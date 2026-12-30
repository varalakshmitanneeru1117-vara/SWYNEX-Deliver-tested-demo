# SWYNEX Internship – Task 4
## Deliver Tested Demo

### 1. Project Overview
This project demonstrates a simulated document assistant using the supplied practice dataset. It retrieves relevant information, checks evidence support, provides citations, and abstains when input is empty or unsupported.

### 2. Tools Used
- Python 3
- Visual Studio Code
- CSV files
- JSON input

### 3. Input Files
- practice-data.csv
- data-dictionary.csv
- mock-input.json
- validation-template.csv

### 4. Implementation
The Python program:
- Reads the supplied practice dataset.
- Creates a separate working copy.
- Uses keyword matching to identify relevant records.
- Checks answer support using an evidence score.
- Provides document citations.
- Rejects empty and unsupported questions.
- Protects privacy by refusing private-record requests.

### 5. Output Files
- `working_copy.csv`
- `demo_results.csv`
- `validation_results.csv`
- `evaluation_log.txt`

### 6. Validation Results

| Test | Description | Result |
|---|---|---|
| T01 | Normal input | PASS |
| T02 | Empty input | PASS |
| T03 | Unsupported input | PASS |

### 7. Assumptions and Limitations
- The project uses only the supplied fictional practice data.
- Keyword matching is used instead of advanced semantic search.
- Evidence scoring is a simple word-overlap calculation.
- This is a simulated document assistant and does not connect to real accounts or production systems.

### 8. How to Run
1. Install Python 3.
2. Open the Task_4 folder in VS Code.
3. Run `python main.py` in the terminal.
4. Check the generated files in the output folder.

### 9. Conclusion
The simulated document assistant was executed successfully with 24 records. All three validation tests passed, and the output files were generated successfully.