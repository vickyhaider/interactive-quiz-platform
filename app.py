from flask import Flask, render_template, request, redirect, url_for, session, flash
import json
import os
from datetime import datetime
import requests
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')

# Quiz API configuration
QUIZ_API_URL = "https://opentdb.com/api.php"
QUIZ_CATEGORIES = {
    "9": "General Knowledge",
    "17": "Science & Nature",
    "18": "Science: Computers",
    "22": "Geography",
    "21": "Sports",
    "25": "Art",
    "27": "Animals",
    "28": "Vehicles"
}


def fetch_quiz_questions(category=None, difficulty="medium", amount=10):
    """Fetch quiz questions from the Open Trivia Database API."""

    params = {
        "amount": amount
    }

    # Only include a category when a specific category is selected
    if category and category.lower() != "any":
        params["category"] = category

    # Only include difficulty when a specific difficulty is selected
    if difficulty and difficulty.lower() != "any":
        params["difficulty"] = difficulty

    try:
        response = requests.get(
            QUIZ_API_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        # Response code 0 means questions were successfully retrieved
        if data.get("response_code") == 0:
            questions = data.get("results", [])
            print(f"Successfully fetched {len(questions)} quiz questions.")
            return questions

        # Handle Open Trivia Database API errors
        error_messages = {
            1: "Not enough questions available for the selected criteria.",
            2: "Invalid API parameter.",
            3: "Session token not found.",
            4: "Session token has returned all possible questions.",
            5: "Rate limit exceeded. Please wait before trying again."
        }

        error_code = data.get("response_code")
        error_message = error_messages.get(
            error_code,
            "Unknown API error."
        )

        print(f"Open Trivia DB API Error {error_code}: {error_message}")
        return []

    except requests.Timeout:
        print("Quiz API Error: Request timed out.")
        return []

    except requests.ConnectionError as e:
        print(f"Quiz API Connection Error: {e}")
        return []

    except requests.HTTPError as e:
        print(f"Quiz API HTTP Error: {e}")
        return []

    except requests.RequestException as e:
        print(f"Quiz API Request Error: {e}")
        return []

    except (ValueError, KeyError) as e:
        print(f"Quiz API Response Error: {e}")
        return []

    
    

def decode_html_entities(text):
    """Decode HTML entities and URL encoding in text"""
    import html
    import urllib.parse
    
    # First decode URL encoding
    decoded_text = urllib.parse.unquote(text)
    # Then decode HTML entities
    return html.unescape(decoded_text)

def calculate_score(user_answers, correct_answers):
    """Calculate the quiz score"""
    correct_count = 0
    total_questions = len(correct_answers)
    
    for i, user_answer in enumerate(user_answers):
        if user_answer == correct_answers[i]:
            correct_count += 1
    
    return {
        "correct": correct_count,
        "total": total_questions,
        "percentage": round((correct_count / total_questions) * 100, 2) if total_questions > 0 else 0
    }

@app.route('/')
def index():
    user_country = get_user_country()
    return render_template('index.html', categories=QUIZ_CATEGORIES, user_country=user_country)

@app.route('/start_quiz', methods=['POST'])
def start_quiz():
    """Start a new quiz with the specified parameters"""
    category = request.form.get('category', 'any')
    difficulty = request.form.get('difficulty', 'medium')
    amount = int(request.form.get('amount', 10))
    
    # Fetch questions from API
    questions = fetch_quiz_questions(category, difficulty, amount)
    
    if not questions:
        flash('Unable to connect to the quiz database. This might be due to network issues or the service being temporarily unavailable. Please check your internet connection and try again.', 'error')
        return redirect(url_for('index'))
    
    # Process questions for the quiz
    quiz_questions = []
    correct_answers = []
    
    for i, q in enumerate(questions):
        # Clean and format the question
        clean_question = decode_html_entities(q['question'])
        
        # Ensure question ends with proper punctuation
        if not clean_question.endswith(('?', '.', '!')):
            clean_question += '?'
        
        # Clean and format options
        clean_options = []
        for option in q['incorrect_answers'] + [q['correct_answer']]:
            clean_option = decode_html_entities(option)
            # Capitalize first letter
            if clean_option and clean_option[0].islower():
                clean_option = clean_option[0].upper() + clean_option[1:]
            clean_options.append(clean_option)
        
        question_data = {
            'id': i + 1,
            'question': clean_question,
            'options': clean_options,
            'category': q['category'],
            'difficulty': q['difficulty']
        }
        
        # Shuffle options
        import random
        random.shuffle(question_data['options'])
        
        quiz_questions.append(question_data)
        correct_answers.append(decode_html_entities(q['correct_answer']))
    
    # Store quiz data in session
    session['quiz_questions'] = quiz_questions
    session['correct_answers'] = correct_answers
    session['quiz_category'] = category
    session['quiz_difficulty'] = difficulty
    session['current_question'] = 1
    session['user_answers'] = [''] * len(quiz_questions)  # Initialize empty answers
    
    return redirect(url_for('quiz_instructions'))

@app.route('/quiz_instructions')
def quiz_instructions():
    """Show quiz instructions before starting"""
    if 'quiz_questions' not in session:
        flash('No active quiz found.', 'error')
        return redirect(url_for('index'))
    
    total_questions = len(session['quiz_questions'])
    total_time = 60 * total_questions  # 60 seconds per question
    
    return render_template('instructions.html', 
                         total_questions=total_questions,
                         total_time=total_time,
                         category=session.get('quiz_category'),
                         difficulty=session.get('quiz_difficulty'))

@app.route('/begin_quiz', methods=['POST'])
def begin_quiz():
    """Begin the actual quiz"""
    if 'quiz_questions' not in session:
        flash('No active quiz found.', 'error')
        return redirect(url_for('index'))
    
    # Set the start time when quiz actually begins
    session['quiz_start_time'] = datetime.now().isoformat()
    
    return redirect(url_for('quiz'))

@app.route('/quiz')
def quiz():
    if 'quiz_questions' not in session or not session['quiz_questions']:
        return redirect(url_for('index'))
    
    # Set start time if not already set (first time entering quiz)
    if 'quiz_start_time' not in session:
        session['quiz_start_time'] = datetime.now().isoformat()
    
    # Initialize user_answers if not already set
    if 'user_answers' not in session:
        session['user_answers'] = [''] * len(session['quiz_questions'])
    
    # Get current question number from session or start with 1
    current_question = session.get('current_question', 1)
    total_questions = len(session['quiz_questions'])
    
    # Calculate remaining time
    if 'quiz_start_time' in session:
        start_time = datetime.fromisoformat(session['quiz_start_time'])
        elapsed_time = (datetime.now() - start_time).total_seconds()
        total_time = 60 * total_questions  # 60 seconds per question
        remaining_time = max(0, total_time - elapsed_time)
    else:
        remaining_time = 60 * total_questions
    
    return render_template('quiz.html', 
                         questions=session['quiz_questions'],
                         current_question=current_question,
                         total_questions=total_questions,
                         total_time=remaining_time,
                         time_per_question=60)

@app.route('/submit_quiz', methods=['POST'])
def submit_quiz():
    """Submit quiz answers and calculate results"""
    if 'quiz_questions' not in session or 'correct_answers' not in session:
        flash('No active quiz found.', 'error')
        return redirect(url_for('index'))
    
    # Get user answers
    user_answers = []
    for i in range(len(session['quiz_questions'])):
        answer = request.form.get(f'question_{i+1}')
        if answer:
            user_answers.append(answer)
        else:
            user_answers.append("")  # No answer provided
    
    # Calculate score
    score = calculate_score(user_answers, session['correct_answers'])
    
    # Prepare results data
    results = {
        'score': score,
        'questions': session['quiz_questions'],
        'user_answers': user_answers,
        'correct_answers': session['correct_answers'],
        'quiz_time': session.get('quiz_start_time'),
        'completion_time': datetime.now().isoformat()
    }
    
    # Store results in session
    session['quiz_results'] = results
    
    # Clear quiz data
    session.pop('quiz_questions', None)
    session.pop('correct_answers', None)
    session.pop('quiz_start_time', None)
    
    return redirect(url_for('results'))

@app.route('/results')
def results():
    """Display quiz results"""
    if 'quiz_results' not in session:
        flash('No results found.', 'error')
        return redirect(url_for('index'))
    
    return render_template('results.html', results=session['quiz_results'])

@app.route('/next_question', methods=['POST'])
def next_question():
    """Navigate to next question"""
    if 'quiz_questions' not in session:
        flash('No active quiz found.', 'error')
        return redirect(url_for('index'))
    
    current_question = session.get('current_question', 1)
    total_questions = len(session['quiz_questions'])
    
    # Save current answer
    answer = request.form.get('answer')
    if answer:
        session['user_answers'][current_question - 1] = answer
    
    # Move to next question or finish quiz
    if current_question < total_questions:
        session['current_question'] = current_question + 1
        # FIX: redirect to 'quiz' instead of 'take_quiz'
        return redirect(url_for('quiz'))
    else:
        # Quiz completed, calculate results
        return redirect(url_for('finish_quiz'))



@app.route('/finish_quiz')
def finish_quiz():
    """Finish quiz and calculate results"""
    if 'quiz_questions' not in session or 'correct_answers' not in session:
        flash('No active quiz found.', 'error')
        return redirect(url_for('index'))
    
    # Calculate score
    score = calculate_score(session['user_answers'], session['correct_answers'])
    
    # Prepare results data
    results = {
        'score': score,
        'questions': session['quiz_questions'],
        'user_answers': session['user_answers'],
        'correct_answers': session['correct_answers'],
        'quiz_time': session.get('quiz_start_time'),
        'completion_time': datetime.now().isoformat()
    }
    
    # Store results in session
    session['quiz_results'] = results
    
    # Clear quiz data
    session.pop('quiz_questions', None)
    session.pop('correct_answers', None)
    session.pop('quiz_start_time', None)
    session.pop('current_question', None)
    session.pop('user_answers', None)
    session.pop('quiz_category', None)
    session.pop('quiz_difficulty', None)
    
    return redirect(url_for('results'))

@app.route('/new_quiz')
def new_quiz():
    """Start a new quiz"""
    # Clear any existing quiz data
    session.pop('quiz_questions', None)
    session.pop('correct_answers', None)
    session.pop('quiz_start_time', None)
    session.pop('quiz_results', None)
    session.pop('current_question', None)
    session.pop('user_answers', None)
    session.pop('quiz_category', None)
    session.pop('quiz_difficulty', None)
    
    return redirect(url_for('index'))

def get_user_country():
    try:
        ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        geo_url = f"https://ipapi.co/{ip}/json/"
        resp = requests.get(geo_url, timeout=5)
        data = resp.json()
        return data.get('country_name', 'Unknown')
    except Exception as e:
        print(f"Geo lookup failed: {e}")
        return 'Unknown'

if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG') == '1',
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5001))
    )