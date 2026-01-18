from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('indexClaudeAPI.html')

@app.route('/search', methods=['POST'])
def search():
    try:
        category = request.form.get('category', '').strip()
        
        if not category:
            return jsonify({
                'success': False,
                'message': 'Please enter a security category'
            })
        
        # Call Claude API to generate controls for any category
        controls = generate_controls_with_claude(category)
        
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
                'message': 'Unable to generate controls. The API may be slow or unavailable. Please try again.'
            })
    except Exception as e:
        print(f"Error in search route: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        })

def generate_controls_with_claude(category):
    """
    Uses Claude API to dynamically generate security controls for any category
    """
    try:
        import requests
        
        print(f"Generating controls for category: {category}")
        
        # Simplified, more focused prompt for faster response
        prompt = f"""You are a GRC expert. For "{category}", provide controls from SOC2, ISO27001, HITRUST, and NIST CSF.

Return ONLY valid JSON (no markdown, no extra text):
{{
  "SOC2": [{{"id":"CC#.#", "name":"...", "objective":"...", "description":"...", "explanation":"...", "questions":["q1","q2","q3","q4","q5"]}}],
  "ISO27001": [{{"id":"A.#.#.#", "name":"...", "objective":"...", "description":"...", "explanation":"...", "questions":["q1","q2","q3","q4","q5"]}}],
  "HITRUST": [{{"id":"##.#", "name":"...", "objective":"...", "description":"...", "explanation":"...", "questions":["q1","q2","q3","q4","q5"]}}],
  "NIST_CSF": [{{"id":"XX.XX-#", "name":"...", "objective":"...", "description":"...", "explanation":"...", "questions":["q1","q2","q3","q4","q5"]}}]
}}

Include 1-2 key controls per framework. Use empty array [] if not applicable."""

        # Make API call to Claude with longer timeout and retry logic
        max_retries = 2
        timeout_seconds = 60  # Increased to 60 seconds
        
        for attempt in range(max_retries):
            try:
                print(f"API call attempt {attempt + 1}/{max_retries}")
                
                response = requests.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "Content-Type": "application/json",
                        "anthropic-version": "2023-06-01",
                        "x-api-key": "REPLACE WITH API KEY HERE"  # REPLACE WITH YOUR ACTUAL CLAUDE API KEY
                    },
                    json={
                        "model": "claude-sonnet-4-20250514",
                        "max_tokens": 3000,  # Reduced for faster response
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    },
                    timeout=timeout_seconds
                )
                
                print(f"API Response Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    text_content = data['content'][0]['text']
                    
                    print(f"Claude Response (first 200 chars): {text_content[:200]}")
                    
                    # Clean up response
                    text_content = text_content.replace('```json', '').replace('```', '').strip()
                    
                    # Parse JSON
                    controls = json.loads(text_content)
                    print("Successfully generated controls!")
                    return controls
                    
                elif response.status_code == 401:
                    print("API Error: 401 - Invalid API Key")
                    print("Make sure you've added your Claude API key on line 80")
                    return None
                    
                elif response.status_code == 429:
                    print("API Error: 429 - Rate limit exceeded")
                    if attempt < max_retries - 1:
                        print("Waiting 5 seconds before retry...")
                        import time
                        time.sleep(5)
                        continue
                    return None
                    
                else:
                    print(f"API Error: {response.status_code}")
                    print(f"Response: {response.text}")
                    if attempt < max_retries - 1:
                        print("Retrying...")
                        continue
                    return None
                    
            except requests.exceptions.Timeout:
                print(f"Timeout on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    print("Retrying with longer timeout...")
                    timeout_seconds += 30  # Increase timeout for next attempt
                    continue
                else:
                    print("All retry attempts failed due to timeout")
                    return None
                    
            except requests.exceptions.RequestException as e:
                print(f"Request error on attempt {attempt + 1}: {str(e)}")
                if attempt < max_retries - 1:
                    continue
                return None
        
        return None
            
    except ImportError:
        print("ERROR: 'requests' library not installed. Run: pip install requests")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON Parse Error: {str(e)}")
        print(f"Response was: {text_content[:500] if 'text_content' in locals() else 'No response'}")
        return None
    except Exception as e:
        print(f"Error generating controls: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    app.run(debug=True, port=5000)