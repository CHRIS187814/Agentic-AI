# Activity 2: Identify and Describe a Real-World AI Agent

## Selected AI Agent: Smart Student Performance Agent

### 1. Problem Statement

Students often find it difficult to analyse their academic performance,
calculate their overall results, and identify the subjects in which they
need improvement. A Student Performance AI Agent can help by accepting
students' marks and performing these calculations automatically.

### 2. Objective

The objective of the Smart Student Performance Agent is to:

-   Accept student marks provided in natural language.
-   Calculate the average marks.
-   Calculate the overall percentage.
-   Identify the subject with the lowest marks.
-   Provide a clear summary of the student's performance and suggestions
    for improvement.

### 3. Main Functions

  -----------------------------------------------------------------------
  Function                            Purpose
  ----------------------------------- -----------------------------------
  `calculate_mean`                    Calculates the average marks across
                                      the supplied subjects.

  `identify_weak_subject`             Identifies the subject with the
                                      lowest marks.

  `calculate_percentage`              Calculates the student's overall
                                      percentage.
  -----------------------------------------------------------------------

### 4. Example Input

``` text
Analyse my performance:
Python: 85
Statistics: 65
Machine Learning: 90

Calculate my average and percentage,
and identify my weakest subject.
```

### 5. Example Output

``` text
Average marks: 80
Overall percentage: 80%
Weakest subject: Statistics (65 marks)
```

*This example assumes each subject is marked out of 100.*

### 6. Benefits

-   Saves time by automating routine calculations.
-   Helps students identify subjects that need more attention.
-   Makes academic results easier to understand.
-   Allows users to request analysis using natural language.

### 7. Conclusion

The Smart Student Performance Agent demonstrates how an AI agent can
combine natural-language understanding with Python functions to perform
useful academic tasks. It helps students interpret their marks and
identify areas for improvement.
