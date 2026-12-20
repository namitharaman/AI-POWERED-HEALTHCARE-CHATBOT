# AI-Powered Healthcare Chatbot

## Project Overview

The AI-Powered Healthcare Chatbot is a web-based application designed to provide users with general healthcare information through an interactive conversational interface. It uses Google's Gemini API to generate responses to healthcare-related questions.

The application allows users to ask questions, receive AI-generated responses, view previous conversations, start a new chat, and clear existing chat history.

## Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **AI Integration:** Google Gemini API
- **Database:** MongoDB
- **Version Control:** Git and GitHub

## Features

- Interactive healthcare chatbot interface.
- AI-generated responses using Google Gemini API.
- Natural-language question submission.
- Conversation history storage using MongoDB.
- Retrieve previous chat messages.
- Start a new conversation.
- Clear existing chat history.
- Browser-based session identification.

## System Architecture

The application follows a client-server architecture.

1. The user enters a healthcare-related question through the web interface.
2. JavaScript sends the message to the Flask backend.
3. Flask communicates with the Google Gemini API.
4. Gemini generates a response.
5. The backend stores conversation messages in MongoDB.
6. The generated response is displayed to the user.

## Project Structure

```text
AI-POWERED-HEALTHCARE-CHATBOT/
│
├── database/
│
├── static/
│
├── templates/
│
├── app.py
│
├── requirements.txt
│
├── .gitignore
│
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/namitharaman/AI-POWERED-HEALTHCARE-CHATBOT.git
```

### 2. Navigate to the Project Folder

```bash
cd AI-POWERED-HEALTHCARE-CHATBOT
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Key and Database

Configure your Google Gemini API key and MongoDB connection details using the environment variables expected by the application.

Do not upload API keys, passwords, or other secret credentials to GitHub.

### 7. Run the Application

```bash
python app.py
```

Open the local URL displayed in the terminal in your web browser.

## Database

The project uses MongoDB for storing conversation history.

- **Database:** `healthchat_database`
- **Collection:** `chat_history`

Conversation messages are associated with a browser-generated session identifier.

## API Endpoints

| Endpoint | Description |
|---|---|
| `/chat` | Processes user messages and generates AI responses |
| `/history` | Retrieves conversation history |
| `/clear` | Clears the conversation history |
| `/health` | Checks application health |

## Applications

- Providing general healthcare information.
- Supporting interactive healthcare-related queries.
- Demonstrating generative AI integration in web applications.
- Managing chatbot conversation history.

## Limitations

- AI-generated responses may sometimes be inaccurate or incomplete.
- The chatbot is not clinically validated.
- It does not replace professional medical consultation.
- Internet connectivity and Gemini API availability are required.

## Future Enhancements

- Integration of trusted healthcare information sources.
- Multilingual chatbot support.
- Improved user authentication and data security.
- Enhanced response evaluation.
- Additional healthcare-related features.

## Disclaimer

This chatbot is developed for educational and informational purposes only. It is not intended to diagnose diseases, prescribe medicines, or replace advice from qualified healthcare professionals. Users should consult a medical professional for healthcare decisions and urgent medical concerns.

## Author

**Namitha R**

GitHub: https://github.com/namitharaman

---

**Project:** AI-Powered Healthcare Chatbot  
**Domain:** Artificial Intelligence and Healthcare
