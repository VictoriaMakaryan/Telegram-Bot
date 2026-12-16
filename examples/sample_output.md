# Precision, Recall, and F1 Score

ML undergraduates · 50 min · English

## Summary

Precision asks what fraction of predicted positives are correct. Recall asks what fraction of actual positives were found. F1 is their harmonic mean. [p10.1] [p13.1] [p16.1]

## Concepts

Predictions and labels → TP, FP and FN → precision and recall → F1

## Prerequisites

Basic understanding of classification tasks

## Objectives

Compute all three scores from counts. Explain which error changes each denominator.

## Lesson sequence

### 0–5 min · Opening
What is the difference between Precision and Recall?

### 5–18 min · Explanation
Draw a confusion matrix. Circle correct flags (TP), false alarms (FP) and misses (FN). Precision = TP / (TP + FP). Recall = TP / (TP + FN). F1 = 2TP / (2TP + FP + FN). Ask which denominator includes missed cases.

### 18–28 min · Example
Classroom example. A filter flags 10 messages, including 8 spam, and misses 4 spam. Precision = 8/10 = 80.0%. Recall = 8/12 = 66.7%. F1 = 16/22 = 72.7%.

### 28–45 min · Exercise
In pairs, score a second filter with 9 correct spam flags, 6 false alarms and 3 missed spam messages. Which filter catches more spam? Which better protects legitimate mail?

Answer. Precision = 9/15 = 60.0%. Recall = 9/12 = 75.0%. F1 = 18/27 = 66.7%. The second catches more spam. The first produces fewer false alarms on this same inbox.

### 45–50 min · Recap
Exit ticket. If only false alarms increase, which rate stays fixed? Recall, because TP and FN are unchanged.

## Web resources

1. [Precision and recall](https://en.wikipedia.org/wiki/Precision_and_recall) — Compare this definition with the lesson during recap. “In classification, precision and recall are performance metrics that apply to data retrieved from a collection, corpus or sample space”

2. [Evaluation measures (information retrieval)](https://en.wikipedia.org/wiki/Evaluation_measures_%28information_retrieval%29) — Compare this definition with the lesson during recap. “Evaluation measures for an information retrieval (IR) system assess how well an index, search engine, or database returns results from a collection of resources that satisfy a user's query”

3. [F-score](https://en.wikipedia.org/wiki/F-score) — Compare this definition with the lesson during recap. “In statistical analysis of binary classification and information retrieval systems, the F-score or F-measure is a measure of predictive performance”

## Slide evidence

- [p10.1] Precision, Recall, F1 score Precision is the ratio of the number of true positives (TP) to the sum of true positives and false positives (FP). It is also called the Positive Predic…

- [p13.1] Precision, Recall, F1 score The F1 score is the harmonic mean of Precision and Recall. It tries to find the balance between Precision and Recall. The formula for the F1 score is: F…

- [p16.1] Other measures Often it is usual to assess the classifier separately on positives and negatives True positive rate(also known as sensitivity, recall) is the proportion of positives…

## Email

Dear Instructor,

Attached is the lesson on classification metrics. It includes a worked spam-filter example, a paired exercise with answers and three readings.

Best regards,
Teaching Assistant