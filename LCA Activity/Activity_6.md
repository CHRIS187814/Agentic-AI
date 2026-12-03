# Activity 6: Reflection Questions

### 1. How is an AI agent different from a normal chatbot?

An AI agent can perform tasks by calling external functions and tools,
whereas a normal chatbot mainly responds to user queries with text. Our
Student Performance Agent can calculate averages, percentages, identify
weak subjects, and generate academic feedback.

### 2. How does the LLM decide which function to call?

The LLM understands the user's request and compares it with the
available function descriptions and parameters. It selects the most
suitable function based on the task.

### 3. Does the LLM execute Python functions directly?

No. The LLM does not directly execute Python code. It identifies the
required function and provides the necessary arguments. The Python
environment executes the function and returns the result to the LLM.

### 4. What happens if the LLM selects the wrong function?

If the LLM selects an incorrect function, the agent may produce an
inaccurate or irrelevant result. This can be reduced by providing clear
function descriptions, proper parameter definitions, and testing
different queries.

### 5. How does Semantic Kernel make functions reusable?

Semantic Kernel organizes functions into plugins, allowing them to be
reused across different tasks and applications. For example, calculation
functions can be reused whenever student performance needs to be
analysed.

### 6. What is the difference between Native Functions and Semantic Functions?

-   **Native Functions:** These are written using a programming language
    such as Python and perform specific operations, such as calculating
    averages and percentages.
-   **Semantic Functions:** These use natural-language prompts and an
    LLM to understand user requests, interpret information, and generate
    responses.

### 7. How can we improve the reliability of our AI agent?

We can improve reliability by:

-   Adding input validation.
-   Handling missing information.
-   Implementing exception handling.
-   Providing clear function descriptions.
-   Testing different scenarios.
-   Verifying calculation results.
-   Using Python functions for accurate mathematical operations.

### 8. What are the limitations of using a free API?

Free APIs may have limitations such as:

-   Restricted API requests.
-   Token and usage limits.
-   Slower response times during high demand.
-   Temporary service unavailability.
-   Possible limitations in function-calling accuracy.

These limitations can affect the performance and reliability of the AI
agent.

## Activity 6 Conclusion

Through this activity, I understood how an AI agent differs from a
normal chatbot and how an LLM interacts with Python functions using
Semantic Kernel. I also learned about native and semantic functions,
function selection, API limitations, and ways to improve agent
reliability.
