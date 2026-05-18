from flask import Flask, render_template, request, jsonify
from collections import Counter

app = Flask(__name__)

def calculate_flames(your_name, friend_name):
    """
    Calculate FLAMES result between two names
    Returns: (result_letter, result_meaning, steps)
    """
    # Step 1: Remove common letters
    name1 = your_name.lower().replace(" ", "")
    name2 = friend_name.lower().replace(" ", "")
    
    # Count letters in both names
    count1 = Counter(name1)
    count2 = Counter(name2)
    
    # Remove common letters (one-to-one cancellation)
    remaining_chars = []
    
    for char in name1:
        if count2.get(char, 0) > 0:
            count2[char] -= 1
        else:
            remaining_chars.append(char)
    
    for char in name2:
        if count1.get(char, 0) > 0:
            count1[char] -= 1
        else:
            remaining_chars.append(char)
    
    # Step 2: Count leftover letters
    total_count = len(remaining_chars)
    
    if total_count == 0:
        return 'N', "Neutral", ["No remaining letters! Perfect match in names!"], total_count
    
    # Step 3: FLAMES elimination process
    flames = ['F', 'L', 'A', 'M', 'E', 'S']
    flames_full = ['Friends', 'Lovers', 'Affectionate', 'Marriage', 'Enemies', 'Siblings']
    
    steps = []
    current_list = flames.copy()
    position = 0
    
    while len(current_list) > 1:
        # Count from current position
        index_to_remove = (position + total_count - 1) % len(current_list)
        removed = current_list.pop(index_to_remove)
        steps.append({
            'round': len(steps) + 1,
            'current_letters': ''.join(current_list),
            'eliminated': removed,
            'count': total_count
        })
        # Next position starts at the same index (since list shifted)
        position = index_to_remove % len(current_list) if current_list else 0
    
    final_letter = current_list[0]
    letter_to_meaning = {
        'F': 'Friends',
        'L': 'Lovers', 
        'A': 'Affectionate',
        'M': 'Marriage',
        'E': 'Enemies',
        'S': 'Siblings'
    }
    
    meanings = {
        'Friends': '💛 A strong, platonic connection built on great vibes. You share trust, laughter, and genuine care for each other!',
        'Lovers': '💕 High romantic compatibility and deep attraction. Sparks fly whenever you\'re together!',
        'Affectionate': '🌸 Warmth, care, and a sweet bond between friendship and love. So much tenderness!',
        'Marriage': '💍 Long-term compatibility and a perfect life-partner match. Forever vibes!',
        'Enemies': '⚡ Playful rivalry or complete personality clashes. Keep things light and fun!',
        'Siblings': '👫 A protective, zero-pressure, family-like bond. Like two peas in a pod!'
    }
    
    return final_letter, meanings[letter_to_meaning[final_letter]], steps, total_count

@app.route('/')
def index():
    """Serve the main game page"""
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    """API endpoint to calculate FLAMES result"""
    data = request.get_json()
    your_name = data.get('your_name', '').strip()
    friend_name = data.get('friend_name', '').strip()
    
    if not your_name or not friend_name:
        return jsonify({'error': 'Please enter both names!'}), 400
    
    if len(your_name) < 2 or len(friend_name) < 2:
        return jsonify({'error': 'Names should have at least 2 letters!'}), 400
    
    result_letter, result_meaning, steps, total_count = calculate_flames(your_name, friend_name)
    
    return jsonify({
        'success': True,
        'your_name': your_name,
        'friend_name': friend_name,
        'total_count': total_count,
        'result_letter': result_letter,
        'result_meaning': result_meaning.split()[0],  # Just the word
        'result_description': result_meaning,
        'steps': steps
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)