# Flask: Lightweight web framework for creating the web server and handling HTTP requests
# Pandas: Efficient library for reading Excel files and manipulating tabular data
# difflib: Built-in Python library for fuzzy string matching to find similar questions
from flask import Flask, render_template_string, request
import pandas as pd
from difflib import get_close_matches

# Create a Flask application instance
app = Flask(__name__)

# HTML template - this is the webpage structure that will be displayed to users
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
    </style>
</head>
<body>
    <div class="container">
        <h1>Question & Answer System</h1>
        <!-- Form that submits user's question to the server -->
        <form method="POST">
            <div class="input-group">
                <!-- Input field where user types their question -->
                <input type="text" name="question" placeholder="Enter your question here..." 
                       value="{{ question }}" required>
            </div>
            <!-- Button to submit the form -->
            <button type="submit">Get Answer</button>
        </form>
        
        <!-- Display answer if one was found -->
        {% if answer %}
        <div class="answer-box">
            <strong>Answer:</strong><br>
            {{ answer }}
        </div>
        {% endif %}
        
        <!-- Display error message if something went wrong -->
        {% if error %}
        <div class="answer-box error">
            <strong>Error:</strong><br>
            {{ error }}
        </div>
        {% endif %}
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

# Define the route for the homepage - this function handles both GET and POST requests
@app.route('/', methods=['GET', 'POST'])
def index():
    # Initialize variables to store answer, error messages, and the question
    answer = None
    error = None
    question = ''
    
    # Check if this is a POST request (user submitted the form)
    if request.method == 'POST':
        # Get the question from the form data
        question = request.form.get('question', '')
        
        # Load the Q&A data from the Excel file
        df = load_qa_data()
        
        # Check if the file was loaded successfully
        if df is None:
            # If not, set an error message
            error = "Could not load Q&A data. Make sure 'qa_data.xlsx' exists in the same directory."
        else:
            # Try to find an answer for the question
            answer = find_answer(question, df)
            # If no answer was found, set an error message
            if answer is None:
                error = "No matching answer found for your question."
    
    # Render the HTML template and pass the variables to display on the page
    return render_template_string(HTML_TEMPLATE, question=question, answer=answer, error=error)

# This runs when you execute the script directly
if __name__ == '__main__':
    # Start the Flask web server on port 5000
    # debug=True means it will show detailed error messages and auto-reload on code changes
    app.run(debug=True, port=5000)