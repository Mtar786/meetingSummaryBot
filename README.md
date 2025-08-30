# Meeting Summary Bot

Meeting Summary Bot is a lightweight productivity assistant for Slack or Microsoft Teams.  It listens to conversation threads or meeting transcripts, automatically summarizes key discussion points, extracts action items, and schedules reminders for your team.  By automating minutes‑taking and follow‑up, you can keep meetings focused and ensure nothing falls through the cracks.

## Features

### ✨ Automatic summarization
• Collects messages from a Slack channel or Teams meeting and generates a concise summary once the discussion concludes.

### ✅ Action‑item detection
• Flags sentences that look like tasks (e.g. “**please create the report by Friday**”) and extracts due dates when present.

### 🔔 Smart reminders
• Schedules reminders for each action item and sends them back to the channel at the appropriate time.  Reminders can be configured to repeat or be acknowledged.

### 🔁 Flexible deployment
• Designed to run as a stand‑alone Python service.  You can deploy it on a local server, container, or serverless environment.  Integrations with Slack or Teams are optional and live behind clearly defined interfaces.

## Installation

1.  **Clone this repository**

   ```bash
   git clone https://example.com/your/meeting-summary-bot.git
   cd meeting-summary-bot
   ```

2.  **Create a virtual environment (optional but recommended)**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3.  **Install dependencies**

   The bot uses a handful of well‑maintained packages to handle natural‑language processing and scheduling.  Install them with pip:

   ```bash
   pip install -r requirements.txt
   ```

4.  **Configure environment variables**

   The bot reads tokens and configuration values from environment variables.  Create a `.env` file in the project root or export the variables in your shell:

   ```dotenv
   # Slack configuration
   SLACK_BOT_TOKEN=your-slack-bot-token
   SLACK_SIGNING_SECRET=your-signing-secret
   SLACK_APP_TOKEN=your-app-level-token

   # Microsoft Teams / Bot Framework configuration (optional)
   MS_APP_ID=your-microsoft-app-id
   MS_APP_PASSWORD=your-microsoft-app-password
   
   # General settings
   SUMMARY_CHANNEL=#general            # channel to post summaries and reminders
   SUMMARY_TRIGGER=/summarize          # slash command or keyword that triggers summarization
   
   # Action item reminder defaults
   DEFAULT_REMINDER_MINUTES=60         # when no due date is detected, remind after an hour
   ```

   If you are only using Slack or Teams, you can leave the unused variables unset.  Avoid committing this file to version control.

5.  **Run the bot**

   ```bash
   python bot.py
   ```

   The service will start an HTTP server (by default on port 3000) to receive webhook events.  Configure your Slack or Teams app to deliver events to `https://your-domain.com/slack/events` or `/teams/events` accordingly.

## Usage

### Slack

1.  **Create a Slack App** at https://api.slack.com/apps and enable the following features:
   - **Bots**: add a bot user with the `chat:write`, `channels:history`, and `channels:read` scopes.
   - **Event Subscriptions**: subscribe to the `message.channels` and `app_mention` events and point the request URL to your bot server (`/slack/events`).  Slack will verify your endpoint using the signing secret.
   - **Slash Commands**: optionally register a slash command (e.g. `/summarize`) that triggers manual summaries.

2.  **Set up environment variables** as described above and start the bot.  Once running, invite the bot to any channel that you want it to monitor.  The bot will accumulate messages until a summary trigger is received (either automatically at the end of a meeting or via slash command), then post a summary and list of action items.

### Microsoft Teams

Integration with Teams uses the Microsoft Bot Framework.  You need to register your bot in Azure Bot Service and update the `MS_APP_ID` and `MS_APP_PASSWORD` environment variables.  The Teams integration code is kept separate from the Slack integration so you can enable one or both.  The README provides skeleton handlers for Teams, but full Teams support requires additional configuration documented by Microsoft.

### Configuring summarization and action detection

By default, the bot uses a simple frequency‑based summarizer and a set of heuristics to detect action items.  You can customize these components by editing the functions in `summarizer.py` and `action_items.py` or by plugging in your own machine‑learning models.  The interfaces are small and well‑documented, making it easy to swap out implementations.

### Reminders

Reminders are scheduled using [APScheduler](https://apscheduler.readthedocs.io/).  Whenever the bot detects an action item with a due date (e.g. “by **2025‑09‑03**”), it schedules a reminder.  If no explicit date is found, it uses the `DEFAULT_REMINDER_MINUTES` fallback.  Reminders are posted back to the channel where the original discussion happened.  You can modify the reminder behaviour in `reminder.py`.

## Project Structure

```
meeting-summary-bot/
├── bot.py            # main entrypoint for the service (Slack/Teams integration)
├── summarizer.py      # summarization logic (extractive summarizer)
├── action_items.py    # action item extraction heuristics
├── reminder.py        # scheduling and sending reminders
├── config.py          # configuration helper for environment variables
├── requirements.txt   # list of Python dependencies
├── README.md          # this file
└── .gitignore         # files/directories to ignore in version control
```

Feel free to extend the project with additional modules, such as unit tests or persistent storage backends.

## Contributing

Pull requests are welcome!  If you find a bug or have an idea for a new feature, please open an issue or submit a PR.  Make sure to run the unit tests (if provided) and follow the existing code style.  For significant changes, please open an issue first to discuss what you would like to change.

## License

This project is released under the MIT License.  See the `LICENSE` file for details.