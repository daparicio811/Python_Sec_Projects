# Flask: Lightweight web framework for creating the web server and handling HTTP requests
# Pandas: Efficient library for reading Excel files and manipulating tabular data
# difflib: Built-in Python library for fuzzy string matching to find similar questions
from flask import Flask, render_template_string, request
import pandas as pd
from difflib import get_close_matches

# Create a Flask application instance
app = Flask(__name__)

# HTML template - this is the webpage structure that will be displayed to users
# *** CHANGED: Added textarea for multiple questions and updated styling ***
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Q&A System</title>
    <style>
        /* CSS styles to make the page look nice */
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .input-group {
            margin: 20px 0;
        }
        input[type="text"] {
            width: 100%;
            padding: 12px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
        }
        /* *** NEW: Styling for the textarea where multiple questions can be entered *** */
        textarea {
            width: 100%;
            padding: 12px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
            min-height: 120px;
            resize: vertical;
        }
        button {
            width: 100%;
            padding: 12px;
            font-size: 16px;
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            margin-top: 10px;
        }
        button:hover {
            background-color: #45a049;
        }
        /* *** NEW: Styling for tabs to switch between single and multiple question modes *** */
        .tabs {
            display: flex;
            margin-bottom: 20px;
            border-bottom: 2px solid #ddd;
        }
        .tab {
            flex: 1;
            padding: 12px;
            text-align: center;
            cursor: pointer;
            background-color: #f0f0f0;
            border: none;
            font-size: 16px;
        }
        .tab.active {
            background-color: #4CAF50;
            color: white;
        }
        .tab-content {
            display: none;
        }
        .tab-content.active {
            display: block;
        }
        .answer-box {
            margin-top: 20px;
            padding: 15px;
            background-color: #e8f5e9;
            border-left: 4px solid #4CAF50;
            border-radius: 5px;
        }
        .error {
            background-color: #ffebee;
            border-left: 4px solid #f44336;
        }
        /* *** NEW: Styling for individual Q&A results when processing multiple questions *** */
        .qa-result {
            margin-bottom: 15px;
            padding: 15px;
            background-color: #f9f9f9;
            border-left: 4px solid #2196F3;
            border-radius: 5px;
        }
        .qa-result .question {
            font-weight: bold;
            color: #2196F3;
            margin-bottom: 8px;
        }
        .qa-result .answer {
            color: #333;
        }
        .qa-result.no-answer {
            border-left-color: #ff9800;
            background-color: #fff3e0;
        }
        /* *** NEW: Styling for helpful instruction text *** */
        .instruction {
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }
    </style>
    <script>
        /* *** UPDATED: JavaScript function to switch between tabs and remember active tab *** */
        function switchTab(tabName) {
            // Hide all tab contents
            var contents = document.getElementsByClassName('tab-content');
            for (var i = 0; i < contents.length; i++) {
             contents[i].classList.remove('active');
            }
        
            // Remove active class from all tabs
            var tabs = document.getElementsByClassName('tab');
            for (var i = 0; i < tabs.length; i++) {
                tabs[i].classList.remove('active');
            }
        
            // Show selected tab content and mark tab as active
            document.getElementById(tabName).classList.add('active');
            event.target.classList.add('active');
        }
    
        /* *** NEW: On page load, check which tab should be active based on results *** */
        window.onload = function() {
            {% if results or multiple_error or multiple_questions %}
            // If there are multiple question results, switch to multiple tab
            switchTab('multiple');
            document.querySelectorAll('.tab')[1].classList.add('active');
            document.querySelectorAll('.tab')[0].classList.remove('active');
            {% endif %}
        }
    </script>      
</head>
<body>
    <div class="container">
        <h1>Question & Answer System</h1>
        
        <!-- *** NEW: Tab buttons to switch between single and multiple question modes *** -->
        <div class="tabs">
            <button class="tab active" onclick="switchTab('single')">Single Question</button>
            <button class="tab" onclick="switchTab('multiple')">Multiple Questions</button>
        </div>
        
        <!-- *** ORIGINAL: Single question form (now inside a tab) *** -->
        <div id="single" class="tab-content active">
            <form method="POST" action="/single">
                <div class="input-group">
                    <input type="text" name="question" placeholder="Enter your question here..." 
                           value="{{ single_question }}" required>
                </div>
                <button type="submit">Get Answer</button>
            </form>
            
            <!-- Display answer if one was found for single question -->
            {% if single_answer %}
            <div class="answer-box">
                <strong>Answer:</strong><br>
                {{ single_answer }}
            </div>
            {% endif %}
            
            <!-- Display error message for single question -->
            {% if single_error %}
            <div class="answer-box error">
                <strong>Error:</strong><br>
                {{ single_error }}
            </div>
            {% endif %}
        </div>
        
        <!-- *** NEW: Multiple questions form (new tab content) *** -->
        <div id="multiple" class="tab-content">
            <form method="POST" action="/multiple">
                <div class="input-group">
                    <!-- Textarea allows users to enter multiple questions, one per line -->
                    <textarea name="questions" placeholder="Enter multiple questions here (one per line)..." required>{{ multiple_questions }}</textarea>
                    <div class="instruction">Enter one question per line. Each will be answered separately.</div>
                </div>
                <button type="submit">Get Answers</button>
            </form>
            
            <!-- *** NEW: Display all Q&A results for multiple questions *** -->
            {% if results %}
            <div style="margin-top: 20px;">
                <h3>Results:</h3>
                <!-- Loop through each result and display it -->
                {% for result in results %}
                <div class="qa-result {% if not result.answer %}no-answer{% endif %}">
                    <div class="question">Q: {{ result.question }}</div>
                    <div class="answer">
                        {% if result.answer %}
                        A: {{ result.answer }}
                        {% else %}
                        A: No matching answer found.
                        {% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
            {% endif %}
            
            <!-- Display error message for multiple questions -->
            {% if multiple_error %}
            <div class="answer-box error">
                <strong>Error:</strong><br>
                {{ multiple_error }}
            </div>
            {% endif %}
        </div>
    </div>
</body>
</html>
'''

def load_qa_data(filename='qa_data.xlsx'):
    """Load Q&A pairs from Excel file"""
    try:
        # Read the Excel file into a pandas DataFrame (like a table)
        df = pd.read_excel(filename)
        # Return the DataFrame containing all questions and answers
        return df
    except Exception as e:
        # If there's an error (file not found, etc.), print it and return None
        print(f"Error loading Excel file: {e}")
        return None

def find_answer(question, df):
    """Find the best matching answer for the question"""
    # Check if the DataFrame is empty or doesn't exist
    if df is None or df.empty:
        return None
    
    # Get all questions from the first column and convert to lowercase
    # This makes the search case-insensitive (matching "Hello" with "hello")
    questions = df.iloc[:, 0].astype(str).str.lower().tolist()
    # Convert the user's question to lowercase too
    question_lower = question.lower()
    
    # First, try to find an exact match
    for idx, q in enumerate(questions):
        # If we find an exact match, return the corresponding answer from column 2
        if q == question_lower:
            return df.iloc[idx, 1]
    
    # If no exact match, try fuzzy matching (finding similar questions)
    # cutoff=0.6 means it needs to be at least 60% similar
    matches = get_close_matches(question_lower, questions, n=1, cutoff=0.6)
    # If we found a similar question
    if matches:
        # Find the index of the matched question
        idx = questions.index(matches[0])
        # Return the answer for that question
        return df.iloc[idx, 1]
    
    # If no match found at all, return None
    return None

# *** NEW FUNCTION: Process multiple questions and return results for each ***
def process_multiple_questions(questions_text, df):
    """
    Process multiple questions at once and return a list of results.
    Each question should be on a separate line in the input text.
    """
    # Split the text by newlines to get individual questions
    questions = questions_text.strip().split('\n')
    # Create an empty list to store results
    results = []
    
    # Loop through each question
    for question in questions:
        # Remove extra whitespace from the question
        question = question.strip()
        # Skip empty lines
        if question:
            # Find the answer for this question
            answer = find_answer(question, df)
            # Add the question and answer (or None) to results list
            results.append({
                'question': question,
                'answer': answer
            })
    
    # Return the list of all questions and their answers
    return results

# *** CHANGED: Route for single question (renamed from '/' to '/single') ***
@app.route('/single', methods=['POST'])
def single_question():
    """Handle single question submission"""
    # Initialize variables
    answer = None
    error = None
    # Get the question from the form data
    question = request.form.get('question', '')
    
    # Load the Q&A data from the Excel file
    df = load_qa_data()
    
    # Check if the file was loaded successfully
    if df is None:
        error = "Could not load Q&A data. Make sure 'qa_data.xlsx' exists in the same directory."
    else:
        # Try to find an answer for the question
        answer = find_answer(question, df)
        # If no answer was found, set an error message
        if answer is None:
            error = "No matching answer found for your question."
    
    # Render the HTML template with single question results
    return render_template_string(HTML_TEMPLATE, 
                                   single_question=question, 
                                   single_answer=answer, 
                                   single_error=error)

# *** NEW ROUTE: Handle multiple questions submission ***
@app.route('/multiple', methods=['POST'])
def multiple_questions():
    """Handle multiple questions submission"""
    # Initialize variables
    error = None
    results = None
    # Get all the questions from the textarea
    questions_text = request.form.get('questions', '')
    
    # Load the Q&A data from the Excel file
    df = load_qa_data()
    
    # Check if the file was loaded successfully
    if df is None:
        error = "Could not load Q&A data. Make sure 'qa_data.xlsx' exists in the same directory."
    else:
        # Process all questions and get results
        results = process_multiple_questions(questions_text, df)
        # If no results were generated (empty input), set error
        if not results:
            error = "Please enter at least one question."
    
    # Render the HTML template with multiple question results
    return render_template_string(HTML_TEMPLATE, 
                                   multiple_questions=questions_text,
                                   results=results,
                                   multiple_error=error)

# *** CHANGED: Homepage now just displays the interface (no processing) ***
@app.route('/', methods=['GET'])
def index():
    """Display the main page with both single and multiple question options"""
    # Simply render the template without any data (initial page load)
    return render_template_string(HTML_TEMPLATE)

# This runs when you execute the script directly
if __name__ == '__main__':
    # Start the Flask web server on port 5000
    # debug=True means it will show detailed error messages and auto-reload on code changes
    app.run(debug=True, port=5000)