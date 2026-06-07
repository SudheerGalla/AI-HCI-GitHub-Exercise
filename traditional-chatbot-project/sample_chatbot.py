from nltk.chat.util import Chat, reflections

pairs = [
    [
        r"hi|hello|hey",
        ["Hello! How can I help you today?",
         "Hi there! Welcome."]
    ],

    [
        r"what can you do",
        ["I can answer questions about courses, schedules, contact information, and basic greetings."]
    ],

    [
        r"courses",
        ["Available courses include AI, NLP, Human Computer Interaction, and Data Mining."]
    ],

    [
        r"schedule",
        ["Classes are generally available Monday through Friday."]
    ],

    [
        r"contact",
        ["Please contact your instructor or university support office."]
    ],

    [
        r"(.*)",
        ["Sorry, I do not understand that question. Please try another command."]
    ]
]

chatbot = Chat(pairs, reflections)

print("Student Support Chatbot")
print("Type 'quit' to exit.")

chatbot.converse()