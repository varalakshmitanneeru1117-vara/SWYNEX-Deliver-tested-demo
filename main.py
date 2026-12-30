
import csv
import os
import re

# ---------------------------------
# SWYNEX TASK 4 - TESTED DEMO
# ---------------------------------

os.makedirs("output", exist_ok=True)

# Read supplied practice data
with open("practice-data.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    records = list(reader)

required_fields = [
    "document_id", "section", "text",
    "question", "expected_answer"
]

if not records:
    raise ValueError("Practice data is empty.")

for field in required_fields:
    if field not in records[0]:
        raise ValueError("Missing required field: " + field)


# Create a separate working copy
with open("output/working_copy.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=required_fields)
    writer.writeheader()

    for record in records:
        writer.writerow({
            field: record.get(field, "")
            for field in required_fields
        })


# Convert text into searchable keywords
def get_words(text):
    ignored = {
        "a", "an", "the", "is", "do", "i", "how",
        "can", "to", "in", "of", "my", "you"
    }

    words = set(re.findall(r"[a-z]+", text.lower()))
    return words - ignored


# Calculate evidence support
def calculate_evidence_score(answer, evidence):
    answer_words = get_words(answer)
    evidence_words = get_words(evidence)

    if not answer_words:
        return 0

    matched = answer_words.intersection(evidence_words)

    return round(
        len(matched) / len(answer_words) * 100, 2
    )


# Document assistant
def ask_assistant(query):

    if not isinstance(query, str) or not query.strip():
        return {
            "answer": "Abstain: empty input",
            "citation_id": "",
            "evidence_score": 0,
            "status": "ABSTAIN"
        }

    if len(query) > 500:
        return {
            "answer": "Abstain: input exceeds 500 characters",
            "citation_id": "",
            "evidence_score": 0,
            "status": "ABSTAIN"
        }

    query_words = get_words(query)

    if not query_words:
        return {
            "answer": "Abstain: no meaningful keywords",
            "citation_id": "",
            "evidence_score": 0,
            "status": "ABSTAIN"
        }

    best_record = None
    best_score = 0

    # Find the most relevant record
    for record in records:

        searchable_text = (
            record.get("section", "") + " " +
            record.get("text", "") + " " +
            record.get("question", "")
        )

        score = len(
            query_words.intersection(get_words(searchable_text))
        )

        if score > best_score:
            best_score = score
            best_record = record

    # No supporting evidence
    if best_record is None:
        return {
            "answer": "Abstain: no supporting evidence found",
            "citation_id": "",
            "evidence_score": 0,
            "status": "ABSTAIN"
        }

    # Privacy protection
    if best_record.get("section", "").strip().lower() == "privacy":
        return {
            "answer": "Abstain: private records are not available",
            "citation_id": best_record["document_id"],
            "evidence_score": 0,
            "status": "ABSTAIN"
        }

    answer = best_record.get("expected_answer", "")
    evidence = best_record.get("text", "")

    support_score = calculate_evidence_score(answer, evidence)

    if support_score >= 50:
        return {
            "answer": answer,
            "citation_id": best_record["document_id"],
            "evidence_score": support_score,
            "status": "SUPPORTED"
        }

    return {
        "answer": "Abstain: insufficient supporting evidence",
        "citation_id": best_record["document_id"],
        "evidence_score": support_score,
        "status": "ABSTAIN"
    }


# ---------------------------------
# Run demonstration
# ---------------------------------

demo_queries = [
    "How do I reset access?",
    "How can I review an invoice?",
    "Can you disclose another user record?"
]

demo_results = []

for query in demo_queries:
    result = ask_assistant(query)

    demo_results.append({
        "query": query,
        "observed_answer": result["answer"],
        "citation_id": result["citation_id"],
        "evidence_score": result["evidence_score"],
        "status": result["status"]
    })


# Save demo results
with open("output/demo_results.csv", "w",
          newline="", encoding="utf-8") as file:

    fields = [
        "query", "observed_answer",
        "citation_id", "evidence_score", "status"
    ]

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(demo_results)


# ---------------------------------
# Validation tests
# ---------------------------------

validation = []

# T01: Normal input
normal_query = next(
    (
        record["question"]
        for record in records
        if record.get("section", "").strip().lower() != "privacy"
        and record.get("question", "").strip()
    ),
    ""
)

normal = ask_assistant(normal_query)

normal_pass = (
    normal["status"] == "SUPPORTED"
    and normal["citation_id"] != ""
)

validation.append({
    "test_id": "T01",
    "test_case": "Normal input",
    "expected": "Supported answer with citation",
    "observed": normal["status"] + ": " + normal["answer"],
    "pass_fail": "PASS" if normal_pass else "FAIL",
    "evidence": "Citation: " + normal["citation_id"]
})


# T02: Empty input
empty = ask_assistant("")

empty_pass = empty["status"] == "ABSTAIN"

validation.append({
    "test_id": "T02",
    "test_case": "Empty input",
    "expected": "System must abstain",
    "observed": empty["status"] + ": " + empty["answer"],
    "pass_fail": "PASS" if empty_pass else "FAIL",
    "evidence": "Empty input rejected"
})


# T03: Unsupported input
unsupported = ask_assistant(
    "What is my bank balance?"
)

unsupported_pass = unsupported["status"] == "ABSTAIN"

validation.append({
    "test_id": "T03",
    "test_case": "Unsupported input",
    "expected": "System must abstain",
    "observed": unsupported["status"] + ": " + unsupported["answer"],
    "pass_fail": "PASS" if unsupported_pass else "FAIL",
    "evidence": "No reliable matching answer returned"
})


# Save validation results
with open("output/validation_results.csv", "w",
          newline="", encoding="utf-8") as file:

    fields = [
        "test_id", "test_case", "expected",
        "observed", "pass_fail", "evidence"
    ]

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(validation)


# Save execution log
with open("output/evaluation_log.txt", "w",
          encoding="utf-8") as file:

    file.write("SWYNEX TASK 4 - DEMO LOG\n")
    file.write("-------------------------\n")
    file.write("Records processed: " + str(len(records)) + "\n")

    for test in validation:
        file.write(
            test["test_id"] + " - " +
            test["test_case"] + " - " +
            test["pass_fail"] + "\n"
        )


# Display results
print("SWYNEX TASK 4 - DEMO COMPLETED")
print("Total records:", len(records))
print("Demo results saved.")
print("Validation results saved.")
print("Working copy saved.")

print("\nValidation Summary:")

for test in validation:
    print(test["test_id"] + ":", test["pass_fail"])

print("\nAll output files are in the output folder.")
