# Flask: Lightweight web framework for creating the web server and handling HTTP requests
# Pandas: Efficient library for reading Excel files and manipulating tabular data
# difflib: Built-in Python library for fuzzy string matching to find similar questions
from flask import Flask, render_template_string, request, redirect, url_for
import pandas as pd
from difflib import get_close_matches
import os

# Create a Flask application instance
app = Flask(__name__)

# HTML template - this is the webpage structure that will be displayed to users
# *** CHANGED: Added form for adding new Q&A pairs when no match is found ***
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
        /* *** NEW: Styling for the "Add Answer" button *** */
        button.secondary {
            background-color: #2196F3;
        }
        button.secondary:hover {
            background-color: #0b7dda;
        }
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
        /* *** NEW: Styling for success messages when Q&A is added *** */
        .success {
            background-color: #e8f5e9;
            border-left: 4px solid #4CAF50;
        }
        /* *** NEW: Styling for the "no answer found" prompt box *** */
        .no-answer-prompt {
            background-color: #fff3e0;
            border-left: 4px solid #ff9800;
        }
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
        .instruction {
            font-size: 14px;
            color: #666;
            margin-top: 5px;
        }
    </style>
    <script>
        /* JavaScript function to switch between single and multiple question tabs */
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
        
        /* On page load, check which tab should be active based on results */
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
        
        <!-- Tab buttons to switch between single and multiple question modes -->
        <div class="tabs">
            <button class="tab active" onclick="switchTab('single')">Single Question</button>
            <button class="tab" onclick="switchTab('multiple')">Multiple Questions</button>
        </div>
        
        <!-- Single question form -->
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
            
            <!-- *** NEW: Display form to add new Q&A pair when no answer is found *** -->
            {% if show_add_form %}
            <div class="answer-box no-answer-prompt">
                <strong>No matching answer found!</strong><br>
                Would you like to add this question and provide an answer?
                
                <!-- Form to submit new Q&A pair -->
                <form method="POST" action="/add_qa" style="margin-top: 15px;">
                    <!-- Hidden field to pass the question to the next page -->
                    <input type="hidden" name="question" value="{{ single_question }}">
                    <div class="input-group">
                        <label for="answer" style="display: block; margin-bottom: 5px; font-weight: bold;">Your Answer:</label>
                        <textarea name="answer" id="answer" placeholder="Type your answer here..." required></textarea>
                    </div>
                    <button type="submit" class="secondary">Add to Database</button>
                </form>
            </div>
            {% endif %}
            
            <!-- *** NEW: Display success message when Q&A is added successfully *** -->
            {% if success_message %}
            <div class="answer-box success">
                <strong>Success!</strong><br>
                {{ success_message }}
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
        
        <!-- Multiple questions form -->
        <div id="multiple" class="tab-content">
            <form method="POST" action="/multiple">
                <div class="input-group">
                    <textarea name="questions" placeholder="Enter multiple questions here (one per line)..." required>{{ multiple_questions }}</textarea>
                    <div class="instruction">Enter one question per line. Each will be answered separately.</div>
                </div>
                <button type="submit">Get Answers</button>
            </form>
            
            <!-- Display all Q&A results for multiple questions -->
            {% if results %}
            <div style="margin-top: 20px;">
                <h3>Results:</h3>
                {% for result in results %}
                <div class="qa-result {% if not result.answer %}no-answer{% endif %}">
                    <div class="question">Q: {{ result.question }}</div>
                    <div class="answer">
                        {% if result.answer %}
                        A: {{ result.answer }}
                        {% else %}
                        A: No matching answer found.
                        <!-- *** NEW: Form to add answer for this specific question *** -->
                        <form method="POST" action="/add_qa_multiple" style="margin-top: 10px;">
                            <input type="hidden" name="question" value="{{ result.question }}">
                            <input type="hidden" name="all_questions" value="{{ multiple_questions }}">
                            <div class="input-group">
                                <textarea name="answer" placeholder="Type your answer here..." required style="min-height: 80px;"></textarea>
                            </div>
                            <button type="submit" class="secondary">Add Answer</button>
                        </form>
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

# *** NEW FUNCTION: Add a new question and answer pair to the Excel file ***
def add_qa_to_excel(question, answer, filename='qa_data.xlsx'):
    """
    Add a new question and answer pair to the Excel file.
    If the file doesn't exist, create it with proper headers.
    """
    try:
        # Check if the Excel file exists
        if os.path.exists(filename):
            # Load existing data
            df = pd.read_excel(filename)
        else:
            # Create a new DataFrame with column headers if file doesn't exist
            df = pd.DataFrame(columns=['Question', 'Answer'])
        
        # Create a new row with the question and answer
        new_row = pd.DataFrame({'Question': [question], 'Answer': [answer]})
        
        # Append the new row to the DataFrame
        # ignore_index=True means it will create a new index for the row
        df = pd.concat([df, new_row], ignore_index=True)
        
        # Save the updated DataFrame back to the Excel file
        df.to_excel(filename, index=False)
        
        # Return True to indicate success
        return True
    except Exception as e:
        # If there's an error, print it and return False
        print(f"Error adding Q&A to Excel: {e}")
        return False

def find_answer(question, df):
    """Find the best matching answer for the question"""
    # Check if the DataFrame is empty or doesn't exist
    if df is None or df.empty:
        return None
    
    # Get all questions from the first column and convert to lowercase
    questions = df.iloc[:, 0].astype(str).str.lower().tolist()
    # Convert the user's question to lowercase too
    question_lower = question.lower()
    
    # First, try to find an exact match
    for idx, q in enumerate(questions):
        # If we find an exact match, return the corresponding answer from column 2
        if q == question_lower:
            return df.iloc[idx, 1]
    
    # If no exact match, try fuzzy matching (finding similar questions)
    matches = get_close_matches(question_lower, questions, n=1, cutoff=0.75)
    # If we found a similar question
    if matches:
        # Find the index of the matched question
        idx = questions.index(matches[0])
        # Return the answer for that question
        return df.iloc[idx, 1]
    
    # If no match found at all, return None
    return None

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

# *** CHANGED: Updated single question route to show add form when no answer found ***
@app.route('/single', methods=['POST'])
def single_question():
    """Handle single question submission"""
    # Initialize variables
    answer = None
    error = None
    show_add_form = False  # *** NEW: Flag to show the add answer form ***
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
        # *** CHANGED: If no answer found, show form to add new Q&A instead of just error ***
        if answer is None:
            show_add_form = True  # Show the form to add a new answer
    
    # Render the HTML template with single question results
    return render_template_string(HTML_TEMPLATE, 
                                   single_question=question, 
                                   single_answer=answer, 
                                   single_error=error,
                                   show_add_form=show_add_form)  # *** NEW: Pass flag to template ***

# *** NEW ROUTE: Handle adding new Q&A pairs to the Excel file ***
@app.route('/add_qa', methods=['POST'])
def add_qa():
    """Handle submission of new question and answer pair"""
    # Get the question and answer from the form
    question = request.form.get('question', '')
    answer = request.form.get('answer', '')
    
    # Try to add the Q&A pair to the Excel file
    success = add_qa_to_excel(question, answer)
    
    # Prepare success or error message
    if success:
        success_message = f"Successfully added Q&A pair to the database!"
    else:
        error = "Failed to add Q&A pair. Please try again."
        success_message = None
    
    # Render the template with success message
    return render_template_string(HTML_TEMPLATE,
                                   single_question=question,
                                   single_answer=answer,  # Show the answer that was just added
                                   success_message=success_message,
                                   single_error=error if not success else None)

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

# *** NEW ROUTE: Handle adding Q&A pairs from the multiple questions tab ***
@app.route('/add_qa_multiple', methods=['POST'])
def add_qa_multiple():
    """Handle submission of new Q&A pair from multiple questions view"""
    # Get the question and answer from the form
    question = request.form.get('question', '')
    answer = request.form.get('answer', '')
    # Get all the original questions to re-display them
    all_questions = request.form.get('all_questions', '')
    
    # Try to add the Q&A pair to the Excel file
    success = add_qa_to_excel(question, answer)
    
    # Reload the data and reprocess all questions to show updated results
    df = load_qa_data()
    results = process_multiple_questions(all_questions, df) if df is not None else None
    
    # Prepare success or error message
    if success:
        success_message = f"Successfully added answer for: '{question}'"
    else:
        error = "Failed to add Q&A pair. Please try again."
        success_message = None
    
    # Render the template with updated results
    return render_template_string(HTML_TEMPLATE,
                                   multiple_questions=all_questions,
                                   results=results,
                                   success_message=success_message,
                                   multiple_error=error if not success else None)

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