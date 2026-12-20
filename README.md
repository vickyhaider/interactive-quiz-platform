# Quiz Master App

A modern, interactive quiz application built with Python Flask that fetches questions from the Open Trivia Database API. Features a responsive design that works perfectly on desktop, tablet, and mobile devices.

## ✨ Features

### 🎯 **Quiz Experience**
- **8 Curated Categories**: General Knowledge, Science & Nature, Science: Computers, Geography, Sports, Art, Animals, Vehicles
- **3 Difficulty Levels**: Easy, Medium, Hard
- **Flexible Question Count**: 10, 20, or 30 questions per quiz
- **One Question Per Page**: Clean, focused interface
- **No Back Navigation**: Forward-only progression for fair assessment

### ⏱️ **Timer & Progress**
- **10 Minutes for 10 Questions**: 1 minute per question
- **Real-time Countdown**: Visual timer with warnings
- **Auto-submission**: Quiz ends automatically when time runs out
- **Progress Tracking**: Visual progress bar and question counter

### 📱 **Mobile Optimized**
- **Responsive Design**: Works perfectly on all screen sizes
- **Touch-friendly Interface**: Large buttons and easy navigation
- **Network Access**: Accessible from mobile devices on same network
- **Compact Layout**: Optimized spacing and typography

### 🎨 **Modern UI/UX**
- **Bootstrap 5**: Professional, responsive framework
- **Gradient Design**: Beautiful color schemes and animations
- **Interactive Elements**: Hover effects and visual feedback
- **Clean Typography**: Easy-to-read fonts and spacing

### 📊 **Results & Scoring**
- **Detailed Results**: Question-by-question review
- **Score Calculation**: Correct answers, percentage, and feedback
- **Performance Analysis**: Encouraging messages based on performance
- **Answer Review**: See correct answers for missed questions

## 🚀 Quick Start

### Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the app**:
   - **Desktop**: `http://localhost:5000`
   - **Mobile**: `http://[YOUR_IP]:5000` (see Mobile Access section)

## 📱 Mobile Access

### Same Network Access
The app is configured to run on all network interfaces, making it accessible from mobile devices:

1. **Find your computer's IP address**:
   ```bash
   ipconfig
   ```
   Look for the IPv4 Address (e.g., `10.167.82.226`)

2. **On your mobile device**:
   - Connect to the same WiFi network as your computer
   - Open browser and go to: `http://[YOUR_IP]:5000`
   - Example: `http://10.167.82.226:5000`

### Mobile Hotspot Setup
If using mobile hotspot:
1. **Connect laptop to mobile hotspot**
2. **Find laptop's IP address** (usually `192.168.x.x` or `10.x.x.x`)
3. **Access from mobile**: `http://[LAPTOP_IP]:5000`

## 🎮 How to Use

### 1. **Configure Your Quiz**
- **Select Category**: Choose from 8 main categories
- **Choose Difficulty**: Easy, Medium, or Hard
- **Pick Questions**: 10, 20, or 30 questions
- **Click "Start Quiz"**

### 2. **Read Instructions**
- **Review Rules**: 4 main quiz rules
- **Understand Timer**: 10 minutes for 10 questions
- **Click "Start Quiz Now"**

### 3. **Take the Quiz**
- **Answer Questions**: One question per page
- **Watch Timer**: Real-time countdown display
- **Use "Next" Button**: Navigate through questions
- **Complete All Questions**: Quiz auto-submits when done

### 4. **View Results**
- **See Score**: Correct answers and percentage
- **Review Questions**: Question-by-question breakdown
- **Get Feedback**: Performance-based messages
- **Start New Quiz**: Take another quiz or go home

## 🛠️ Technical Details

### API Integration
- **Open Trivia Database**: Fresh questions from external API
- **Question Filtering**: Quality control for better questions
- **Error Handling**: Graceful fallbacks for network issues
- **Timeout Management**: 30-second timeout with retries

### Session Management
- **Quiz State**: Tracks current question, answers, timer
- **Answer Storage**: Remembers user selections
- **Progress Persistence**: Maintains state across questions
- **Security**: Prevents navigation manipulation

### Responsive Design
- **Bootstrap 5 Grid**: Mobile-first responsive layout
- **Flexible Components**: Adapts to different screen sizes
- **Touch Optimization**: Large touch targets for mobile
- **Performance**: Optimized for mobile networks

## 📁 File Structure

```
QuizApp/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
└── templates/            # HTML templates
    ├── base.html         # Base template with Bootstrap & CSS
    ├── index.html        # Home page with quiz configuration
    ├── instructions.html # Quiz instructions and rules
    ├── quiz.html         # Interactive quiz interface
    └── results.html      # Results and review page
```

## 🔧 Configuration

### Quiz Categories
Current categories in `app.py`:
```python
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
```

### Timer Settings
- **Default**: 60 seconds per question
- **Total Time**: Questions × 60 seconds
- **Warnings**: Visual alerts at 30s and 10s remaining

### Mobile Optimization
- **Compact Layout**: Reduced padding and margins
- **Touch Targets**: Minimum 44px touch areas
- **Readable Text**: Optimized font sizes for mobile
- **Fast Loading**: Minimal external dependencies

## 🐛 Troubleshooting

### Common Issues

1. **"Failed to fetch questions"**:
   - Check internet connection
   - API might be temporarily down
   - Try different category/difficulty

2. **Mobile can't connect**:
   - Verify both devices on same network
   - Check Windows Firewall settings
   - Try alternative IP addresses

3. **Timer issues**:
   - Refresh page to restart timer
   - Check browser JavaScript support
   - Clear browser cache

### Performance Tips
- **Close other apps** on mobile for better performance
- **Use WiFi** instead of mobile data for faster loading
- **Keep browser updated** for best compatibility

## 🎨 Customization

### Styling
Modify CSS variables in `templates/base.html`:
```css
:root {
    --primary-color: #4a90e2;
    --secondary-color: #f39c12;
    --success-color: #27ae60;
    --danger-color: #e74c3c;
}
```

### Adding Categories
Update `QUIZ_CATEGORIES` in `app.py` with new category IDs from the Open Trivia Database API.

### Timer Settings
Modify timer calculations in the `take_quiz` route in `app.py`.

## 📊 Dependencies

```
Flask==2.3.3
requests==2.31.0
python-dotenv==1.0.0
Werkzeug==2.3.7
```

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional quiz categories
- Enhanced mobile features
- Offline mode with cached questions
- User accounts and progress tracking
- Multiplayer quiz mode

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all dependencies are installed
3. Test with different browsers/devices
4. Check network connectivity

---

**Happy Quizzing! 🎉📚**
