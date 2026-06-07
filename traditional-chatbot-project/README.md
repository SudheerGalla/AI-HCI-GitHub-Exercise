# Traditional Rule-Based Chatbot Using Python and NLTK

## Project Overview

This project demonstrates the development of a traditional rule-based chatbot using Python and the Natural Language Toolkit (NLTK). The chatbot uses predefined pattern-response pairs and regular expressions to interact with users. Unlike modern AI chatbots, this implementation does not use machine learning models or Large Language Models (LLMs).

The project was completed as part of the Artificial Intelligence for Human-Computer Interaction course at the University of the Cumberlands.

## Features

The chatbot supports the following functions:

* Greeting users
* Displaying chatbot capabilities
* Responding to course-related questions
* Responding to schedule inquiries
* Providing contact information
* Handling malformed or unsupported input
* Gracefully exiting the conversation

## Technologies Used

* Python 3
* NLTK (Natural Language Toolkit)
* IntelliJ IDEA
* GitHub
* Virtual Environment (venv)

## Project Structure

```text
traditional-chatbot-project/
│
├── chatbot.py
├── README.md
├── requirements.txt
├── screenshots/
└── venv/
```

## Installation

### Clone the Repository

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/traditional-chatbot-project.git
```

### Navigate to the Project Directory

```bash
cd traditional-chatbot-project
```

### Create Virtual Environment

```bash
python3 -m venv venv
```

### Activate Virtual Environment

macOS/Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Running the Chatbot

Execute the chatbot using:

```bash
python chatbot.py
```

or

```bash
python3 chatbot.py
```

## Sample Commands

Try the following inputs:

```text
hello
help
courses
schedule
contact
bye
```

## Example Interaction

```text
You: hello

Bot: Hello! How can I help you today?

You: help

Bot: I can answer questions about courses, schedules, and contact information.

You: bye

Bot: Goodbye!
```

## GitHub Repository

Repository URL:

```text
https://github.com/YOUR-GITHUB-USERNAME/traditional-chatbot-project
```

## Author

Sudheer Kumar Galla

University of the Cumberlands

MSAI 631 – Artificial Intelligence for Human-Computer Interaction
