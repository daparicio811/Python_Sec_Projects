from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    try:
        category = request.form.get('category', '').strip()
        
        if not category:
            return jsonify({
                'success': False,
                'message': 'Please enter a security category'
            })
        
        # Call OpenAI API to generate controls for any category
        controls = generate_controls_with_openai(category)
        
        if controls:
            return jsonify({
                'success': True,
                'category': category,
                'controls': controls
            })
        else:
            return jsonify({
                'success': False,
                'category': category,
                'message': 'Unable to generate controls. Please check the console for errors.'
            })
    except Exception as e:
        print(f"Error in search route: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        })

def generate_controls_with_openai(category):
    """
    Uses OpenAI API to dynamically generate security controls for any category
    """
    try:
        import requests
        
        # Check if requests is installed
        print(f"Generating controls for category: {category}")
        
        # Construct the prompt for OpenAI
        prompt = f"""You are a cybersecurity Governance, Risk, and Compliance (GRC) expert. 

For the security category "{category}", provide related controls from these 4 frameworks: SOC2, ISO27001, HITRUST, and NIST CSF.

For each control, provide:
1. Control ID/Number
2. Control Name
3. Control Objective
4. Control Description
5. Plain language explanation for non-technical persons
6. 5 questions to ask control owners to assess compliance

Return ONLY a JSON object with this exact structure (no markdown, no preamble, no explanation):
{{
  "SOC2": [
    {{
      "id": "control ID",
      "name": "control name",
      "objective": "control objective",
      "description": "control description",
      "explanation": "plain language explanation",
      "questions": ["question 1", "question 2", "question 3", "question 4", "question 5"]
    }}
  ],
  "ISO27001": [...],
  "HITRUST": [...],
  "NIST_CSF": [...]
}}

Include 1-3 relevant controls per framework. If a framework doesn't have controls for this category, use an empty array [].
Do not include any text before or after the JSON."""

        # Make API call to OpenAI
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer REPLACE WITH YOUR API KEY HERE"  # REPLACE WITH YOUR ACTUAL API KEY
            },
            json={
                "model": "gpt-3.5-turbo",  # Works with all OpenAI accounts including free tier
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a cybersecurity GRC expert. You respond ONLY with valid JSON, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 3000
            },
            timeout=30
        )
        
        print(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            # Extract text from OpenAI's response
            text_content = data['choices'][0]['message']['content']
            
            print(f"OpenAI Response (first 200 chars): {text_content[:200]}")
            
            # Remove any markdown code fences if present
            text_content = text_content.replace('```json', '').replace('```', '').strip()
            
            # Parse JSON response
            controls = json.loads(text_content)
            return controls
        elif response.status_code == 401:
            print("API Error: 401 - Invalid API Key")
            print("Make sure you've replaced 'YOUR_OPENAI_API_KEY_HERE' with your actual OpenAI API key")
            return None
        else:
            print(f"API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except ImportError:
        print("ERROR: 'requests' library not installed. Run: pip install requests")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON Parse Error: {str(e)}")
        print(f"Response was: {text_content[:500]}")
        return None
    except Exception as e:
        print(f"Error generating controls: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    app.run(debug=True, port=5000)