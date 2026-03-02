GitHub Webhook Event Tracker

Overview

This project implements a GitHub webhook listener that captures repository events and stores them in MongoDB Atlas. The application processes events such as push, pull request creation, and merge, and displays them in a clean UI with periodic updates.

The system is divided into two repositories:

action-repo – A dummy repository used to trigger GitHub events.

webhook-repo – The Flask application that receives, processes, stores, and displays webhook data.

Architecture

GitHub Repository (action-repo)
→ GitHub Webhook
→ Flask Backend (/webhook)
→ MongoDB Atlas
→ Frontend polling (/events)

The frontend fetches events periodically and updates the UI without refreshing the page.

Features

Receives GitHub webhook events

Handles:

Push events

Pull request events

Merge events (optional enhancement implemented)

Stores structured event data in MongoDB Atlas

Displays formatted events in the browser

Avoids re-displaying outdated events outside the refresh window

Proper timestamp handling (UTC format from GitHub)

Tech Stack

Python (Flask)

MongoDB Atlas

JavaScript (Vanilla JS)

HTML (Jinja Templates)

Ngrok (for exposing local server to GitHub)

Project Structure
webhook-repo/
│
├── app.py
├── requirements.txt
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   └── script.js
Setup Instructions
1. Clone the repository
git clone https://github.com/ayushtiwari-10/webhook-repo.git
cd webhook-repo
2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
3. Install dependencies
pip install -r requirements.txt
4. Create a .env file

Create a .env file in the root directory and add:

MONGO_URI=your_mongodb_atlas_connection_string
5. Run the application
python app.py

Server runs on:

http://localhost:5000
Webhook Configuration

Start ngrok:

ngrok http 5000

Copy the HTTPS forwarding URL.

In the action-repo GitHub settings, add a webhook:

Payload URL: https://<ngrok-url>/webhook

Content type: application/json

Select required events (Push, Pull Requests)

Event Data Format

Each event stored in MongoDB includes:

author

action (push, pull_request, merge)

from_branch (if applicable)

to_branch

timestamp

Timestamps are stored in UTC format as received from GitHub.

Notes

.env is excluded using .gitignore to prevent exposing credentials.

MongoDB Atlas is used instead of local MongoDB.

Merge event handling is implemented for additional completeness.

Repository Links

action-repo: https://github.com/
ayushtiwari-10/action-repo

webhook-repo: https://github.com/
ayushtiwari-10/webhook-repo