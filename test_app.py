import sys
import pytest
from unittest.mock import patch, Mock

import requests
from app import fetch_quiz_questions, decode_html_entities, calculate_score, app

# test_app.py



# Unit tests for fetch_quiz_questions
@patch('app.requests.get')
def test_fetch_quiz_questions_success(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {
        "response_code": 0,
        "results": [
            {
                "question": "What is 2+2?",
                "correct_answer": "4",
                "incorrect_answers": ["3", "5", "6"],
                "category": "General Knowledge",
                "difficulty": "easy"
            }
        ]
    }
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response
    result = fetch_quiz_questions(amount=1)
    assert len(result) == 1
    assert result[0]['correct_answer'] == "4"

@patch('app.requests.get')
def test_fetch_quiz_questions_api_error(mock_get):
    mock_response = Mock()
    mock_response.json.return_value = {"response_code": 1, "results": []}
    mock_response.raise_for_status = Mock()
    mock_get.return_value = mock_response
    result = fetch_quiz_questions(amount=1)
    assert result == []

@patch('app.requests.get')
def test_fetch_quiz_questions_network_error(mock_get):
    mock_get.side_effect = requests.RequestException("Network error")
    result = fetch_quiz_questions(amount=1)
    assert result == []

# Unit tests for decode_html_entities
def test_decode_html_entities_html():
    text = "Tom &amp; Jerry"
    assert decode_html_entities(text) == "Tom & Jerry"

def test_decode_html_entities_url():
    text = "Hello%20World%21"
    assert decode_html_entities(text) == "Hello World!"

def test_decode_html_entities_plain():
    text = "No encoding here"
    assert decode_html_entities(text) == "No encoding here"

# Unit tests for calculate_score
def test_calculate_score_all_correct():
    user_answers = ["A", "B", "C"]
    correct_answers = ["A", "B", "C"]
    score = calculate_score(user_answers, correct_answers)
    assert score["correct"] == 3
    assert score["percentage"] == 100.0

def test_calculate_score_none_correct():
    user_answers = ["A", "B", "C"]
    correct_answers = ["X", "Y", "Z"]
    score = calculate_score(user_answers, correct_answers)
    assert score["correct"] == 0
    assert score["percentage"] == 0.0

def test_calculate_score_some_correct():
    user_answers = ["A", "B", "C"]
    correct_answers = ["A", "Y", "C"]
    score = calculate_score(user_answers, correct_answers)
    assert score["correct"] == 2
    assert score["percentage"] == round((2/3)*100, 2)

def test_calculate_score_empty():
    user_answers = []
    correct_answers = []
    score = calculate_score(user_answers, correct_answers)
    assert score["correct"] == 0
    assert score["percentage"] == 0

# Compatibility test
def test_python_version_compatibility():
    import sys
    assert sys.version_info.major >= 3

# Flask route tests (basic)
def test_index_route():
    with app.test_client() as client:
        response = client.get('/')
        assert response.status_code == 200

def test_new_quiz_route():
    with app.test_client() as client:
        response = client.get('/new_quiz')
        assert response.status_code == 302  # Redirect to index

def test_start_quiz_route(client):
    # Simulate starting a quiz with POST data
    response = client.post('/start_quiz', data={
        'category': '9',
        'difficulty': 'easy',
        'amount': '5'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Quiz' in response.data or b'question' in response.data

def test_quiz_route_with_session(client):
    # Simulate a session with quiz data
    with client.session_transaction() as sess:
        sess['questions'] = [
            {'question': 'What is 2+2?', 'correct_answer': '4', 'incorrect_answers': ['3', '5', '6']}
        ]
        sess['quiz_questions'] = sess['questions']  # Add this line
        sess['current_question'] = 1
        sess['user_answers'] = ['']
    response = client.get('/quiz')
    assert response.status_code == 200
    assert b'What is 2+2?' in response.data

def test_submit_quiz_route(client):
    # Simulate submitting answers
    with client.session_transaction() as sess:
        sess['questions'] = [
            {'question': 'What is 2+2?', 'correct_answer': '4', 'incorrect_answers': ['3', '5', '6']}
        ]
        sess['user_answers'] = ['4']
    response = client.post('/submit_quiz', follow_redirects=True)
    assert response.status_code == 200
    assert b'Results' in response.data or b'Score' in response.data

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client